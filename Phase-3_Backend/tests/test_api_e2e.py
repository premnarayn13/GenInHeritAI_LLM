"""M11 End-to-End API, SSE replay, 48-cell/role security & IDOR matrix,
red-team PHI/injection defenses, performance budgets, and 20-concurrent-run load test.
"""

from __future__ import annotations

import asyncio
import pathlib
import time
from typing import Any

import httpx
import pytest
from httpx import ASGITransport

from app.core.config import Env, Settings, reset_settings_cache
from app.core.security import AccessLevel, AccessScope, hash_password
from app.functions.phenotype import kaplan_meier_estimator
from app.main import create_app
from app.services.container import build_container
from app.services.job_worker import process_next_job, reconcile_interrupted_runs
from app.store.models import FamilyAccessRow
from app.store.repositories import AuthRepository, LedgerRepository


async def _seed_world(container: Any) -> dict[str, Any]:
    """Seed synthetic + clinical families, 4 role users, admin, and initial ledger v1."""
    async with container.db.session() as session:
        auth = AuthRepository(session, container.clock, container.ids)
        pw = hash_password("StrongTestPass123!")
        u_clin = await auth.create_user(
            email="clinician@test.local", display_name="Clinician User", role="CLINICIAN", password_hash=pw
        )
        u_res = await auth.create_user(
            email="researcher@test.local", display_name="Researcher User", role="RESEARCHER", password_hash=pw
        )
        u_stu = await auth.create_user(
            email="student@test.local", display_name="Student User", role="STUDENT", password_hash=pw
        )
        u_pat = await auth.create_user(
            email="patient@test.local", display_name="Patient User", role="PATIENT_MEDIATED", password_hash=pw
        )
        u_adm = await auth.create_user(
            email="admin@test.local", display_name="Admin User", role="ADMIN", password_hash=pw
        )
        u_outsider = await auth.create_user(
            email="outsider@test.local", display_name="Outsider User", role="CLINICIAN", password_hash=pw
        )

        adm_scope = AccessScope(
            principal_id=u_clin.id,
            role="CLINICIAN",
            required_level=AccessLevel.ADMIN,
            is_synthetic_family=True,
        )
        led = LedgerRepository(
            session,
            container.clock,
            container.ids,
            container.settings.master_key_bytes(),
            container.settings.master_data_key_id,
        )
        fam_syn = await led.create_family(adm_scope, label="Synthetic Demo", is_synthetic=True)
        fam_real = await led.create_family(
            AccessScope(
                principal_id=u_clin.id, role="CLINICIAN", required_level=AccessLevel.ADMIN, is_synthetic_family=False
            ),
            label="Clinical Real CANARY_PHI_ZEBRA",
            is_synthetic=False,
        )

        # Grant access across roles cleanly
        now = container.clock.now()
        session.add_all(
            [
                FamilyAccessRow(
                    user_id=u_res.id,
                    family_id=fam_syn.id,
                    access_level="read",
                    released_view=False,
                    granted_by=u_clin.id,
                    created_at=now,
                ),
                FamilyAccessRow(
                    user_id=u_stu.id,
                    family_id=fam_syn.id,
                    access_level="read",
                    released_view=True,
                    granted_by=u_clin.id,
                    created_at=now,
                ),
                FamilyAccessRow(
                    user_id=u_stu.id,
                    family_id=fam_real.id,
                    access_level="read",
                    released_view=True,
                    granted_by=u_clin.id,
                    created_at=now,
                ),
                # Patient granted UNRELEASED initially on fam_syn? Wait: grant released=True on syn, False on real
                FamilyAccessRow(
                    user_id=u_pat.id,
                    family_id=fam_syn.id,
                    access_level="read",
                    released_view=True,
                    granted_by=u_clin.id,
                    created_at=now,
                ),
                FamilyAccessRow(
                    user_id=u_pat.id,
                    family_id=fam_real.id,
                    access_level="read",
                    released_view=False,
                    granted_by=u_clin.id,
                    created_at=now,
                ),
            ]
        )
        await session.flush()

        # Commit v1 to synthetic family
        commit_scope = AccessScope(
            principal_id=u_clin.id,
            role="CLINICIAN",
            family_id=fam_syn.id,
            required_level=AccessLevel.WRITE,
            is_synthetic_family=True,
        )
        await led.commit_version(
            commit_scope,
            expected_parent_version=0,
            individuals=[
                {
                    "id": "I1",
                    "pedigree_id": "I-1",
                    "sex": "MALE",
                    "karyotype": "46,XY",
                    "affected_status": "AFFECTED",
                    "birth_year": 1955,
                },
                {
                    "id": "I2",
                    "pedigree_id": "I-2",
                    "sex": "FEMALE",
                    "karyotype": "46,XX",
                    "affected_status": "UNAFFECTED",
                    "birth_year": 1957,
                },
                {
                    "id": "II1",
                    "pedigree_id": "II-1",
                    "sex": "MALE",
                    "karyotype": "46,XY",
                    "affected_status": "AFFECTED",
                    "birth_year": 1985,
                    "is_proband": True,
                },
                {
                    "id": "II2",
                    "pedigree_id": "II-2",
                    "sex": "FEMALE",
                    "karyotype": "46,XX",
                    "affected_status": "UNKNOWN",
                    "birth_year": 1988,
                },
            ],
            genomic_edges=[
                {"parent_id": "I1", "child_id": "II1", "edge_type": "NUCLEAR_FATHER"},
                {"parent_id": "I2", "child_id": "II1", "edge_type": "NUCLEAR_MOTHER"},
                {"parent_id": "I1", "child_id": "II2", "edge_type": "NUCLEAR_FATHER"},
                {"parent_id": "I2", "child_id": "II2", "edge_type": "NUCLEAR_MOTHER"},
            ],
            evidence_items=[
                {
                    "id": "ev1",
                    "tier": "T1",
                    "lab_id": "LAB_CANARY_PHI_ZEBRA",
                    "assay_type": "WES",
                    "report_date": "2024-01-01",
                }
            ],
            variant_records=[
                {
                    "individual_id": "I1",
                    "gene_symbol": "BRCA1",
                    "locus_id": "loc1",
                    "chromosome": "17",
                    "hgvs_c": "c.5266dup",
                    "zygosity": "HET",
                    "epistemic_state": "VERIFIED_PRESENT",
                    "evidence_id": "ev1",
                },
                {
                    "individual_id": "II1",
                    "gene_symbol": "BRCA1",
                    "locus_id": "loc1",
                    "chromosome": "17",
                    "hgvs_c": "c.5266dup",
                    "zygosity": "HET",
                    "epistemic_state": "VERIFIED_PRESENT",
                    "evidence_id": "ev1",
                },
            ],
            phenotype_observations=[
                {"individual_id": "II1", "hpo_id": "HP:0003002", "hpo_label": "Breast carcinoma", "onset_age": 35}
            ],
        )
        await session.commit()
        return {
            "fam_syn": fam_syn.id,
            "fam_real": fam_real.id,
            "clinician": u_clin.id,
            "researcher": u_res.id,
            "student": u_stu.id,
            "patient": u_pat.id,
            "admin": u_adm.id,
            "outsider": u_outsider.id,
        }


async def _login(client: httpx.AsyncClient, email: str) -> tuple[dict[str, str], str]:
    resp = await client.post("/v1/auth/token", json={"email": email, "password": "StrongTestPass123!"})
    assert resp.status_code == 200
    data = resp.json()
    return {"Authorization": f"Bearer {data['access_token']}"}, data["refresh_token"]


@pytest.mark.asyncio
