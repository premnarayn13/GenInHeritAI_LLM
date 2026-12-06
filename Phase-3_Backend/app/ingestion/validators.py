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


