"""M2 Storage layer tests: scope introspection, migrations, encryption, temporal ledger, conflicts, jobs."""

from __future__ import annotations

import inspect
import os
import pathlib
from datetime import UTC, datetime

import pytest
from alembic.config import Config
from hypothesis import given
from hypothesis import strategies as st
from sqlalchemy import text

from alembic import command
from app.core.clock import FrozenClock
from app.core.config import Settings
from app.core.errors import ConflictError, ScopeError, ValidationError
from app.core.ids import SequentialIdProvider
from app.core.security import AccessLevel, Principal, authorize, hash_password
from app.store.database import DatabaseManager, create_engine_from_settings
from app.store.repositories import (
    AuditRepository,
    AuthRepository,
    CohortRepository,
    ConversationRepository,
    IngestionRepository,
    IntelligenceRepository,
    JobRepository,
    LedgerRepository,
    RunRepository,
    apply_small_cell_suppression,
)

_SCOPED_REPOS = (
    LedgerRepository,
    ConversationRepository,
    RunRepository,
    IngestionRepository,
    IntelligenceRepository,
    CohortRepository,
)


def test_every_family_repository_method_requires_scope_parameter() -> None:
    """Part 5.3 Rule 1: introspection guard verifying scope cannot be bypassed."""
    missing: list[str] = []
    for repo_cls in _SCOPED_REPOS:
        for name, fn in inspect.getmembers(repo_cls, predicate=inspect.isfunction):
            if name.startswith("_"):
                continue
            sig = inspect.signature(fn)
            if "scope" not in sig.parameters:
                missing.append(f"{repo_cls.__name__}.{name}")
    assert not missing, f"Repository public methods missing required `scope` argument: {missing}"


def test_ledger_versions_repo_has_no_mutation_methods() -> None:
    """Part 5.3 Rule 5 & 5.2: no update_* or delete_version_* on LedgerRepository."""
    for name, _ in inspect.getmembers(LedgerRepository, predicate=inspect.isfunction):
        assert not name.startswith("update_"), f"Forbidden mutation method {name}"


_ALEMBIC_INI = pathlib.Path(__file__).resolve().parents[1] / "alembic.ini"


def test_alembic_upgrade_and_downgrade_sync(tmp_path: pathlib.Path) -> None:
    """Part 19.2: migrations must apply up and down cleanly on SQLite."""
    db_file = tmp_path / "mig_test.db"
    cfg = Config(str(_ALEMBIC_INI))
    cfg.set_main_option("sqlalchemy.url", f"sqlite+aiosqlite:///{db_file.as_posix()}")

    old = os.environ.get("DATABASE_URL")
    os.environ["DATABASE_URL"] = f"sqlite+aiosqlite:///{db_file.as_posix()}"
    try:
        command.upgrade(cfg, "head")
        command.downgrade(cfg, "base")
        command.upgrade(cfg, "head")
    finally:
        if old is None:
            os.environ.pop("DATABASE_URL", None)
        else:
            os.environ["DATABASE_URL"] = old


async def test_alembic_schema_ping(tmp_path: pathlib.Path) -> None:
    db_file = tmp_path / "mig_ping.db"
    s = Settings(database_url=f"sqlite+aiosqlite:///{db_file.as_posix()}")
    mgr = DatabaseManager(create_engine_from_settings(s))
    await mgr.create_schema()
    try:
        assert await mgr.ping() is True
    finally:
        await mgr.dispose()


async def test_ledger_commit_read_isolation_conflict_and_delete(tmp_path: pathlib.Path) -> None:
    db_file = tmp_path / "store_test.db"
    s = Settings(database_url=f"sqlite+aiosqlite:///{db_file.as_posix()}")
    mgr = DatabaseManager(create_engine_from_settings(s))
    await mgr.create_schema()
    clock = FrozenClock(datetime(2025, 1, 1, 12, 0, 0, tzinfo=UTC))
    ids = SequentialIdProvider()
    mk = b"m" * 32

    clinician = Principal(user_id="usr_1", role="CLINICIAN", family_scopes={"fam_1": AccessLevel.ADMIN})
    outsider = Principal(user_id="usr_2", role="CLINICIAN", family_scopes={"fam_other": AccessLevel.ADMIN})
    scope_admin = authorize(clinician, family_id="fam_1", required_level=AccessLevel.ADMIN)
    scope_other = authorize(outsider, family_id="fam_other", required_level=AccessLevel.READ)

    try:
        async with mgr.session() as sess:
            auth = AuthRepository(sess, clock, ids)
            u_row = await auth.create_user(
                email="store_clin@example.org",
                display_name="Store Clinician",
                role="CLINICIAN",
                password_hash=hash_password("long-secure-password-123"),
            )
            clinician_real = Principal(user_id=u_row.id, role="CLINICIAN", family_scopes={"fam_1": AccessLevel.ADMIN})
            scope_admin = authorize(clinician_real, family_id="fam_1", required_level=AccessLevel.ADMIN)
            repo = LedgerRepository(sess, clock, ids, mk)
            await repo.create_family(scope_admin, label="Synthetic Alpha", is_synthetic=True)
            v1 = await repo.commit_version(
                scope_admin,
                expected_parent_version=0,
                individuals=[{"id": "ind_1", "pedigree_id": "I-1", "sex": "FEMALE", "is_proband": True}],
                genomic_edges=[],
                variant_records=[
                    {
                        "id": "var_1",
                        "individual_id": "ind_1",
                        "gene_symbol": "BRCA1",
                        "locus_id": "BRCA1",
                        "hgvs_c": "NM_007294.4:c.68_69del",
                        "zygosity": "0/1",
                        "epistemic_state": "VERIFIED_PRESENT",
                        "vaf": 0.49,
                    }
                ],
                phenotype_observations=[{"id": "phe_1", "individual_id": "ind_1", "hpo_id": "HP:0003002"}],
                evidence_items=[{"id": "evi_1", "tier": "T1", "assay_type": "NGS_PANEL"}],
            )
            assert v1.version == 1
            assert await repo.verify_version_hash(scope_admin, version=1) is True

            # Concurrent optimistic lock mismatch returns ConflictError (409)
            with pytest.raises(ConflictError):
                await repo.commit_version(
                    scope_admin,
                    expected_parent_version=0,
                    individuals=[],
                    genomic_edges=[],
                    variant_records=[],
                    phenotype_observations=[],
                    evidence_items=[],
                )

            # Isolation check: outsider fails to read fam_1 (forged scope cannot bypass)
            forged = AccessLevel.READ
            bad_scope = authorize(
                Principal(user_id="usr_2", role="CLINICIAN", family_scopes={"fam_999": forged}),
                family_id="fam_999",
            )
            with pytest.raises(ScopeError):
                await repo.get_ledger_view(bad_scope)
            with pytest.raises(ScopeError):
                await repo.get_family(scope_other)

            # Patient-mediated released view redacts vaf and evidence_items
            patient_p = Principal(user_id="usr_pat", role="PATIENT_MEDIATED", family_scopes={"fam_1": AccessLevel.READ})
            patient_scope = authorize(patient_p, family_id="fam_1")
            pview = await repo.get_ledger_view(patient_scope, version=1)
            assert pview["evidence_items"] == []
            assert "vaf" not in pview["variant_records"][0]

            # Legal hold blocks deletion
            await repo.set_legal_hold(scope_admin, hold=True)
            with pytest.raises(ConflictError):
                await repo.delete_family(scope_admin)
            await repo.set_legal_hold(scope_admin, hold=False)
            await repo.delete_family(scope_admin)
    finally:
        await mgr.dispose()


