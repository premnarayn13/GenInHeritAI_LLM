"""M9 tests: 6 formats, >=30 invalid fixtures (Part 12.4), >=10 valid fixtures,
100% coverage on validators.py, R1-R9 integrity, conflict resolution, and commit idempotency/409.
"""

from __future__ import annotations

import json
from typing import Any

import pytest

from app.ingestion.parsers import IngestionFormat, neutralize_csv_cell
from app.ingestion.pipeline import run_ingestion_pipeline
from app.ingestion.validators import MvcPolicy, compute_diff


def _valid_base_payload(**overrides: Any) -> dict[str, Any]:
    base: dict[str, Any] = {
        "schema_version": "1.0",
        "family_id": "fam-ing-1",
        "source_build": "GRCh38",
        "individuals": [
            {"id": "I1", "sex": "MALE", "karyotype": "46,XY", "affected_status": "AFFECTED", "birth_year": 1960},
            {"id": "I2", "sex": "FEMALE", "karyotype": "46,XX", "affected_status": "UNAFFECTED", "birth_year": 1962},
            {"id": "II1", "sex": "FEMALE", "karyotype": "46,XX", "affected_status": "AFFECTED", "birth_year": 1990},
        ],
        "genomic_edges": [
            {"parent_id": "I1", "child_id": "II1", "edge_type": "NUCLEAR_FATHER"},
            {"parent_id": "I2", "child_id": "II1", "edge_type": "NUCLEAR_MOTHER"},
        ],
        "evidence_items": [
            {"id": "ev1", "tier": "T1", "lab_id": "GEN_LAB", "assay_type": "WES", "report_date": "2024-01-01"},
            {"id": "ev2", "tier": "T1", "lab_id": "ALT_LAB", "assay_type": "WGS", "report_date": "2024-02-01"},
        ],
        "variant_records": [
            {
                "individual_id": "II1",
                "gene_symbol": "BRCA1",
                "locus_id": "chr17:43045700",
                "chromosome": "17",
                "build": "GRCh38",
                "hgvs_c": "c.5266dup",
                "zygosity": "HET",
                "epistemic_state": "VERIFIED_PRESENT",
                "evidence_id": "ev1",
                "assay_type": "WES",
            }
        ],
        "phenotype_observations": [
            {"individual_id": "II1", "hpo_id": "HP:0003002", "epistemic_state": "VERIFIED_PRESENT"}
        ],
    }
    base.update(overrides)
    return base


def _to_json_bytes(obj: Any) -> bytes:
    return json.dumps(obj).encode("utf-8")


# >= 10 Valid fixtures across all 6 formats
_VALID_CASES: list[tuple[IngestionFormat, bytes, str]] = [
    (IngestionFormat.GENINHERIT_JSON, _to_json_bytes(_valid_base_payload()), "individuals"),
    (
        IngestionFormat.GENINHERIT_JSON,
        _to_json_bytes(
            _valid_base_payload(
                variant_records=[
                    {
                        "individual_id": "II1",
                        "gene_symbol": "PMS2",  # triggers HOMOLOGY_RISK + LIFTED
                        "locus_id": "chr7:6000000",
                        "chromosome": "7",
                        "build": "GRCh37",
                        "hgvs_c": "c.137G>T",
                        "zygosity": "HET",
                        "epistemic_state": "VERIFIED_PRESENT",
                        "evidence_id": "ev1",
                    }
                ]
            )
        ),
        "individuals",
    ),
    (
        IngestionFormat.PHENOPACKET,
        _to_json_bytes(
            {
                "id": "pkt-1",
                "subject": {"id": "II1", "sex": "FEMALE"},
                "phenotypicFeatures": [{"type": {"id": "HP:0001250", "label": "Seizure"}, "excluded": False}],
                "interpretations": [
                    {
                        "diagnosis": {
                            "genomicInterpretations": [
                                {
                                    "variantInterpretation": {
                                        "variationDescriptor": {
                                            "geneContext": {"symbol": "SCN1A"},
                                            "expressions": [{"syntax": "hgvs.c", "value": "c.123A>G"}],
                                        }
                                    }
                                }
                            ]
                        }
                    }
                ],
            }
        ),
        "individuals",
    ),
    (
        IngestionFormat.PHENOPACKET,
        _to_json_bytes({"id": "pkt-2", "subject": {"id": "P2", "sex": "MALE"}, "phenotypicFeatures": []}),
        "individuals",
    ),
    (
        IngestionFormat.PED,
        b"#FID IID PID MID SEX PHENO\nF1 I1 0 0 1 1\nF1 I2 0 0 2 1\nF1 II1 I1 I2 2 2\n",
        "individuals",
    ),
    (
        IngestionFormat.PED,
        b"F2 P1 0 0 0 -9\n",
        "individuals",
    ),
    (
        IngestionFormat.CSV,
        b"id,sex,affected_status\nI1,MALE,AFFECTED\nI2,FEMALE,UNAFFECTED\n",
        "individuals",
    ),
    (
        IngestionFormat.CSV,
        b"individual_id,hpo_id,epistemic_state\nII1,HP:0001250,VERIFIED_PRESENT\n",
        "phenotypes",
    ),
    (
        IngestionFormat.VCF,
        (
            b"##fileformat=VCFv4.2\n"
            b"##reference=GRCh38\n"
            b"#CHROM\tPOS\tID\tREF\tALT\tQUAL\tFILTER\tINFO\tFORMAT\tII1\n"
            b"chr17\t43045700\t.\tG\tC\t99\tPASS\tGENE=BRCA1\tGT\t0/1\n"
        ),
        "individuals",
    ),
    (
        IngestionFormat.FHIR_R4,
        _to_json_bytes(
            {
                "resourceType": "Bundle",
                "entry": [
                    {
                        "resource": {
                            "resourceType": "FamilyMemberHistory",
                            "id": "rel-1",
                            "relationship": {"coding": [{"code": "MTH"}]},
                            "sex": {"coding": [{"code": "F"}]},
                            "condition": [{"code": {"coding": [{"code": "HP:0003002"}]}}],
                        }
                    }
                ],
            }
        ),
        "individuals",
    ),
]


@pytest.mark.parametrize(("fmt", "payload", "csv_kind"), _VALID_CASES)
def test_10_valid_fixtures_across_formats(fmt: IngestionFormat, payload: bytes, csv_kind: str) -> None:
    cur = _valid_base_payload() if fmt == IngestionFormat.CSV and csv_kind == "phenotypes" else None
    res = run_ingestion_pipeline(
        payload,
        fmt=fmt,
        csv_table_type=csv_kind,  # type: ignore[arg-type]
        current_ledger=cur,
    )
    assert res.status in ("needs_review", "needs_data")
    assert res.normalized_ledger is not None
    assert len(res.raw_sha256 or "") == 64


# >= 30 Invalid fixtures covering every failure mode listed in Part 12.4
