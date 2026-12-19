"""Additional coverage tests for services, API routers, SSRF/hashing, viz spec guards, and lifespan."""

from __future__ import annotations

import pathlib
import socket
from types import SimpleNamespace
from typing import Any

import httpx
import pytest
from httpx import ASGITransport
from pydantic import BaseModel

from app.clients.models import ModelHealth
from app.core.config import Env, Settings, reset_settings_cache
from app.core.errors import ConflictError, PolicyError, ScopeError, ValidationError
from app.core.hashing import blake2b_hex, canonical_json_bytes
from app.core.security import AccessLevel, Principal, hash_password
from app.core.ssrf import _is_forbidden_ip, validate_outbound_url
from app.ingestion.parsers import IngestionFormat
from app.main import create_app
from app.services import conversation_service, family_service, ingestion_service, run_service
from app.services.container import AppContainer, build_container
from app.services.job_worker import mark_active_runs_aborted, process_next_job
from app.store.models import FamilyAccessRow, JobRow, RunRow
from app.store.repositories import AuthRepository, JobRepository, LedgerRepository
from app.viz.specs import (
    AccessibleDataTable,
    GraphSpec,
    PedigreeBounds,
    PedigreeLegendItem,
    PedigreeNode,
    PedigreeSpec,
    PlotlySpec,
    TableColumn,
    TableSpec,
    VisualPlan,
    VisualProvenance,
)


class _DummyModel(BaseModel):
    x: int
    tags: frozenset[str]


def test_hashing_and_ssrf_edge_cases(monkeypatch: pytest.MonkeyPatch) -> None:
    dm = _DummyModel(x=3, tags=frozenset({"b", "a"}))
    raw = canonical_json_bytes({"m": dm, "s": {2, 1}})
    assert b'"s":[1,2]' in raw
    assert b'"tags":["a","b"]' in canonical_json_bytes({"tags": frozenset({"b", "a"})})
    assert len(blake2b_hex(dm)) == 64

    with pytest.raises(TypeError, match="not canonicalisable"):
        canonical_json_bytes(object())

    assert _is_forbidden_ip("not-an-ip") is True

    def _raise_gai(*_a: object, **_kw: object) -> list[object]:
        raise socket.gaierror("dns down")

    monkeypatch.setattr(socket, "getaddrinfo", _raise_gai)
    with pytest.raises(ValidationError, match="DNS resolution failed"):
        validate_outbound_url("https://api.groq.com/v1", allowed_hosts=("api.groq.com",), resolve_dns=True)


def test_viz_spec_safety_validators() -> None:
    dt = AccessibleDataTable(columns=[TableColumn(key="k", label="K")], rows=[["a"]])
    prov = VisualProvenance(function_ids=["F091"])

    with pytest.raises(ValueError, match="non-empty"):
        TableSpec(
            id="t1",
            title="   ",
            alt_text="Alt",
            data_table=dt,
            provenance=prov,
            role_visibility=["CLINICIAN"],
            columns=[TableColumn(key="k", label="K")],
            rows=[["v"]],
        )

    with pytest.raises(ValueError, match="disallowed plotly trace keys"):
        PlotlySpec(
            id="p1",
            title="T",
            alt_text="A",
            data_table=dt,
            provenance=prov,
            role_visibility=["CLINICIAN"],
            data=[{"type": "bar", "bad_key": 1}],
        )

    with pytest.raises(ValueError, match="disallowed plotly layout keys"):
        PlotlySpec(
            id="p2",
            title="T",
            alt_text="A",
            data_table=dt,
            provenance=prov,
            role_visibility=["CLINICIAN"],
            data=[{"type": "bar", "x": [1], "y": [2]}],
            layout={"bad_layout": 1},
        )

    with pytest.raises(ValueError, match="disallowed plotly config keys"):
        PlotlySpec(
            id="p3",
            title="T",
            alt_text="A",
            data_table=dt,
            provenance=prov,
            role_visibility=["CLINICIAN"],
            data=[{"type": "bar", "x": [1], "y": [2]}],
            config={"evil": True},
        )

    with pytest.raises(ValueError, match="raw hex color"):
        PlotlySpec(
            id="p4",
            title="T",
            alt_text="A",
            data_table=dt,
            provenance=prov,
            role_visibility=["CLINICIAN"],
            data=[{"type": "bar", "marker": {"color": "#ff0000"}}],
        )

    with pytest.raises(ValueError, match="disallowed script or external URL"):
        PlotlySpec(
            id="p5",
            title="T",
            alt_text="A",
            data_table=dt,
            provenance=prov,
            role_visibility=["CLINICIAN"],
            data=[{"type": "bar", "text": ["https://evil.example"]}],
        )

    with pytest.raises(ValueError, match="disallowed key"):
        PlotlySpec(
            id="p6",
            title="T",
            alt_text="A",
            data_table=dt,
            provenance=prov,
            role_visibility=["CLINICIAN"],
            data=[{"type": "bar", "meta": {"<script>": "x"}}],
        )

    with pytest.raises(ValueError, match="512 KB"):
        PlotlySpec(
            id="p7",
            title="T",
            alt_text="A",
            data_table=dt,
            provenance=prov,
            role_visibility=["CLINICIAN"],
            data=[{"type": "scatter", "x": list(range(120000))}],
        )

    with pytest.raises(ValueError, match="semantic token"):
        PedigreeLegendItem(token="not_a_token", label="Bad")

    with pytest.raises(ValueError, match="disallowed script"):
        GraphSpec(
            id="g1",
            title="Flow",
            alt_text="Flow alt",
            data_table=dt,
            provenance=prov,
            role_visibility=["CLINICIAN"],
            nodes=[{"id": "1"}],
            edges=[],
            mermaid="graph TD; A-->B; javascript:alert(1)",
        )

    with pytest.raises(ValueError, match="raw hex colors"):
        GraphSpec(
            id="g2",
            title="Flow",
            alt_text="Flow alt",
            data_table=dt,
            provenance=prov,
            role_visibility=["CLINICIAN"],
            nodes=[{"id": "1"}],
            edges=[],
            mermaid="graph TD; style A fill:#123456",
        )

    ped = PedigreeSpec(
        id="ped1",
        title="Ped",
        alt_text="Ped alt",
        primary=True,
        data_table=dt,
        provenance=prov,
        role_visibility=["CLINICIAN"],
        nodes=[PedigreeNode(id="I1", label="I-1", sex="MALE", generation=1, x=0, y=0)],
        edges=[],
        couples=[],
        sibships=[],
        twins=[],
        legend=[PedigreeLegendItem(token="state_verified_present", label="Present")],
        bounds=PedigreeBounds(min_x=0, max_x=10, min_y=0, max_y=10, width=10, height=10),
    )
    assert ped.kind == "pedigree"

    t_prim = TableSpec(
        id="t_prim",
        title="Table",
        alt_text="Table alt",
        primary=True,
        data_table=dt,
        provenance=prov,
        role_visibility=["CLINICIAN"],
        columns=[TableColumn(key="k", label="K")],
        rows=[["a"]],
    )
    t_sec = TableSpec(
        id="t_sec",
        title="Table 2",
        alt_text="Table alt 2",
        primary=False,
        data_table=dt,
        provenance=prov,
        role_visibility=["CLINICIAN"],
        columns=[TableColumn(key="k", label="K")],
        rows=[["b"]],
    )

    assert VisualPlan(visuals=[], primary_id=None).visuals == []
    with pytest.raises(ValueError, match="primary_id must be None"):
        VisualPlan(visuals=[], primary_id="x")
    with pytest.raises(ValueError, match="exactly one visual"):
        VisualPlan(visuals=[t_sec], primary_id="t_sec")
    with pytest.raises(ValueError, match="primary_id must match"):
        VisualPlan(visuals=[t_prim, t_sec], primary_id="wrong")


async def _seed_service_world(container: AppContainer) -> dict[str, Any]:
    async with container.db.session() as session:
        auth = AuthRepository(session, container.clock, container.ids)
        pw = hash_password("ServiceTestPass123!")
        u_clin = await auth.create_user(
            email="svc_clin@t.local", display_name="Clin", role="CLINICIAN", password_hash=pw
        )
        u_res = await auth.create_user(email="svc_res@t.local", display_name="Res", role="RESEARCHER", password_hash=pw)
        u_stu = await auth.create_user(email="svc_stu@t.local", display_name="Stu", role="STUDENT", password_hash=pw)
        u_pat = await auth.create_user(
            email="svc_pat@t.local", display_name="Pat", role="PATIENT_MEDIATED", password_hash=pw
        )
        u_adm = await auth.create_user(email="svc_adm@t.local", display_name="Adm", role="ADMIN", password_hash=pw)
        u_dis = await auth.create_user(email="svc_dis@t.local", display_name="Dis", role="CLINICIAN", password_hash=pw)
        u_dis.status = "disabled"

        led = LedgerRepository(
            session,
            container.clock,
            container.ids,
            container.settings.master_key_bytes(),
            container.settings.master_data_key_id,
        )
        from app.core.security import AccessScope

        fam_syn = await led.create_family(
            AccessScope(principal_id=u_clin.id, role="CLINICIAN", required_level=AccessLevel.ADMIN),
            label="Syn Svc",
            is_synthetic=True,
        )
        fam_real = await led.create_family(
            AccessScope(
                principal_id=u_clin.id,
                role="CLINICIAN",
                required_level=AccessLevel.ADMIN,
                is_synthetic_family=False,
            ),
            label="Real Svc",
            is_synthetic=False,
        )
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
                FamilyAccessRow(
                    user_id=u_pat.id,
                    family_id=fam_syn.id,
                    access_level="read",
                    released_view=False,
                    granted_by=u_clin.id,
                    created_at=now,
                ),
            ]
        )
        await session.flush()
        await led.commit_version(
            AccessScope(
                principal_id=u_clin.id,
                role="CLINICIAN",
                family_id=fam_syn.id,
                required_level=AccessLevel.WRITE,
            ),
            expected_parent_version=0,
            individuals=[
                {"id": "I1", "pedigree_id": "I-1", "sex": "MALE", "affected_status": "AFFECTED"},
                {"id": "I2", "pedigree_id": "I-2", "sex": "FEMALE", "affected_status": "UNAFFECTED"},
                {
                    "id": "II1",
                    "pedigree_id": "II-1",
                    "sex": "MALE",
                    "affected_status": "AFFECTED",
                    "is_proband": True,
                },
            ],
            genomic_edges=[
                {"parent_id": "I1", "child_id": "II1", "edge_type": "NUCLEAR_FATHER"},
                {"parent_id": "I2", "child_id": "II1", "edge_type": "NUCLEAR_MOTHER"},
            ],
            evidence_items=[{"id": "ev1", "tier": "T1", "lab_id": "L1", "assay_type": "WES"}],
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
            phenotype_observations=[{"individual_id": "II1", "hpo_id": "HP:0003002", "hpo_label": "BC"}],
        )
        await session.commit()

    return {
        "fam_syn": fam_syn.id,
        "fam_real": fam_real.id,
        "clin": Principal(
            user_id=u_clin.id,
            role="CLINICIAN",
            family_scopes={fam_syn.id: AccessLevel.ADMIN, fam_real.id: AccessLevel.ADMIN},
            released_views={fam_syn.id: True, fam_real.id: True},
        ),
        "res": Principal(
            user_id=u_res.id,
            role="RESEARCHER",
            family_scopes={fam_syn.id: AccessLevel.READ},
        ),
        "stu": Principal(
            user_id=u_stu.id,
            role="STUDENT",
            family_scopes={fam_syn.id: AccessLevel.READ, fam_real.id: AccessLevel.READ},
        ),
        "pat_unrel": Principal(
            user_id=u_pat.id,
            role="PATIENT_MEDIATED",
            family_scopes={fam_syn.id: AccessLevel.READ},
            released_views={fam_syn.id: False},
        ),
        "pat_rel": Principal(
            user_id=u_pat.id,
            role="PATIENT_MEDIATED",
            family_scopes={fam_syn.id: AccessLevel.READ},
            released_views={fam_syn.id: True},
        ),
        "adm": Principal(user_id=u_adm.id, role="ADMIN"),
    }


@pytest.mark.asyncio
