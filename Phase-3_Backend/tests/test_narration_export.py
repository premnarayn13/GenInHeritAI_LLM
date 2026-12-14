"""M10 tests: Role policy filter (F099), de-id canary proof (F006), F103 numeric/hedging/FK<=9 checks,
F100 fallback to F101 on drift/banned phrase/unavailable, and FHIR R4 / JSON / CSV exports.
"""

from __future__ import annotations

import json
from types import SimpleNamespace
from typing import Any

import pytest

from app.fhir.mappers import (
    FhirBundle,
    export_answer_csv,
    export_answer_fhir_json,
    export_answer_json,
    export_format_bytes,
)
from app.orchestrator.narration import (
    apply_role_policy_filter,
    attach_citations,
    deidentify_for_narrator,
    flesch_kincaid_grade,
    generate_verified_narrative,
    render_template_narrative,
    validate_narrative_output,
)


def _sample_core_answer() -> dict[str, Any]:
    return {
        "run_id": "run_001",
        "intent": "T03",
        "ledger_version": 7,
        "headline": "Autosomal dominant transmission supported for BRCA1",
        "claims": [
            {
                "claim_id": "claim_1",
                "individual_id": "II-1 (Jane Doe)",
                "gene": "BRCA1",
                "status": "VERIFIED_PRESENT",
                "statement": "II-1 (Jane Doe) carries c.5266dupC detected on 2024-03-15",
                "values": [0.75],
                "evidence_ids": ["ev_lab_1"],
            }
        ],
        "verified": [
            {"id": "v1", "individual_id": "II-1", "label": "BRCA1 carrier", "epistemic_state": "VERIFIED_PRESENT"}
        ],
        "inferred": [{"id": "inf1", "label": "AD posterior", "posterior": 0.75}],
        "unknown": [{"id": "unk1", "label": "III-1 status", "resolution": "targeted testing"}],
        "hypotheses": [{"id": "AD", "status": "LIKELY", "posterior": 0.75}],
        "aggregate_counts": {"Gen1": 2, "Gen2": 10},
        "visuals": [
            {"id": "pedigree-main", "kind": "pedigree", "role_visibility": ["CLINICIAN", "PATIENT_MEDIATED"]},
            {"id": "hyp-ranking", "kind": "plotly", "role_visibility": ["CLINICIAN"]},
        ],
    }


def test_role_policy_filter_and_citations() -> None:
    core = _sample_core_answer()

    # RESEARCHER loses individual-level rows & pedigree visuals, gains k>=5 suppressed aggregates
    res_view = apply_role_policy_filter(core, "RESEARCHER")
    assert res_view["verified"] == []
    assert all(v["kind"] != "pedigree" for v in res_view["visuals"])
    assert res_view["aggregates"]["bins"][0]["suppressed"] is True

    # PATIENT_MEDIATED strips posterior numbers and clinician-only visuals
    pm_view = apply_role_policy_filter(core, "PATIENT_MEDIATED")
    assert "posterior" not in pm_view["hypotheses"][0]
    assert all("PATIENT_MEDIATED" in v["role_visibility"] for v in pm_view["visuals"])

    cited = attach_citations(core, {"claim_1": ["KB_BRCA1"]})
    assert "ev_lab_1" in cited["citations"]
    assert "KB_BRCA1" in cited["citations"]


def test_deidentification_canary_proof() -> None:
    core = _sample_core_answer()
    core["claims"][0]["statement"] = "Jane Doe DOB 1988-04-12 lab=LAB_XYZ_SECRET c.5266dupC in II-1"
    payload = deidentify_for_narrator(core)
    dumped = json.dumps(payload.model_dump())

    # Canary PHI tokens MUST NEVER reach narrator payload
    for canary in ("Jane Doe", "1988-04-12", "LAB_XYZ_SECRET", "c.5266dupC", "II-1", "ev_lab_1"):
        assert canary not in dumped
    assert "INDIVIDUAL_" in dumped
    assert 0.75 in payload.allowed_numbers


@pytest.mark.asyncio
async def test_narrator_f100_f101_f103_guards_and_fk_grade() -> None:
    core = _sample_core_answer()

    # Valid external output passes F103
    class GoodNarrator:
        async def narrate(self, _payload: Any) -> Any:
            return SimpleNamespace(
                text="[claim_1] INDIVIDUAL_A carrier finding is consistent with AD at 75.0%. "
                "Other relatives remain unknown."
            )

    text_ok, fell_back = await generate_verified_narrative(
        core, narrator_client=GoodNarrator(), enable_external_narrator=True
    )
    assert fell_back is False
    assert "75.0%" in text_ok

    # Unverified fabricated number (99.9%) triggers F103 rejection & fallback to F101
    class DriftNarrator:
        async def narrate(self, _payload: Any) -> Any:
            return SimpleNamespace(text="[claim_1] Risk is 99.9% consistent with AD and unknown elsewhere.")

    text_fb, fell_back2 = await generate_verified_narrative(
        core, narrator_client=DriftNarrator(), enable_external_narrator=True
    )
    assert fell_back2 is True
    assert "99.9" not in text_fb

    # Banned phrase fails F103
    bad_check = validate_narrative_output("[claim_1] This definitely proves AD; some remain unknown.", core)
    assert bad_check.passed is False
    assert any("Banned" in r for r in bad_check.reasons)

    # PATIENT_MEDIATED template output achieves Flesch-Kincaid <= 9.0
    pm_filtered = apply_role_policy_filter(core, "PATIENT_MEDIATED")
    pm_text = render_template_narrative(pm_filtered)
    assert flesch_kincaid_grade(pm_text) <= 9.0


def test_exports_json_csv_and_fhir_r4_roundtrip() -> None:
    core = _sample_core_answer()
    core["claims"][0]["value"] = "=CMD('evil')"
    ledger = {
        "individuals": [{"id": "II-1", "sex": "FEMALE", "is_proband": True}],
        "variant_records": [
            {
                "individual_id": "II-1",
                "gene_symbol": "BRCA1",
                "hgvs_c": "c.5266dup",
                "zygosity": "HET",
                "epistemic_state": "VERIFIED_PRESENT",
            }
        ],
        "phenotype_observations": [{"individual_id": "II-1", "hpo_id": "HP:0003002", "hpo_label": "Breast carcinoma"}],
    }

    json_bytes = export_answer_json(core)
    parsed_json = json.loads(json_bytes.decode("utf-8"))
    assert parsed_json["ledger_version"] == 7
    assert "Decision support only" in parsed_json["disclaimer"]

    csv_bytes, csv_mt = export_format_bytes(core, fmt="csv")
    assert "text/csv" in csv_mt
    assert "Decision support only" in csv_bytes.decode("utf-8")

    # Spreadsheet formula injection neutralised on export
    core_inj = {**core, "verified": [{"id": "=EVIL()", "label": "=1+1"}]}
    inj_csv = export_answer_csv(core_inj).decode("utf-8")
    assert "'=EVIL()" in inj_csv

    # FHIR R4 round-trip for CLINICIAN includes FamilyMemberHistory + Observation + DiagnosticReport
    fhir_bytes = export_answer_fhir_json(core, ledger_snapshot=ledger, role="CLINICIAN")
    bundle = FhirBundle.model_validate_json(fhir_bytes.decode("utf-8"))
    rtypes = {e.resource.resourceType for e in bundle.entry}
    assert rtypes == {"FamilyMemberHistory", "Observation", "DiagnosticReport"}

    # RESEARCHER FHIR export contains NO individual FamilyMemberHistory resources
    fhir_res_bytes, fhir_mt = export_format_bytes(core, fmt="fhir", ledger_snapshot=ledger, role="RESEARCHER")
    assert fhir_mt == "application/fhir+json"
    res_bundle = FhirBundle.model_validate_json(fhir_res_bytes.decode("utf-8"))
    assert {e.resource.resourceType for e in res_bundle.entry} == {"DiagnosticReport"}
