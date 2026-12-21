"""Concurrent SSE + REST load harness for GenInherit backend (Part 16.2 & M11)."""

from __future__ import annotations

import argparse
import asyncio
import statistics
import sys
import tempfile
import time
from pathlib import Path

import httpx
from httpx import ASGITransport

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.core.config import Env, Settings, reset_settings_cache  # noqa: E402
from app.core.security import AccessLevel, AccessScope, hash_password  # noqa: E402
from app.main import create_app  # noqa: E402
from app.services.container import build_container  # noqa: E402
from app.store.repositories import AuthRepository, LedgerRepository  # noqa: E402


async def run_load_benchmark(*, concurrency: int = 20) -> int:
    """Launch `concurrency` concurrent consultations over ASGI + SQLite and verify zero lost events / 5xx."""
    reset_settings_cache()
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as td:
        db_path = Path(td) / "load_test.db"
        settings = Settings(
            env=Env.TEST,
            database_url=f"sqlite+aiosqlite:///{db_path}",
            json_logs=False,
            max_concurrent_runs=max(32, concurrency),
            max_runs_per_user=max(32, concurrency + 4),
            run_queue_size=max(64, concurrency * 2),
        )
        container = build_container(settings)
        try:
            await container.db.create_schema()
            async with container.db.session() as session:
                auth = AuthRepository(session, container.clock, container.ids)
                pw = hash_password("LoadTestStrongPass123!")
                user = await auth.create_user(
                    email="loadtester@test.local",
                    display_name="Load Tester",
                    role="CLINICIAN",
                    password_hash=pw,
                )
                led = LedgerRepository(
                    session,
                    container.clock,
                    container.ids,
                    settings.master_key_bytes(),
                    settings.master_data_key_id,
                )
                fam = await led.create_family(
                    AccessScope(principal_id=user.id, role="CLINICIAN", required_level=AccessLevel.ADMIN),
                    label="Load Family",
                    is_synthetic=True,
                )
                await led.commit_version(
                    AccessScope(
                        principal_id=user.id,
                        role="CLINICIAN",
                        family_id=fam.id,
                        required_level=AccessLevel.WRITE,
                    ),
                    expected_parent_version=0,
                    individuals=[
                        {
                            "id": "I1",
                            "pedigree_id": "I-1",
                            "sex": "MALE",
                            "karyotype": "46,XY",
                            "affected_status": "AFFECTED",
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
                    genomic_edges=[{"parent_id": "I1", "child_id": "II1", "edge_type": "NUCLEAR_FATHER"}],
                    evidence_items=[{"id": "ev1", "tier": "T1", "lab_id": "LAB1", "assay_type": "WES"}],
                    variant_records=[
                        {
                            "individual_id": "II1",
                            "gene_symbol": "BRCA1",
                            "locus_id": "loc1",
                            "chromosome": "17",
                            "hgvs_c": "c.5266dup",
                            "zygosity": "HET",
                            "epistemic_state": "VERIFIED_PRESENT",
                            "evidence_id": "ev1",
                        }
                    ],
                    phenotype_observations=[],
                )
                await session.commit()

            app = create_app(settings, container=container)
            async with httpx.AsyncClient(transport=ASGITransport(app=app), base_url="http://loadtest") as client:
                tok_r = await client.post(
                    "/v1/auth/token",
                    json={"email": "loadtester@test.local", "password": "LoadTestStrongPass123!"},
                )
                if tok_r.status_code != 200:
                    sys.stderr.write(f"Login failed: {tok_r.status_code}\n")
                    return 1
                hdrs = {"Authorization": f"Bearer {tok_r.json()['access_token']}"}

                conv_ids: list[str] = []
                for idx in range(concurrency):
                    cr = await client.post(
                        "/v1/conversations",
                        headers=hdrs,
                        json={"family_id": fam.id, "title": f"Load {idx}"},
                    )
                    conv_ids.append(cr.json()["id"])

                latencies_ms: list[float] = []
                statuses: list[int] = []
                completed = 0

                async def _one(i: int, cid: str) -> None:
                    nonlocal completed
                    t_start = time.perf_counter()
                    r = await client.post(
                        f"/v1/conversations/{cid}/runs",
                        headers={**hdrs, "Idempotency-Key": f"lt-{i}"},
                        json={"question": "How did II-1 inherit BRCA1?", "options": {}},
                    )
                    statuses.append(r.status_code)
                    if r.status_code != 202:
                        return
                    rid = r.json()["run_id"]
                    async with client.stream("GET", f"/v1/runs/{rid}/events", headers=hdrs) as sse:
                        raw = (await sse.aread()).decode("utf-8")
                    latencies_ms.append((time.perf_counter() - t_start) * 1000.0)
                    if "event: run.completed" in raw:
                        completed += 1

                t_all = time.perf_counter()
                await asyncio.gather(*[_one(i, cid) for i, cid in enumerate(conv_ids)])
                wall_s = time.perf_counter() - t_all

                server_errors = sum(1 for st in statuses if st >= 500)
                sorted_lats = sorted(latencies_ms) or [0.0]
                p50 = statistics.median(sorted_lats)
                p95 = sorted_lats[min(len(sorted_lats) - 1, int(len(sorted_lats) * 0.95))]
                sys.stdout.write(
                    f"Load test completed: runs={concurrency}, completed={completed}, 5xx={server_errors}, "
                    f"wall_s={wall_s:.2f}, p50_ms={p50:.1f}, p95_ms={p95:.1f}\n"
                )
                return 0 if (completed == concurrency and server_errors == 0) else 1
        finally:
            await container.shutdown()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Concurrent SSE load test for GenInherit backend")
    parser.add_argument("--concurrency", type=int, default=20, help="Number of concurrent runs")
    args = parser.parse_args(argv)
    return asyncio.run(run_load_benchmark(concurrency=int(args.concurrency)))


if __name__ == "__main__":
    raise SystemExit(main())
