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


async def run_combined_test(*, model_url: str, api_key: str) -> dict[str, Any]:
    reset_settings_cache()
    with tempfile.TemporaryDirectory() as tmp:
        db_path = pathlib.Path(tmp) / "combined_e2e.db"
        settings = Settings(
            env=Env.TEST,
            database_url=f"sqlite+aiosqlite:///{db_path.as_posix()}",
            bie_mode="inprocess",
            model_mode="http",
            model_url=model_url,
            model_api_key=api_key,
            narrator_enabled=False,
            json_logs=False,
            run_budget_seconds=60,
        )
        container = build_container(settings)
        try:
            await container.db.create_schema()
            if hasattr(container.bie, "warmup"):
                await container.bie.warmup()
            seeded = await _seed_family_and_user(container)

            # 1. Direct HttpModelClient checks against live 152M server
            t_h0 = time.perf_counter()
            health = await container.model.health()
            health_ms = round((time.perf_counter() - t_h0) * 1000.0, 2)
            _require(health.healthy is True, "Model health check returned unhealthy")
            _require(health.rung == "152M", f"Expected rung 152M, got {health.rung}")

            adp1 = await container.model.load_adapter(seeded["family_id"], 1)
            adp2 = await container.model.load_adapter(seeded["family_id"], 1)
            _require(adp1.cached is False and adp2.cached is True, "Adapter cache miss/hit mismatch")

            t_g0 = time.perf_counter()
            direct_draft = await container.model.generate_structured(
                GenerateRequest(
                    prompt_tokens=(
                        "[PED_START] [FAM_DEF] [IND:I-1] [SEX:MALE] [PARENTS:NONE,NONE] [EPI:VERIFIED_PRESENT] "
                        "[PHI:BIN_2500] [PED_END] [H:AD:COMPATIBLE] [FIELD:HYPOTHESIS]"
                    ),
                    side_channels={
                        "top_hypothesis": "AD",
                        "margin": 0.62,
                        "slots": [0, 0, 1, 1, 1, 1, 1, 0, 0, 0],
                        "gens": [0, 0, 1, 1, 1, 1, 1, 0, 0, 0],
                        "fields": [0, 0, 1, 1, 1, 2, 3, 0, 4, 4],
                        "nums": [None, None, None, None, None, None, 0.25, None, 0.0, 0.0],
                    },
                    forbidden_tokens=("[H:AR:COMPATIBLE]", "[H:AR:CONFIRMED]"),
                )
            )
            direct_gen_ms = round((time.perf_counter() - t_g0) * 1000.0, 2)
            _require(
                not direct_draft.forbidden_token_violations,
                f"Violations: {direct_draft.forbidden_token_violations}",
            )
            _require(
                direct_draft.deduction.conclusion.get("side_channels_active") is True,
                f"Expected side_channels_active=True, got {direct_draft.deduction.conclusion}",
            )

            # 2. Full FastAPI consultation pipeline via real HttpModelClient
            app = create_app(settings, container=container)
            async with httpx.AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
                _require((await client.get("/v1/health/live")).json()["status"] == "alive", "Liveness failed")
                rdy = await client.get("/v1/health/ready")
                _require(rdy.status_code == 200 and rdy.json()["status"] == "ready", f"Readiness failed: {rdy.text}")

                tok_resp = await client.post(
                    "/v1/auth/token",
                    json={"email": seeded["email"], "password": "StrongTestPass123!"},
                )
                _require(tok_resp.status_code == 200, tok_resp.text)
                headers = {"Authorization": f"Bearer {tok_resp.json()['access_token']}"}

                conv_resp = await client.post(
                    "/v1/conversations",
                    headers=headers,
                    json={"family_id": seeded["family_id"], "title": "Live 152M PKD1 Consult"},
                )
                _require(conv_resp.status_code == 201, conv_resp.text)
                conv_id = conv_resp.json()["id"]

                t_run0 = time.perf_counter()
                run_resp = await client.post(
                    f"/v1/conversations/{conv_id}/runs",
                    headers={**headers, "Idempotency-Key": "combined-e2e-live-152m-001"},
                    json={
                        "question": "How did II-1 inherit PKD1 in this family?",
                        "options": {"deep_mode": False, "want_export": False, "want_visual": True},
                    },
                )
                _require(run_resp.status_code == 202, run_resp.text)
                run_id = run_resp.json()["run_id"]

                async with client.stream("GET", f"/v1/runs/{run_id}/events", headers=headers) as sse:
                    _require(sse.status_code == 200, f"SSE stream failed: {sse.status_code}")
                    sse_body = (await sse.aread()).decode("utf-8")
                run_ms = round((time.perf_counter() - t_run0) * 1000.0, 2)
                _require("event: run.completed" in sse_body, sse_body[-2000:])

                ans = await client.get(f"/v1/runs/{run_id}/answer", headers=headers)
                _require(ans.status_code == 200, ans.text)
                ans_data = ans.json()

                exports: dict[str, int] = {}
                for fmt, mt in (("json", "application/json"), ("csv", "text/csv"), ("fhir", "application/fhir+json")):
                    exp = await client.post(f"/v1/runs/{run_id}/exports", headers=headers, json={"format": fmt})
                    _require(
                        exp.status_code == 200 and mt in exp.headers["content-type"],
                        f"{fmt}: {exp.status_code}",
                    )
                    exports[fmt] = len(exp.content)

                return {
                    "status": "PASS",
                    "model_url": model_url,
                    "model_health": {"healthy": health.healthy, "rung": health.rung, "latency_ms": health_ms},
                    "adapter_cache_verified": True,
                    "direct_generate": {
                        "latency_ms": direct_gen_ms,
                        "side_channels_active": direct_draft.deduction.conclusion.get("side_channels_active"),
                        "verdict_logits": list(direct_draft.verdict_logits),
                        "raw_text": direct_draft.raw_text,
                        "conclusion": dict(direct_draft.deduction.conclusion),
                    },
                    "run_id": run_id,
                    "e2e_run_latency_ms": run_ms,
                    "sse_bytes": len(sse_body.encode("utf-8")),
                    "sse_has_plan_created": "event: plan.created" in sse_body,
                    "sse_has_run_completed": "event: run.completed" in sse_body,
                    "ledger_version": ans_data.get("ledger_version"),
                    "claims_count": len(ans_data.get("claims", [])),
                    "visuals_count": len(ans_data.get("visuals", [])),
                    "disclaimer_present": "Decision support" in str(ans_data.get("disclaimer", "")),
                    "exports_bytes": exports,
                }
        finally:
            await container.shutdown()


def main() -> int:
    parser = argparse.ArgumentParser(description="Run combined Phase-3 backend + live 152M model E2E test")
    parser.add_argument("--model-url", type=str, default="http://127.0.0.1:9000")
    parser.add_argument("--api-key", type=str, default="")
    parser.add_argument("--out", type=pathlib.Path, default=None)
    args = parser.parse_args()

    result = asyncio.run(run_combined_test(model_url=args.model_url, api_key=args.api_key))
    payload = json.dumps(result, indent=2)
    if args.out is not None:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(payload, encoding="utf-8")
    sys.stdout.write(payload + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
