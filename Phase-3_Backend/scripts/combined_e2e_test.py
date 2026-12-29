"""Combined End-to-End Test: Phase-3 Backend + Live Tier 2 152M Model Server over HTTP.

Tests the full stack against a running serve_model.py instance:
  - MODEL_MODE=http, MODEL_URL=<--model-url>
  - Direct HttpModelClient health, adapter caching, and generate checks
  - Full consultation run via POST /v1/conversations/{id}/runs -> Tier 1 BIE
    -> real Tier 2 152M HTTP /generate -> self-verify -> narration -> viz
  - SSE event stream, answer retrieval, and JSON/CSV/FHIR export

Usage:
    python scripts/combined_e2e_test.py --model-url http://127.0.0.1:9000
"""

from __future__ import annotations

import argparse
import asyncio
import json
import pathlib
import sys
import tempfile
import time
from typing import Any

import httpx
from httpx import ASGITransport

from app.clients.models import GenerateRequest
from app.core.config import Env, Settings, reset_settings_cache
from app.core.security import AccessLevel, AccessScope, hash_password
from app.main import create_app
from app.services.container import build_container
from app.store.repositories import AuthRepository, LedgerRepository


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


async def _seed_family_and_user(container: Any) -> dict[str, Any]:
    async with container.db.session() as session:
        auth = AuthRepository(session, container.clock, container.ids)
        pw = hash_password("StrongTestPass123!")
        user = await auth.create_user(
            email="clinician.live@geninherit.local",
            display_name="Dr. Live Test",
            role="CLINICIAN",
            password_hash=pw,
        )
        adm_scope = AccessScope(
            principal_id=user.id,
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
        fam = await led.create_family(adm_scope, label="Live 152M PKD1 Demo", is_synthetic=True)
        commit_scope = AccessScope(
            principal_id=user.id,
            role="CLINICIAN",
            family_id=fam.id,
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
            ],
            genomic_edges=[
                {"parent_id": "I1", "child_id": "II1", "edge_type": "NUCLEAR_FATHER"},
                {"parent_id": "I2", "child_id": "II1", "edge_type": "NUCLEAR_MOTHER"},
            ],
            evidence_items=[
                {
                    "id": "ev1",
                    "tier": "T1",
                    "lab_id": "LAB_LIVE_TEST",
                    "assay_type": "WES",
                    "report_date": "2026-01-01",
                }
            ],
            variant_records=[
                {
                    "individual_id": "I1",
                    "gene_symbol": "PKD1",
                    "locus_id": "loc_pkd1",
                    "chromosome": "16",
                    "hgvs_c": "c.6355C>T",
                    "zygosity": "HET",
                    "epistemic_state": "VERIFIED_PRESENT",
                    "evidence_id": "ev1",
                },
                {
                    "individual_id": "II1",
                    "gene_symbol": "PKD1",
                    "locus_id": "loc_pkd1",
                    "chromosome": "16",
                    "hgvs_c": "c.6355C>T",
                    "zygosity": "HET",
                    "epistemic_state": "VERIFIED_PRESENT",
                    "evidence_id": "ev1",
                },
            ],
            phenotype_observations=[
                {"individual_id": "II1", "hpo_id": "HP:0000107", "hpo_label": "Renal cyst", "onset_age": 34}
            ],
        )
        await session.commit()
    return {"user_id": user.id, "family_id": fam.id, "email": "clinician.live@geninherit.local"}


