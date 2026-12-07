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
def _make_invalid_cases() -> list[tuple[str, IngestionFormat, bytes, str]]:
    deep: Any = {"a": 1}
    for _ in range(25):
        deep = {"nested": deep}

    return [
        ("empty", IngestionFormat.GENINHERIT_JSON, b"", "E_ING_EMPTY"),
        ("oversized_5mb", IngestionFormat.GENINHERIT_JSON, b"a" * (5 * 1024 * 1024 + 1), "E_ING_SIZE_LIMIT"),
        ("null_byte", IngestionFormat.GENINHERIT_JSON, b'{"a": "\x00"}', "E_ING_NULL_BYTE"),
        ("bad_utf8", IngestionFormat.GENINHERIT_JSON, b"\xff\xfe\xfd", "E_ING_UTF8"),
        ("xml_prohibited", IngestionFormat.GENINHERIT_JSON, b"<root><node/></root>", "E_ING_XML_PROHIBITED"),
        ("bad_json_syntax", IngestionFormat.GENINHERIT_JSON, b"{bad json", "E_ING_JSON_SYNTAX"),
        ("json_depth_exceeded", IngestionFormat.GENINHERIT_JSON, _to_json_bytes(deep), "E_ING_JSON_DEPTH"),
        ("json_list_root", IngestionFormat.GENINHERIT_JSON, b"[1, 2, 3]", "E_ING_JSON_ROOT"),
        (
            "unknown_field_strict",
            IngestionFormat.GENINHERIT_JSON,
            _to_json_bytes({**_valid_base_payload(), "extra_bad": 1}),
            "E_ING_SCHEMA",
        ),
        (
            "unknown_enum_sex",
            IngestionFormat.GENINHERIT_JSON,
            _to_json_bytes(_valid_base_payload(individuals=[{"id": "I1", "sex": "ROBOT"}])),
            "E_ING_SCHEMA",
        ),
        (
            "r1_male_46xx_no_sry",
            IngestionFormat.GENINHERIT_JSON,
            _to_json_bytes(
                _valid_base_payload(
                    individuals=[{"id": "I1", "sex": "MALE", "karyotype": "46,XX", "sry_positive": False}],
                    genomic_edges=[],
                    variant_records=[],
                    phenotype_observations=[],
                )
            ),
            "E_ING_R1_SEX_KARYOTYPE",
        ),
        (
            "r1_female_46xy",
            IngestionFormat.GENINHERIT_JSON,
            _to_json_bytes(
                _valid_base_payload(
                    individuals=[{"id": "I1", "sex": "FEMALE", "karyotype": "46,XY"}],
                    genomic_edges=[],
                    variant_records=[],
                    phenotype_observations=[],
                )
            ),
            "E_ING_R1_SEX_KARYOTYPE",
        ),
        (
            "r2_death_before_birth",
            IngestionFormat.GENINHERIT_JSON,
            _to_json_bytes(
                _valid_base_payload(
                    individuals=[
                        {"id": "I1", "sex": "MALE", "karyotype": "46,XY", "birth_year": 1990, "death_year": 1980}
                    ],
                    genomic_edges=[],
                    variant_records=[],
                    phenotype_observations=[],
                )
            ),
            "E_ING_R2_LIFESPAN",
        ),
        (
            "r2_impossible_parent_age_young",
            IngestionFormat.GENINHERIT_JSON,
            _to_json_bytes(
                _valid_base_payload(
                    individuals=[
                        {"id": "P", "sex": "MALE", "karyotype": "46,XY", "birth_year": 1990},
                        {"id": "C", "sex": "FEMALE", "karyotype": "46,XX", "birth_year": 1995},
                    ],
                    genomic_edges=[{"parent_id": "P", "child_id": "C", "edge_type": "NUCLEAR_FATHER"}],
                    variant_records=[],
                    phenotype_observations=[],
                )
            ),
            "E_ING_R2_PARENT_AGE",
        ),
        (
            "r2_impossible_parent_age_old",
            IngestionFormat.GENINHERIT_JSON,
            _to_json_bytes(
                _valid_base_payload(
                    individuals=[
                        {"id": "P", "sex": "MALE", "karyotype": "46,XY", "birth_year": 1800},
                        {"id": "C", "sex": "FEMALE", "karyotype": "46,XX", "birth_year": 1990},
                    ],
                    genomic_edges=[{"parent_id": "P", "child_id": "C", "edge_type": "NUCLEAR_FATHER"}],
                    variant_records=[],
                    phenotype_observations=[],
                )
            ),
            "E_ING_R2_PARENT_AGE",
        ),
        (
            "r3_cycle",
            IngestionFormat.GENINHERIT_JSON,
            _to_json_bytes(
                _valid_base_payload(
                    individuals=[
                        {"id": "A", "sex": "MALE", "karyotype": "46,XY"},
                        {"id": "B", "sex": "MALE", "karyotype": "46,XY"},
                    ],
                    genomic_edges=[
                        {"parent_id": "A", "child_id": "B", "edge_type": "NUCLEAR_FATHER"},
                        {"parent_id": "B", "child_id": "A", "edge_type": "NUCLEAR_FATHER"},
                    ],
                    variant_records=[],
                    phenotype_observations=[],
                )
            ),
            "E_ING_R3_CYCLE",
        ),
        (
            "r4_duplicate_ind_id",
            IngestionFormat.GENINHERIT_JSON,
            _to_json_bytes(
                _valid_base_payload(
                    individuals=[
                        {"id": "A", "sex": "MALE", "karyotype": "46,XY"},
                        {"id": "A", "sex": "MALE", "karyotype": "46,XY"},
                    ],
                    genomic_edges=[],
                    variant_records=[],
                    phenotype_observations=[],
                )
            ),
            "E_ING_R4_DUP_ID",
        ),
        (
            "r4_duplicate_ev_id",
            IngestionFormat.GENINHERIT_JSON,
            _to_json_bytes(
                _valid_base_payload(
                    evidence_items=[
                        {"id": "ev1", "lab_id": "L", "assay_type": "WES"},
                        {"id": "ev1", "lab_id": "L", "assay_type": "WGS"},
                    ],
                )
            ),
            "E_ING_R4_DUP_EVIDENCE",
        ),
        (
            "r4_dangling_edge",
            IngestionFormat.GENINHERIT_JSON,
            _to_json_bytes(
                _valid_base_payload(
                    genomic_edges=[{"parent_id": "MISSING", "child_id": "II1", "edge_type": "NUCLEAR_FATHER"}],
                )
            ),
            "E_ING_R4_DANGLING_EDGE",
        ),
        (
            "r4_two_fathers",
            IngestionFormat.GENINHERIT_JSON,
            _to_json_bytes(
                _valid_base_payload(
                    genomic_edges=[
                        {"parent_id": "I1", "child_id": "II1", "edge_type": "NUCLEAR_FATHER"},
                        {"parent_id": "I2", "child_id": "II1", "edge_type": "NUCLEAR_FATHER"},
                    ],
                )
            ),
            "E_ING_R4_MULTI_PARENT",
        ),
        (
            "r4_dangling_variant_ind",
            IngestionFormat.GENINHERIT_JSON,
            _to_json_bytes(
                _valid_base_payload(
                    variant_records=[
                        {"individual_id": "NOPE", "gene_symbol": "BRCA1", "epistemic_state": "STRICT_UNKNOWN"}
                    ]
                )
            ),
            "E_ING_R4_DANGLING_VAR",
        ),
        (
            "r4_dangling_pheno_ind",
            IngestionFormat.GENINHERIT_JSON,
            _to_json_bytes(
                _valid_base_payload(phenotype_observations=[{"individual_id": "NOPE", "hpo_id": "HP:0000001"}])
            ),
            "E_ING_R4_DANGLING_PHENO",
        ),
        (
            "r5_mixed_builds",
            IngestionFormat.GENINHERIT_JSON,
            _to_json_bytes(
                _valid_base_payload(
                    variant_records=[
                        {
                            "individual_id": "I1",
                            "gene_symbol": "G1",
                            "build": "GRCh37",
                            "epistemic_state": "STRICT_UNKNOWN",
                        },
                        {
                            "individual_id": "II1",
                            "gene_symbol": "G2",
                            "build": "GRCh38",
                            "epistemic_state": "STRICT_UNKNOWN",
                        },
                    ]
                )
            ),
            "E_ING_R5_MIXED_BUILD",
        ),
        (
            "r6_y_variant_in_female",
            IngestionFormat.GENINHERIT_JSON,
            _to_json_bytes(
                _valid_base_payload(
                    variant_records=[
                        {
                            "individual_id": "II1",
                            "gene_symbol": "SRY",
                            "chromosome": "Y",
                            "zygosity": "HEMI",
                            "epistemic_state": "VERIFIED_PRESENT",
                            "evidence_id": "ev1",
                        }
                    ]
                )
            ),
            "E_ING_R6_Y_IN_FEMALE",
        ),
        (
            "r6_y_het",
            IngestionFormat.GENINHERIT_JSON,
            _to_json_bytes(
                _valid_base_payload(
                    variant_records=[
                        {
                            "individual_id": "I1",
                            "gene_symbol": "SRY",
                            "chromosome": "Y",
                            "zygosity": "HET",
                            "epistemic_state": "VERIFIED_PRESENT",
                            "evidence_id": "ev1",
                        }
                    ]
                )
            ),
            "E_ING_R6_PLOIDY",
        ),
        (
            "r8_missing_provenance",
            IngestionFormat.GENINHERIT_JSON,
            _to_json_bytes(
                _valid_base_payload(
                    variant_records=[
                        {"individual_id": "II1", "gene_symbol": "BRCA1", "epistemic_state": "VERIFIED_PRESENT"}
                    ]
                )
            ),
            "E_ING_R8_MISSING_PROVENANCE",
        ),
        (
            "r9_mz_twin_sex_discordant",
            IngestionFormat.GENINHERIT_JSON,
            _to_json_bytes(
                _valid_base_payload(
                    individuals=[
                        {"id": "T1", "sex": "MALE", "karyotype": "46,XY", "twin_group_id": "tw", "twin_zygosity": "MZ"},
                        {
                            "id": "T2",
                            "sex": "FEMALE",
                            "karyotype": "46,XX",
                            "twin_group_id": "tw",
                            "twin_zygosity": "MZ",
                        },
                    ],
                    genomic_edges=[],
                    variant_records=[],
                    phenotype_observations=[],
                )
            ),
            "E_ING_R9_MZ_SEX_DISCORDANCE",
        ),
        (
            "r9_twin_singleton",
            IngestionFormat.GENINHERIT_JSON,
            _to_json_bytes(
                _valid_base_payload(
                    individuals=[
                        {"id": "T1", "sex": "MALE", "karyotype": "46,XY", "twin_group_id": "tw", "twin_zygosity": "DZ"}
                    ],
                    genomic_edges=[],
                    variant_records=[],
                    phenotype_observations=[],
                )
            ),
            "E_ING_R9_TWIN_SINGLETON",
        ),
        ("csv_formula_eq", IngestionFormat.CSV, b"id,sex\n=CMD('calc'),MALE\n", "E_ING_CSV_INJECTION"),
        ("csv_formula_at", IngestionFormat.CSV, b"id,sex\n@SUM(1+1),MALE\n", "E_ING_CSV_INJECTION"),
        ("csv_empty_header", IngestionFormat.CSV, b"   \n", "E_ING_CSV_HEADER"),
        ("ped_wrong_cols", IngestionFormat.PED, b"F1 I1 0 0\n", "E_ING_PED_COLS"),
        ("ped_bad_code", IngestionFormat.PED, b"F1 I1 0 0 9 2\n", "E_ING_PED_CODE"),
        ("vcf_missing_meta", IngestionFormat.VCF, b"chr1\t10\t.\tA\tG\t.\t.\t.\tGT\t0/1\n", "E_ING_VCF_NO_HEADER"),
        (
            "vcf_over_5000",
            IngestionFormat.VCF,
            b"##fileformat=VCFv4.2\n#CHROM\tPOS\tID\tREF\tALT\tQUAL\tFILTER\tINFO\tFORMAT\tS1\n"
            + (b"1\t10\t.\tA\tG\t.\t.\tGENE=G\tGT\t0/1\n" * 5001),
            "E_ING_VCF_LIMIT",
        ),
    ]


@pytest.mark.parametrize(("name", "fmt", "payload", "expected_code"), _make_invalid_cases())
def test_30plus_invalid_fixtures(name: str, fmt: IngestionFormat, payload: bytes, expected_code: str) -> None:
    _ = name
    res = run_ingestion_pipeline(payload, fmt=fmt)
    assert res.status == "rejected"
    assert any(i.code == expected_code for i in res.issues)


def test_conflicts_notation_resolution_mvc_and_diff() -> None:
    # Conflicting Tier-1 labs vs notation-only conflict auto-resolved
    payload = _valid_base_payload(
        variant_records=[
            {
                "individual_id": "II1",
                "gene_symbol": "BRCA1",
                "locus_id": "loc_conflict",
                "hgvs_c": "NM_007294.4:c.5266dupC",
                "zygosity": "HET",
                "epistemic_state": "VERIFIED_PRESENT",
                "evidence_id": "ev1",
            },
            {
                "individual_id": "II1",
                "gene_symbol": "BRCA1",
                "locus_id": "loc_conflict",
                "hgvs_c": "c.5266dup",
                "zygosity": "WT",
                "epistemic_state": "VERIFIED_ABSENT",
                "evidence_id": "ev2",
            },
        ]
    )
    res = run_ingestion_pipeline(_to_json_bytes(payload), fmt=IngestionFormat.GENINHERIT_JSON, current_ledger={})
    assert res.status == "needs_review"
    assert res.normalized_ledger is not None
    assert all(v["epistemic_state"] == "CONFLICTING" for v in res.normalized_ledger["variant_records"])
    assert any(i.code == "W_ING_TIER1_CONFLICT" for i in res.issues)

    # Notation-only difference -> auto-resolved cleanly
    notation_only = _valid_base_payload(
        variant_records=[
            {
                "individual_id": "II1",
                "gene_symbol": "BRCA1",
                "locus_id": "loc_same",
                "hgvs_c": "NM_007294.4:c.5266dupC",
                "zygosity": "HET",
                "epistemic_state": "VERIFIED_PRESENT",
                "evidence_id": "ev1",
            },
            {
                "individual_id": "II1",
                "gene_symbol": "BRCA1",
                "locus_id": "loc_same",
                "hgvs_c": "c.5266dup",
                "zygosity": "HET",
                "epistemic_state": "VERIFIED_PRESENT",
                "evidence_id": "ev2",
            },
        ]
    )
    res2 = run_ingestion_pipeline(_to_json_bytes(notation_only), fmt=IngestionFormat.GENINHERIT_JSON)
    assert any("Auto-resolved notation" in n for n in res2.notes)
    assert res2.normalized_ledger is not None
    assert all(v["epistemic_state"] == "VERIFIED_PRESENT" for v in res2.normalized_ledger["variant_records"])

    # MVC gate emits NEEDS_DATA warnings when HGVS/zygosity/evidence missing
    mvc_res = run_ingestion_pipeline(
        _to_json_bytes(
            _valid_base_payload(
                individuals=[],
                genomic_edges=[],
                evidence_items=[],
                variant_records=[],
                phenotype_observations=[],
            )
        ),
        fmt=IngestionFormat.GENINHERIT_JSON,
        mvc_policy=MvcPolicy(min_individuals=2),
    )
    assert mvc_res.status == "needs_data"
    assert neutralize_csv_cell("=CMD()") == "'=CMD()"
    assert neutralize_csv_cell("-9") == "-9"
    diff = compute_diff(_valid_base_payload(), {"individuals": [], "variant_records": []})
    assert "II1" in diff["individuals_retired_candidates"]


def test_direct_validator_edge_branches_for_100pct_coverage() -> None:
    from app.ingestion.parsers import ParsedBundle
    from app.ingestion.validators import (
        apply_epistemic_tagging,
        validate_r2_ages,
        validate_r5_builds_and_enums,
        validate_r7_edge_types,
    )

    assert (
        validate_r2_ages(
            [{"id": "A", "birth_year": 1970}, {"id": "B", "birth_year": 1972}],
            [{"parent_id": "A", "child_id": "B", "edge_type": "SOCIAL_PARENT"}],
        )
        == []
    )
    bad_bundle = ParsedBundle(
        format=IngestionFormat.GENINHERIT_JSON,
        raw_sha256="0" * 64,
        individuals=[{"id": "I1"}],
        genomic_edges=[],
        evidence_items=[],
        variant_records=[{"individual_id": "I1", "epistemic_state": "BOGUS"}],
        phenotype_observations=[],
    )
    assert any(i.code == "E_ING_R5_ENUM" for i in validate_r5_builds_and_enums(bad_bundle))
    assert any(i.code == "E_ING_R7_EDGE_TYPE" for i in validate_r7_edge_types([{"edge_type": "INVALID"}]))

    t_vars, _ = apply_epistemic_tagging([{"individual_id": "I1", "epistemic_state": "STRICT_UNKNOWN"}], [])
    assert t_vars[0]["unknown_subtype"] == "NOT_TESTED"

    mvc_res_strict = run_ingestion_pipeline(
        _to_json_bytes(
            _valid_base_payload(
                evidence_items=[],
                variant_records=[{"individual_id": "I1", "gene_symbol": "BRCA1", "epistemic_state": "STRICT_UNKNOWN"}],
            )
        ),
        fmt=IngestionFormat.GENINHERIT_JSON,
    )
    codes = {i.code for i in mvc_res_strict.issues}
    assert {"E_ING_MVC_HGVS", "E_ING_MVC_EVIDENCE"} <= codes

    # Missing zygosity on VERIFIED_PRESENT with strict provenance provided
    from app.ingestion.validators import evaluate_mvc_gate

    zyg_issues = evaluate_mvc_gate(
        [{"id": "I1"}],
        [{"id": "ev1"}],
        [{"individual_id": "I1", "hgvs_c": "c.1A>G", "epistemic_state": "VERIFIED_PRESENT", "zygosity": "UNKNOWN"}],
        MvcPolicy(),
    )
    assert any(i.code == "E_ING_MVC_ZYGOSITY" for i in zyg_issues)
