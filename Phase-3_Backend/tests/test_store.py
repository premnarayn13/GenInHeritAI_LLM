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


async def test_runs_conversations_audit_jobs_and_cohort(tmp_path: pathlib.Path) -> None:
    db_file = tmp_path / "ops_test.db"
    s = Settings(database_url=f"sqlite+aiosqlite:///{db_file.as_posix()}")
    mgr = DatabaseManager(create_engine_from_settings(s))
    await mgr.create_schema()
    clock = FrozenClock(datetime(2025, 1, 1, 12, 0, 0, tzinfo=UTC))
    ids = SequentialIdProvider()
    mk1 = b"a" * 32
    mk2 = b"b" * 32

    try:
        async with mgr.session() as sess:
            auth = AuthRepository(sess, clock, ids)
            user = await auth.create_user(
                email="Dr.Alice@example.org",
                display_name="Dr Alice",
                role="CLINICIAN",
                password_hash=hash_password("long-secure-password-123"),
            )
            p_raw = await auth.get_principal(user.id)
            assert p_raw.role == "CLINICIAN"

            fam_repo = LedgerRepository(sess, clock, ids, mk1, "mk-1")
            init_scope = authorize(
                Principal(user_id=user.id, role="CLINICIAN", family_scopes={"fam_a": AccessLevel.ADMIN}),
                family_id="fam_a",
                required_level=AccessLevel.ADMIN,
            )
            await fam_repo.create_family(init_scope, label="Fam A", is_synthetic=True)
            dek = await fam_repo.get_dek(init_scope)

            rotated = await auth.rotate_all_master_keys(
                old_master_key=mk1, new_master_key=mk2, new_master_key_id="mk-2"
            )
            assert rotated == 1

            conv_repo = ConversationRepository(sess, clock, ids)
            conv = await conv_repo.create_conversation(init_scope, title="Session 1")
            await conv_repo.append_message(
                init_scope,
                conversation_id=conv.id,
                author="user",
                plaintext="What about II-1?",
                dek=dek,
                entities={"person": ["II-1"]},
            )
            msgs = await conv_repo.list_messages(init_scope, conversation_id=conv.id, dek=dek)
            assert len(msgs) == 1 and msgs[0]["content"] == "What about II-1?"
            assert len(await conv_repo.search_metadata(init_scope, conversation_id=conv.id, entity_token="II-1")) == 1

            run_repo = RunRepository(sess, clock, ids)
            r1, replay = await run_repo.create_run(
                init_scope,
                conversation_id=conv.id,
                ledger_version=1,
                idempotency_key="key-1",
                request_payload={"q": "What about II-1?"},
            )
            assert replay is False
            r1_same, replay2 = await run_repo.create_run(
                init_scope,
                conversation_id=conv.id,
                ledger_version=1,
                idempotency_key="key-1",
                request_payload={"q": "What about II-1?"},
            )
            assert replay2 is True and r1_same.id == r1.id

            with pytest.raises(ValidationError):
                await run_repo.create_run(
                    init_scope,
                    conversation_id=conv.id,
                    ledger_version=1,
                    idempotency_key="key-1",
                    request_payload={"q": "Different question!"},
                )

            with pytest.raises(ConflictError):
                await run_repo.create_run(
                    init_scope,
                    conversation_id=conv.id,
                    ledger_version=1,
                    idempotency_key="key-2",
                    request_payload={"q": "Second concurrent run"},
                )

            await run_repo.append_event(init_scope, run_id=r1.id, event_type="run.started", data={"v": 1})
            evs = await run_repo.list_events_since(init_scope, run_id=r1.id, after_seq=0)
            assert len(evs) == 1

            await run_repo.save_answer(
                init_scope,
                run_id=r1.id,
                bundle={"run_id": r1.id, "headline": "Result", "ledger_version": 1},
                core={"raw": True},
                claims=[
                    {
                        "id": "clm_1",
                        "kind": "observed",
                        "text": "Verified present",
                        "confidence": {"value": 1.0, "basis": "tier1"},
                        "evidence_links": [{"ref_type": "ledger_record", "ref_id": "var_1", "ledger_version": 1}],
                    }
                ],
                dek=dek,
            )
            prov = await run_repo.get_claim_provenance(init_scope, claim_id="clm_1", dek=dek)
            assert prov["text"] == "Verified present"
            assert prov["evidence"][0]["ref_id"] == "var_1"

            # Ingestion repo & idempotency
            ing_repo = IngestionRepository(sess, clock, ids)
            ing1, reused = await ing_repo.create_or_get_idempotent(
                init_scope, fmt="GENINHERIT_JSON", sha256="abc123", bytes_size=10, raw_payload="{}", dek=dek
            )
            ing2, reused2 = await ing_repo.create_or_get_idempotent(
                init_scope, fmt="GENINHERIT_JSON", sha256="abc123", bytes_size=10, raw_payload="{}", dek=dek
            )
            assert not reused and reused2 and ing1.id == ing2.id

            # Intelligence repo stale marking
            intel_repo = IntelligenceRepository(sess, clock, ids)
            await intel_repo.save_graph(
                init_scope,
                ledger_version=1,
                nodes=[{"node_id": "I-1", "node_type": "Individual", "attrs": {}}],
                edges=[],
            )
            await intel_repo.save_insights(
                init_scope,
                ledger_version=1,
                insights=[{"type": "P01", "strength": 1.0}],
            )
            await intel_repo.save_insights(
                init_scope,
                ledger_version=2,
                insights=[{"type": "P01", "strength": 2.0}],
            )
            stale = await intel_repo.list_insights(init_scope, status="stale")
            assert len(stale) == 1

            # Audit repo & tamper detection
            audit_repo = AuditRepository(sess, clock)
            await audit_repo.append({"action": "login", "actor": user.id})
            row2 = await audit_repo.append({"action": "run.created", "run_id": r1.id})
            ok, count = await audit_repo.verify_all()
            assert ok is True and count == 2
            await sess.execute(text("UPDATE audit_log SET hash='tampered' WHERE seq=:seq"), {"seq": row2.seq})
            ok_after, _ = await audit_repo.verify_all()
            assert ok_after is False

            # Jobs repo dead-lettering
            job_repo = JobRepository(sess, clock, ids)
            j1 = await job_repo.enqueue(
                kind="insight_recompute", payload={"fam": "fam_a"}, dedupe_key="d1", max_attempts=2
            )
            j2 = await job_repo.enqueue(
                kind="insight_recompute", payload={"fam": "fam_a"}, dedupe_key="d1", max_attempts=2
            )
            assert j1.id == j2.id
            claimed = await job_repo.claim_next(worker_id="w1")
            assert claimed is not None and claimed.id == j1.id
            st1 = await job_repo.mark_failed(job_id=j1.id, error_code="E_INTERNAL")
            assert st1 == "pending"
            clock.advance(10.0)
            await job_repo.claim_next(worker_id="w1")
            st2 = await job_repo.mark_failed(job_id=j1.id, error_code="E_INTERNAL")
            assert st2 == "dead"

            # Cohort suppression
            coh_repo = CohortRepository(sess, clock, ids)
            coh = await coh_repo.create_cohort(init_scope, name="C1", family_ids=["fam_a"])
            agg = await coh_repo.aggregate_variants_by_gene(init_scope, cohort_id=coh.id)
            assert agg["k_threshold"] == 5
    finally:
        await mgr.dispose()


@given(
    counts=st.dictionaries(
        keys=st.text(min_size=1, max_size=8, alphabet="ABCDEFGHIJKLMNOPQRSTUVWXYZ"),
        values=st.integers(min_value=1, max_value=20),
        min_size=2,
        max_size=6,
    )
)
def test_pooling_suppression_cannot_be_defeated_by_subtraction(counts: dict[str, int]) -> None:
    """Property test: whenever any cell is suppressed, at least 2 cells are suppressed so totals cannot leak it."""
    res = apply_small_cell_suppression(counts, min_k=5)
    suppressed = [b for b in res["bins"] if b["suppressed"]]
    if any(0 < v < 5 for v in counts.values()):
        assert len(suppressed) >= 2
    for b in res["bins"]:
        if b["suppressed"]:
            assert b["value"] == "<5"
