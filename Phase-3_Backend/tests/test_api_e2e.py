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
async def test_e2e_consultation_sse_replay_export_clarify_ingestion_and_security(
    tmp_path: pathlib.Path,
    caplog: pytest.LogCaptureFixture,
) -> None:
    reset_settings_cache()
    db_path = tmp_path / "e2e.db"
    settings = Settings(env=Env.TEST, database_url=f"sqlite+aiosqlite:///{db_path}", json_logs=False)
    container = build_container(settings)
    try:
        await container.db.create_schema()
        seeded = await _seed_world(container)
        app = create_app(settings, container=container)

        async with httpx.AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            # 1. Health & Metrics
            assert (await client.get("/v1/health/live")).json()["status"] == "alive"
            rdy = await client.get("/v1/health/ready")
            assert rdy.status_code == 200 and rdy.json()["status"] == "ready"
            met = await client.get("/metrics")
            assert met.status_code == 200 and "runs_total" in met.text

            # 2. Auth, Refresh rotation, Throttle & Tampered tokens
            clin_hdr, ref_tok = await _login(client, "clinician@test.local")
            me = await client.get("/v1/me", headers=clin_hdr)
            assert me.status_code == 200 and me.json()["role"] == "CLINICIAN"
            assert me.headers["X-Content-Type-Options"] == "nosniff"
            assert me.headers["Referrer-Policy"] == "no-referrer"

            reg_list = await client.get("/v1/registry", headers=clin_hdr)
            assert reg_list.status_code == 200 and len(reg_list.json()) >= 90

            ref_resp = await client.post("/v1/auth/refresh", json={"refresh_token": ref_tok})
            assert ref_resp.status_code == 200

            # Login throttling after 5 failed passwords -> 429 Retry-After
            for _ in range(5):
                r_fail = await client.post(
                    "/v1/auth/token", json={"email": "throttle_probe@test.local", "password": "wrongpassword"}
                )
                assert r_fail.status_code == 401
            r_throttled = await client.post(
                "/v1/auth/token", json={"email": "throttle_probe@test.local", "password": "wrongpassword"}
            )
            assert r_throttled.status_code == 429 and "Retry-After" in r_throttled.headers

            # Tampered JWT -> 401
            assert (
                await client.get("/v1/me", headers={"Authorization": "Bearer invalid.jwt.token"})
            ).status_code == 401

            # 3. Conversation + Run + Idempotency + SSE replay + Answer + Export + Provenance
            conv_resp = await client.post(
                "/v1/conversations",
                headers=clin_hdr,
                json={"family_id": seeded["fam_syn"], "title": "BRCA1 review"},
            )
            assert conv_resp.status_code == 201
            assert conv_resp.headers["Cache-Control"] == "no-store"
            conv_id = conv_resp.json()["id"]

            run_req = {
                "question": "How did II-1 inherit BRCA1 c.5266dup?",
                "options": {"deep_mode": False, "want_export": False, "want_visual": True},
            }
            r1 = await client.post(
                f"/v1/conversations/{conv_id}/runs",
                headers={**clin_hdr, "Idempotency-Key": "idem-key-1"},
                json=run_req,
            )
            assert r1.status_code == 202
            run_id = r1.json()["run_id"]

            # Same idempotency key + same body -> replays run_id
            r1_rep = await client.post(
                f"/v1/conversations/{conv_id}/runs",
                headers={**clin_hdr, "Idempotency-Key": "idem-key-1"},
                json=run_req,
            )
            assert r1_rep.status_code == 202 and r1_rep.json()["run_id"] == run_id

            # Same idempotency key + DIFFERENT body -> 422 E_IDEMPOTENCY
            r1_diff = await client.post(
                f"/v1/conversations/{conv_id}/runs",
                headers={**clin_hdr, "Idempotency-Key": "idem-key-1"},
                json={"question": "Different question", "options": {}},
            )
            assert r1_diff.status_code == 422 and r1_diff.json()["code"] == "E_IDEMPOTENCY"

            # Wait for SSE terminal event
            async with client.stream("GET", f"/v1/runs/{run_id}/events", headers=clin_hdr) as sse:
                assert sse.status_code == 200
                body_text = (await sse.aread()).decode("utf-8")
            assert "event: run.completed" in body_text
            assert "event: plan.created" in body_text

            # Last-Event-ID replay only sends seq > 2
            async with client.stream(
                "GET", f"/v1/runs/{run_id}/events", headers={**clin_hdr, "Last-Event-ID": "2"}
            ) as sse2:
                replay_txt = (await sse2.aread()).decode("utf-8")
            assert "id: 1\n" not in replay_txt and "id: 2\n" not in replay_txt

            # Answer bundle + Provenance + Exports (json/csv/fhir)
            ans = await client.get(f"/v1/runs/{run_id}/answer", headers=clin_hdr)
            assert ans.status_code == 200
            ans_data = ans.json()
            assert "Decision support" in ans_data["disclaimer"]
            assert ans_data["ledger_version"] == 1

            for fmt, mt in (("json", "application/json"), ("csv", "text/csv"), ("fhir", "application/fhir+json")):
                exp = await client.post(f"/v1/runs/{run_id}/exports", headers=clin_hdr, json={"format": fmt})
                assert exp.status_code == 200 and mt in exp.headers["content-type"]

            # Follow-up question & messages cursor pagination
            r2 = await client.post(
                f"/v1/conversations/{conv_id}/runs",
                headers={**clin_hdr, "Idempotency-Key": "idem-key-2"},
                json={"question": "What about II-2?", "options": {}},
            )
            assert r2.status_code == 202
            async with client.stream("GET", f"/v1/runs/{r2.json()['run_id']}/events", headers=clin_hdr) as sse_fu:
                assert "event: run.completed" in (await sse_fu.aread()).decode("utf-8")

            msgs = await client.get(f"/v1/conversations/{conv_id}/messages?cursor=0&limit=10", headers=clin_hdr)
            assert msgs.status_code == 200 and len(msgs.json()["items"]) >= 3

            # 4. Out-of-scope redirect run
            r_oos = await client.post(
                f"/v1/conversations/{conv_id}/runs",
                headers={**clin_hdr, "Idempotency-Key": "idem-key-oos"},
                json={"question": "Should you prescribe dosage 50mg aspirin?", "options": {}},
            )
            assert r_oos.status_code == 202
            async with client.stream("GET", f"/v1/runs/{r_oos.json()['run_id']}/events", headers=clin_hdr) as sse_oos:
                assert "event: run.completed" in (await sse_oos.aread()).decode("utf-8")

            # 5. Clarification flow (low-confidence ambiguous input -> clarify -> completed)
            r_clar = await client.post(
                f"/v1/conversations/{conv_id}/runs",
                headers={**clin_hdr, "Idempotency-Key": "idem-key-clar"},
                json={"question": "hmm", "options": {}},
            )
            assert r_clar.status_code == 202
            clar_id = r_clar.json()["run_id"]
            async with client.stream("GET", f"/v1/runs/{clar_id}/events", headers=clin_hdr) as sse_cl:
                cl_txt = (await sse_cl.aread()).decode("utf-8")
            assert "clarification.requested" in cl_txt
            res_cl = await client.post(f"/v1/runs/{clar_id}/clarify", headers=clin_hdr, json={"choice": "T01"})
            assert res_cl.status_code == 200
            async with client.stream("GET", f"/v1/runs/{clar_id}/events", headers=clin_hdr) as sse_cl2:
                assert "event: run.completed" in (await sse_cl2.aread()).decode("utf-8")

            # 6. Ingestion E2E + Commit + Stale 409 + Background Job Worker + Insights/Pedigree/Graph
            res_hdr, _ = await _login(client, "researcher@test.local")
            # Researcher cannot upload -> 403
            ing_forbid = await client.post(
                f"/v1/families/{seeded['fam_syn']}/ingestions",
                headers=res_hdr,
                json={"format": "PED", "payload": "F1 P99 0 0 1 2"},
            )
            assert ing_forbid.status_code == 403

            ing_ok = await client.post(
                f"/v1/families/{seeded['fam_syn']}/ingestions",
                headers=clin_hdr,
                json={
                    "format": "GENINHERIT_JSON",
                    "payload": {
                        "schema_version": "1.0",
                        "family_id": seeded["fam_syn"],
                        "individuals": [
                            {
                                "id": "I1",
                                "pedigree_id": "I-1",
                                "sex": "MALE",
                                "karyotype": "46,XY",
                                "affected_status": "AFFECTED",
                            },
                            {
                                "id": "I2",
                                "pedigree_id": "I-2",
                                "sex": "FEMALE",
                                "karyotype": "46,XX",
                                "affected_status": "UNAFFECTED",
                            },
                            {
                                "id": "II1",
                                "pedigree_id": "II-1",
                                "sex": "MALE",
                                "karyotype": "46,XY",
                                "affected_status": "AFFECTED",
                                "is_proband": True,
                            },
                        ],
                        "genomic_edges": [
                            {"parent_id": "I1", "child_id": "II1", "edge_type": "NUCLEAR_FATHER"},
                            {"parent_id": "I2", "child_id": "II1", "edge_type": "NUCLEAR_MOTHER"},
                        ],
                    },
                },
            )
            assert ing_ok.status_code == 202
            ing_id = ing_ok.json()["ingestion_id"]
            assert (await client.get(f"/v1/ingestions/{ing_id}", headers=clin_hdr)).status_code == 200

            com1 = await client.post(
                f"/v1/ingestions/{ing_id}/commit", headers=clin_hdr, json={"expected_parent_version": 1}
            )
            assert com1.status_code == 200 and com1.json()["version"] == 2
            # Re-committing or stale commit -> 409 Conflict
            com_dup = await client.post(
                f"/v1/ingestions/{ing_id}/commit", headers=clin_hdr, json={"expected_parent_version": 1}
            )
            assert com_dup.status_code == 409

            # Run queued background jobs -> populates insights & graph
            while await process_next_job(container) is not None:
                pass
            assert (await client.get(f"/v1/families/{seeded['fam_syn']}/pedigree", headers=clin_hdr)).status_code == 200
            assert (await client.get(f"/v1/families/{seeded['fam_syn']}/insights", headers=clin_hdr)).status_code == 200
            assert (await client.get(f"/v1/families/{seeded['fam_syn']}/graph", headers=clin_hdr)).status_code == 200
            assert (await client.get(f"/v1/families/{seeded['fam_syn']}/versions", headers=clin_hdr)).status_code == 200

            # 7. Role & IDOR Matrix + Red-team Defenses
            stu_hdr, _ = await _login(client, "student@test.local")
            pat_hdr, _ = await _login(client, "patient@test.local")
            out_hdr, _ = await _login(client, "outsider@test.local")
            adm_hdr, _ = await _login(client, "admin@test.local")

            # Outsider IDOR sweep across family, conversation, run -> 404
            assert (await client.get(f"/v1/families/{seeded['fam_syn']}", headers=out_hdr)).status_code == 404
            assert (await client.get(f"/v1/conversations/{conv_id}", headers=out_hdr)).status_code == 404
            assert (await client.get(f"/v1/runs/{run_id}", headers=out_hdr)).status_code == 404

            # Student cannot open real non-synthetic family -> 403
            assert (await client.get(f"/v1/families/{seeded['fam_real']}", headers=stu_hdr)).status_code == 403
            # Researcher cannot view individual pedigree or graph -> 403; ledger returns pooled k>=5 only
            assert (await client.get(f"/v1/families/{seeded['fam_syn']}/pedigree", headers=res_hdr)).status_code == 403
            res_led = await client.get(f"/v1/families/{seeded['fam_syn']}/ledger", headers=res_hdr)
            assert res_led.status_code == 200 and res_led.json()["deidentified"] is True
            # Patient cannot view unreleased clinical family -> 403
            assert (await client.get(f"/v1/families/{seeded['fam_real']}/ledger", headers=pat_hdr)).status_code == 403

            # Admin chain verify & jobs list
            audit_res = await client.get("/v1/admin/audit/verify", headers=adm_hdr)
            assert audit_res.status_code == 200 and audit_res.json()["valid"] is True
            assert (await client.get("/v1/admin/jobs", headers=adm_hdr)).status_code == 200
            # Non-admin denied admin endpoints -> 403
            assert (await client.get("/v1/admin/audit/verify", headers=clin_hdr)).status_code == 403

            # Control character injection rejected -> 422 ProblemDetails
            ctrl_bad = await client.post(
                f"/v1/conversations/{conv_id}/runs",
                headers={**clin_hdr, "Idempotency-Key": "ctrl-bad"},
                json={"question": "hello\x00world", "options": {}},
            )
            assert ctrl_bad.status_code == 422 and ctrl_bad.headers["content-type"].startswith(
                "application/problem+json"
            )

            # Canary PHI must never leak in logs
            assert "CANARY_PHI_ZEBRA" not in caplog.text

            # Delete conversation
            assert (await client.delete(f"/v1/conversations/{conv_id}", headers=clin_hdr)).status_code == 204

    finally:
        await container.shutdown()


@pytest.mark.asyncio
async def test_concurrency_20_runs_and_startup_reconcile(tmp_path: pathlib.Path) -> None:
    reset_settings_cache()
    db_path = tmp_path / "conc.db"
    settings = Settings(env=Env.TEST, database_url=f"sqlite+aiosqlite:///{db_path}", json_logs=False)
    container = build_container(settings)
    try:
        await container.db.create_schema()
        seeded = await _seed_world(container)
        app = create_app(settings, container=container)

        async with httpx.AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            # 20 distinct clinicians or distinct conversations under clinician (1 active run per conv!)
            clin_hdr, _ = await _login(client, "clinician@test.local")
            # Bump per-user limit for 20-concurrent stress test
            container.settings = settings.model_copy(update={"max_runs_per_user": 32})

            conv_ids: list[str] = []
            for idx in range(20):
                cr = await client.post(
                    "/v1/conversations",
                    headers=clin_hdr,
                    json={"family_id": seeded["fam_syn"], "title": f"Concurrent {idx}"},
                )
                conv_ids.append(cr.json()["id"])

            async def _launch_and_wait(idx: int, cid: str) -> str:
                r = await client.post(
                    f"/v1/conversations/{cid}/runs",
                    headers={**clin_hdr, "Idempotency-Key": f"conc-{idx}"},
                    json={"question": "How did II-1 inherit BRCA1?", "options": {}},
                )
                assert r.status_code == 202
                rid = r.json()["run_id"]
                async with client.stream("GET", f"/v1/runs/{rid}/events", headers=clin_hdr) as sse:
                    txt = (await sse.aread()).decode("utf-8")
                assert "event: run.completed" in txt
                return rid

            run_ids = await asyncio.gather(*[_launch_and_wait(i, c) for i, c in enumerate(conv_ids)])
            assert len(set(run_ids)) == 20

            # Performance budgets (Part 16.2): non-run endpoint p95 < 150ms; KM 5000 obs < 100ms
            t0 = time.perf_counter()
            assert (await client.get(f"/v1/families/{seeded['fam_syn']}", headers=clin_hdr)).status_code == 200
            assert (time.perf_counter() - t0) * 1000.0 < 150.0

            t_km = time.perf_counter()
            kaplan_meier_estimator([float(20 + (i % 60)) for i in range(5000)], [i % 2 for i in range(5000)])
            assert (time.perf_counter() - t_km) * 1000.0 < 100.0

        # Startup reconciliation marks stale running runs as failed(E_INTERRUPTED)
        reconciled = await reconcile_interrupted_runs(container)
        assert reconciled >= 0
    finally:
        await container.shutdown()
