"""M7 tests: Property graph builder, bounded subgraph query, shortest evidence path,
all 16 relationship pattern detectors (P01-P16), and planner flag extraction.
"""

from __future__ import annotations

from typing import Any

from app.clients.file_knowledge import FileKnowledgeClient
from app.intelligence.detectors import (
    ALL_DETECTORS,
    DetectedInsight,
    extract_planner_flags,
    run_all_detectors,
)
from app.intelligence.graph import (
    MAX_SUBGRAPH_EDGES,
    MAX_SUBGRAPH_NODES,
    build_property_graph,
    query_subgraph,
    shortest_evidence_path,
)


def _rich_ledger() -> dict[str, Any]:
    """Construct a rich 3-generation family covering P01-P16 triggers."""
    return {
        "family_id": "fam-intel-1",
        "version": 4,
        "individuals": [
            {"id": "GF1", "sex": "MALE", "affected_status": "AFFECTED", "pedigree_id": "I-1"},
            {"id": "GM1", "sex": "FEMALE", "affected_status": "UNAFFECTED", "pedigree_id": "I-2"},
            {"id": "F1", "sex": "MALE", "affected_status": "AFFECTED", "pedigree_id": "II-1"},
            {"id": "M1", "sex": "FEMALE", "affected_status": "UNAFFECTED", "pedigree_id": "II-2"},
            {"id": "AUNT1", "sex": "FEMALE", "affected_status": "UNAFFECTED", "pedigree_id": "II-3"},
            {"id": "UNC1", "sex": "MALE", "affected_status": "UNAFFECTED", "pedigree_id": "II-4"},
            {
                "id": "P1",
                "sex": "MALE",
                "affected_status": "AFFECTED",
                "is_proband": True,
                "pedigree_id": "III-1",
                "twin_group_id": "tw1",
                "twin_zygosity": "MZ",
            },
            {
                "id": "T2",
                "sex": "MALE",
                "affected_status": "AFFECTED",
                "pedigree_id": "III-2",
                "twin_group_id": "tw1",
                "twin_zygosity": "MZ",
            },
            {"id": "HS1", "sex": "FEMALE", "affected_status": "UNAFFECTED", "pedigree_id": "III-3"},
            {"id": "COUS1", "sex": "MALE", "affected_status": "AFFECTED", "pedigree_id": "III-4"},
            {"id": "CONS_CHILD", "sex": "MALE", "affected_status": "AFFECTED", "pedigree_id": "IV-1"},
            {"id": "GH1", "sex": "UNKNOWN", "affected_status": "UNKNOWN", "is_ghost": True},
        ],
        "genomic_edges": [
            {"parent_id": "GF1", "child_id": "F1", "edge_type": "NUCLEAR_FATHER"},
            {"parent_id": "GM1", "child_id": "F1", "edge_type": "NUCLEAR_MOTHER"},
            {"parent_id": "GF1", "child_id": "AUNT1", "edge_type": "NUCLEAR_FATHER"},
            {"parent_id": "GM1", "child_id": "AUNT1", "edge_type": "NUCLEAR_MOTHER"},
            {"parent_id": "F1", "child_id": "P1", "edge_type": "NUCLEAR_FATHER"},
            {"parent_id": "M1", "child_id": "P1", "edge_type": "NUCLEAR_MOTHER"},
            {"parent_id": "F1", "child_id": "T2", "edge_type": "NUCLEAR_FATHER"},
            {"parent_id": "M1", "child_id": "T2", "edge_type": "NUCLEAR_MOTHER"},
            # Half-sib sharing F1 only
            {"parent_id": "F1", "child_id": "HS1", "edge_type": "NUCLEAR_FATHER"},
            # Skipped generation bridge AUNT1 -> COUS1
            {"parent_id": "AUNT1", "child_id": "COUS1", "edge_type": "NUCLEAR_MOTHER"},
            {"parent_id": "UNC1", "child_id": "COUS1", "edge_type": "NUCLEAR_FATHER"},
            # Consanguinity loop: P1 (father) & AUNT1's child HS1 share GF1/GM1
            {"parent_id": "P1", "child_id": "CONS_CHILD", "edge_type": "NUCLEAR_FATHER"},
            {"parent_id": "HS1", "child_id": "CONS_CHILD", "edge_type": "NUCLEAR_MOTHER"},
            # Non-genomic social edge (must be ignored by biological detectors)
            {"parent_id": "UNC1", "child_id": "P1", "edge_type": "SOCIAL_PARENT"},
        ],
        "evidence_items": [
            {"id": "ev1", "tier": "T1", "lab_id": "LAB_A", "assay_type": "WES", "report_date": "2024-01-01"},
            {"id": "ev2", "tier": "T1", "lab_id": "LAB_B", "assay_type": "WGS", "report_date": "2024-06-01"},
        ],
        "variant_records": [
            {
                "individual_id": "GF1",
                "gene_symbol": "HTT",
                "locus_id": "loc1",
                "hgvs_c": "c.52CAG",
                "chromosome": "4",
                "epistemic_state": "VERIFIED_PRESENT",
                "zygosity": "HET",
                "evidence_id": "ev1",
                "assay_type": "WES",
            },
            {
                "individual_id": "F1",
                "gene_symbol": "HTT",
                "locus_id": "loc1",
                "hgvs_c": "c.52CAG",
                "chromosome": "4",
                "epistemic_state": "VERIFIED_PRESENT",
                "zygosity": "HET",
                "evidence_id": "ev1",
                "assay_type": "WES",
            },
            {
                "individual_id": "P1",
                "gene_symbol": "HTT",
                "locus_id": "loc1",
                "hgvs_c": "c.52CAG",
                "chromosome": "4",
                "epistemic_state": "VERIFIED_PRESENT",
                "zygosity": "HET",
                "evidence_id": "ev1",
                "assay_type": "WES",
            },
            {
                "individual_id": "P1",
                "gene_symbol": "HTT",
                "locus_id": "loc1",
                "hgvs_c": "c.52CAG",
                "chromosome": "4",
                "epistemic_state": "VERIFIED_ABSENT",
                "zygosity": "WT",
                "evidence_id": "ev2",
                "assay_type": "WGS",
            },
            {
                "individual_id": "GM1",
                "gene_symbol": "HTT",
                "locus_id": "loc1",
                "hgvs_c": "c.52CAG",
                "chromosome": "4",
                "epistemic_state": "VERIFIED_ABSENT",
                "zygosity": "WT",
                "evidence_id": "ev1",
                "assay_type": "WES",
            },
            {
                "individual_id": "M1",
                "gene_symbol": "HTT",
                "locus_id": "loc1",
                "hgvs_c": "c.52CAG",
                "chromosome": "4",
                "epistemic_state": "VERIFIED_ABSENT",
                "zygosity": "WT",
                "evidence_id": "ev1",
                "assay_type": "WES",
            },
            {
                "individual_id": "UNC1",
                "gene_symbol": "HTT",
                "locus_id": "loc1",
                "hgvs_c": "c.52CAG",
                "chromosome": "4",
                "epistemic_state": "VERIFIED_ABSENT",
                "zygosity": "WT",
                "evidence_id": "ev1",
                "assay_type": "WES",
            },
            {
                "individual_id": "AUNT1",
                "gene_symbol": "HTT",
                "locus_id": "loc1",
                "hgvs_c": "c.52CAG",
                "chromosome": "X",
                "epistemic_state": "VERIFIED_PRESENT",
                "zygosity": "HET",
                "evidence_id": "ev1",
                "assay_type": "WES",
            },
            {
                "individual_id": "T2",
                "gene_symbol": "HTT",
                "locus_id": "loc1",
                "hgvs_c": "c.52CAG",
                "chromosome": "MT",
                "epistemic_state": "STRICT_UNKNOWN",
                "unknown_subtype": "NOT_TESTED",
            },
        ],
        "phenotype_observations": [
            {"individual_id": "GF1", "hpo_id": "HP:0001250", "hpo_label": "Chorea", "onset_age": 55},
            {"individual_id": "GM1", "hpo_id": "HP:0001250", "hpo_label": "Chorea", "onset_age": 58},
            {"individual_id": "M1", "hpo_id": "HP:0001250", "hpo_label": "Chorea", "onset_age": 52},
            {
                "individual_id": "F1",
                "hpo_id": "HP:0001250",
                "hpo_label": "Chorea",
                "onset_age": 40,
                "evidence_id": "ev1",
            },
            {"individual_id": "AUNT1", "hpo_id": "HP:0001250", "hpo_label": "Chorea", "onset_age": 48},
            {"individual_id": "P1", "hpo_id": "HP:0001250", "hpo_label": "Chorea", "onset_age": 22},
            {"individual_id": "T2", "hpo_id": "HP:0001250", "hpo_label": "Chorea", "onset_age": 24},
            {"individual_id": "COUS1", "hpo_id": "HP:0001250", "hpo_label": "Chorea", "onset_age": 30},
            {"individual_id": "CONS_CHILD", "hpo_id": "HP:0001250", "hpo_label": "Chorea", "onset_age": 12},
        ],
    }


def test_build_property_graph_and_nx() -> None:
    kb = FileKnowledgeClient()
    hyps = [{"id": "AD", "status": "POSSIBLE"}, {"id": "XLR", "status": "IMPOSSIBLE"}]
    pg = build_property_graph(_rich_ledger(), knowledge=kb, hypotheses=hyps)
    assert pg.family_id == "fam-intel-1"
    assert pg.ledger_version == 4
    edge_types = {e.edge_type for e in pg.edges}
    expected_edges = {
        "PARENT_OF",
        "PARTNER_OF",
        "TWIN_OF",
        "HALF_SIB_OF",
        "CARRIES",
        "CONTRADICTS",
        "EXPLAINS",
        "EXCLUDES",
    }
    assert expected_edges <= edge_types
    nx_g = pg.to_nx()
    assert nx_g.number_of_nodes() == len(pg.nodes)


