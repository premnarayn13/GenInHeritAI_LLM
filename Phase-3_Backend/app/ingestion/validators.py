"""Integrity rules R1-R9, epistemic tagging, MVC gate, conflict detection, and ledger diff.

Target: 100% line coverage (Part 1.3). Error messages never echo raw patient/variant values.
"""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict

from app.ingestion.parsers import IngestionIssue, ParsedBundle

VALID_STATES = frozenset({"VERIFIED_PRESENT", "VERIFIED_ABSENT", "STRICT_UNKNOWN", "CONFLICTING"})
VALID_BIOLOGICAL_EDGES = frozenset({"NUCLEAR_MOTHER", "NUCLEAR_FATHER"})
NON_GENOMIC_EDGES = frozenset({"GESTATIONAL_CARRIER", "SOCIAL_PARENT"})


class MvcPolicy(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    min_individuals: int = 1
    min_generations: int = 1
    require_hgvs: bool = True
    require_zygosity: bool = True
    require_provenance: bool = True


def validate_r1_sex_karyotype(individuals: list[dict[str, Any]]) -> list[IngestionIssue]:
    issues: list[IngestionIssue] = []
    for idx, ind in enumerate(individuals):
        sex = str(ind.get("sex", "UNKNOWN"))
        kary = str(ind.get("karyotype", "")).upper()
        sry = bool(ind.get("sry_positive", False))
        if sex == "MALE" and "46,XX" in kary and not sry:
            issues.append(
                IngestionIssue(
                    code="E_ING_R1_SEX_KARYOTYPE",
                    path=f"individuals[{idx}]",
                    message="Sex/karyotype discrepancy: MALE with 46,XX without SRY annotation",
                )
            )
        elif sex == "FEMALE" and "46,XY" in kary:
            issues.append(
                IngestionIssue(
                    code="E_ING_R1_SEX_KARYOTYPE",
                    path=f"individuals[{idx}]",
                    message="Sex/karyotype discrepancy: FEMALE with 46,XY",
                )
            )
    return issues


def validate_r2_ages(
    individuals: list[dict[str, Any]],
    genomic_edges: list[dict[str, Any]],
) -> list[IngestionIssue]:
    issues: list[IngestionIssue] = []
    by_id: dict[str, int] = {}
    for idx, ind in enumerate(individuals):
        by = ind.get("birth_year")
        dy = ind.get("death_year")
        if isinstance(by, int):
            by_id[str(ind["id"])] = by
            if isinstance(dy, int) and dy < by:
                issues.append(
                    IngestionIssue(
                        code="E_ING_R2_LIFESPAN",
                        path=f"individuals[{idx}]",
                        message="Death year cannot precede birth year",
                    )
                )
    for idx, edge in enumerate(genomic_edges):
        if str(edge.get("edge_type")) not in VALID_BIOLOGICAL_EDGES:
            continue
        p_id = str(edge.get("parent_id"))
        c_id = str(edge.get("child_id"))
        if p_id in by_id and c_id in by_id:
            gap = by_id[c_id] - by_id[p_id]
            if gap < 12 or gap > 90:
                issues.append(
                    IngestionIssue(
                        code="E_ING_R2_PARENT_AGE",
                        path=f"genomic_edges[{idx}]",
                        message="Biological parent-child age difference outside [12, 90] years",
                    )
                )
    return issues


def validate_r3_acyclic(
    individuals: list[dict[str, Any]],
    genomic_edges: list[dict[str, Any]],
) -> list[IngestionIssue]:
    children: dict[str, list[str]] = {str(i["id"]): [] for i in individuals if "id" in i}
    for edge in genomic_edges:
        if str(edge.get("edge_type")) in VALID_BIOLOGICAL_EDGES:
            children.setdefault(str(edge["parent_id"]), []).append(str(edge["child_id"]))

    state: dict[str, int] = {}  # 0=unvisited, 1=visiting, 2=done

    def _has_cycle(node: str) -> bool:
        state[node] = 1
        for nxt in children.get(node, []):
            st = state.get(nxt, 0)
            if st == 1 or (st == 0 and _has_cycle(nxt)):
                return True
        state[node] = 2
        return False

    for nid in list(children):
        if state.get(nid, 0) == 0 and _has_cycle(nid):
            return [
                IngestionIssue(
                    code="E_ING_R3_CYCLE",
                    path="genomic_edges",
                    message="Pedigree biological graph contains a cycle",
                )
            ]
    return []


def validate_r4_ids_and_refs(
    individuals: list[dict[str, Any]],
    genomic_edges: list[dict[str, Any]],
    evidence_items: list[dict[str, Any]],
    variant_records: list[dict[str, Any]],
    phenotype_observations: list[dict[str, Any]],
    *,
    existing_individual_ids: set[str] | None = None,
) -> list[IngestionIssue]:
    issues: list[IngestionIssue] = []
    seen_inds: set[str] = set()
    for idx, ind in enumerate(individuals):
        iid = str(ind.get("id", ""))
        if not iid or iid in seen_inds:
            issues.append(
                IngestionIssue(
                    code="E_ING_R4_DUP_ID", path=f"individuals[{idx}]", message="Empty or duplicate individual id"
                )
            )
        seen_inds.add(iid)
    known_inds = seen_inds | (existing_individual_ids or set())

    seen_ev: set[str] = set()
    for idx, ev in enumerate(evidence_items):
        eid = str(ev.get("id", ""))
        if not eid or eid in seen_ev:
            issues.append(
                IngestionIssue(
                    code="E_ING_R4_DUP_EVIDENCE",
                    path=f"evidence_items[{idx}]",
                    message="Empty or duplicate evidence id",
                )
            )
        seen_ev.add(eid)

    parents_by_child_type: dict[tuple[str, str], int] = {}
    for idx, edge in enumerate(genomic_edges):
        p_id = str(edge.get("parent_id", ""))
        c_id = str(edge.get("child_id", ""))
        et = str(edge.get("edge_type", ""))
        if p_id == c_id or p_id not in known_inds or c_id not in known_inds:
            issues.append(
                IngestionIssue(
                    code="E_ING_R4_DANGLING_EDGE",
                    path=f"genomic_edges[{idx}]",
                    message="Dangling or self-referencing edge",
                )
            )
        if et in VALID_BIOLOGICAL_EDGES:
            key = (c_id, et)
            parents_by_child_type[key] = parents_by_child_type.get(key, 0) + 1
            if parents_by_child_type[key] > 1:
                issues.append(
                    IngestionIssue(
                        code="E_ING_R4_MULTI_PARENT",
                        path=f"genomic_edges[{idx}]",
                        message="More than one biological parent of the same role",
                    )
                )

    for idx, vr in enumerate(variant_records):
        if str(vr.get("individual_id", "")) not in known_inds:
            issues.append(
                IngestionIssue(
                    code="E_ING_R4_DANGLING_VAR",
                    path=f"variant_records[{idx}]",
                    message="Variant references unknown individual",
                )
            )

    for idx, ph in enumerate(phenotype_observations):
        if str(ph.get("individual_id", "")) not in known_inds:
            issues.append(
                IngestionIssue(
                    code="E_ING_R4_DANGLING_PHENO",
                    path=f"phenotype_observations[{idx}]",
                    message="Phenotype references unknown individual",
                )
            )
    return issues


def validate_r5_builds_and_enums(bundle: ParsedBundle) -> list[IngestionIssue]:
    issues: list[IngestionIssue] = []
    builds = {str(v.get("build", bundle.source_build)) for v in bundle.variant_records}
    if len(builds) > 1:
        issues.append(
            IngestionIssue(
                code="E_ING_R5_MIXED_BUILD",
                path="variant_records",
                message="Mixed genome reference builds in a single ingestion",
            )
        )
    for idx, vr in enumerate(bundle.variant_records):
        state = str(vr.get("epistemic_state", "STRICT_UNKNOWN"))
        if state not in VALID_STATES:
            issues.append(
                IngestionIssue(
                    code="E_ING_R5_ENUM",
                    path=f"variant_records[{idx}].epistemic_state",
                    message="Unsupported epistemic state",
                )
            )
    return issues


def validate_r6_ploidy_zygosity(
    individuals: list[dict[str, Any]],
    variant_records: list[dict[str, Any]],
) -> list[IngestionIssue]:
    issues: list[IngestionIssue] = []
    sex_by_id = {str(i["id"]): str(i.get("sex", "UNKNOWN")) for i in individuals if "id" in i}
    for idx, vr in enumerate(variant_records):
        chrom = str(vr.get("chromosome", "")).upper().removeprefix("CHR")
        zyg = str(vr.get("zygosity", "UNKNOWN")).upper()
        sex = sex_by_id.get(str(vr.get("individual_id", "")), "UNKNOWN")
        if chrom == "Y" and sex == "FEMALE" and vr.get("epistemic_state") == "VERIFIED_PRESENT":
            issues.append(
                IngestionIssue(
                    code="E_ING_R6_Y_IN_FEMALE",
                    path=f"variant_records[{idx}]",
                    message="Y-chromosome variant cannot be verified present in 46,XX female",
                )
            )
        if chrom == "Y" and zyg == "HET":
            issues.append(
                IngestionIssue(
                    code="E_ING_R6_PLOIDY",
                    path=f"variant_records[{idx}]",
                    message="Haploid Y locus cannot carry HET zygosity",
                )
            )
    return issues


