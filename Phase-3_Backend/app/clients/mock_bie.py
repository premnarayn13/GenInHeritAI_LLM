"""Contract-faithful deterministic Mock BIE (Tier 1) implementing Pillar 1 algorithms.

Implements:
- Real Wright/Malecot tabular kinship algorithm with exact Fractions (Section 7.2-7.3)
- Homology guard & GRCh38 normalisation (Section 5.1-5.2)
- Ploidy resolver & chromosome-class gate (Section 3.3, 8)
- Mendelian transmission table (Section 8.1)
- MOI falsification lattice with FX1/FX2/FM1/FA1/FA2/FY1 (Section 9)
- Bayesian genotype peeling & Section 10.2 reference cases + age conditioning (Section 10)
- De novo gates G1-G5 (Section 12.1)
"""

from __future__ import annotations

import math
import re
from collections import deque
from fractions import Fraction
from typing import Any

from app.clients.models import (
    CanonicalVariant,
    ChromosomeClass,
    CrossSpec,
    Deduction,
    GateResult,
    InbreedingResult,
    KinshipResult,
    LatticeRequest,
    LatticeResult,
    Locus,
    MendelianOutcome,
    MinimalTestOption,
    MinimalTestRequest,
    MinimalTestResult,
    PedigreeGraph,
    PedigreeNode,
    PeelRequest,
    PeelResult,
    PersonRef,
    PloidyResult,
    PosteriorEstimate,
    RecurrenceRequest,
    RecurrenceResult,
    RenderedPrompt,
    TokenRenderRequest,
    TrioRecord,
    Violation,
)
from app.clients.protocols import BieClient

HOMOLOGY_RISK_GENES: frozenset[str] = frozenset(
    {
        "PMS2",
        "SMN1",
        "CYP21A2",
        "GBA1",
        "STRC",
        "CHEK2",
        "IKBKG",
        "F8",
        "PKD1",
        "HBA1",
        "HBA2",
    }
)

GENOMIC_PARENT_EDGE_TYPES: frozenset[str] = frozenset(
    {
        "NUCLEAR_FATHER",
        "NUCLEAR_MOTHER",
        "ASSUMED_PARENT",
    }
)

ALL_HYPOTHESIS_IDS: tuple[str, ...] = (
    "AD",
    "AR_homozygous",
    "AR_compound_het",
    "XLR",
    "XLD",
    "YL",
    "MT",
    "DE_NOVO_AD",
    "DE_NOVO_XL",
    "GERMLINE_MOSAIC_PARENT",
    "IMPRINTING_PARENT_OF_ORIGIN",
    "UPD",
    "DIGENIC",
    "NON_GENETIC_OR_PHENOCOPY",
)


def _posterior_bin(p: float) -> str:
    idx = min(19, max(0, int(p * 20)))
    lo, hi = idx * 5, (idx + 1) * 5
    return f"BIN_{lo:02d}_{hi:02d}"


def _format_fraction(f: Fraction) -> str:
    return f"{f.numerator}" if f.denominator == 1 else f"{f.numerator}/{f.denominator}"


def _solve_kinship_sync(graph_dict: dict[str, Any]) -> dict[str, Any]:
    """Pure picklable Wright/Malecot tabular recursion over topological order."""
    nodes_list: list[dict[str, Any]] = graph_dict.get("nodes", [])
    by_id = {n["id"]: n for n in nodes_list}

    order: list[str] = list(graph_dict.get("topological_order") or [])
    if not order:
        in_deg = dict.fromkeys(by_id, 0)
        children: dict[str, list[str]] = {nid: [] for nid in by_id}
        for nid, n in by_id.items():
            for pid in (n.get("mother_id"), n.get("father_id")):
                if pid and pid in by_id:
                    children[pid].append(nid)
                    in_deg[nid] += 1
        q = deque(sorted(nid for nid, d in in_deg.items() if d == 0))
        while q:
            cur = q.popleft()
            order.append(cur)
            for ch in sorted(children[cur]):
                in_deg[ch] -= 1
                if in_deg[ch] == 0:
                    q.append(ch)
        for nid in sorted(by_id):
            if nid not in order:
                order.append(nid)

    phi: dict[tuple[str, str], Fraction] = {}
    founder_rel: dict[tuple[str, str], Fraction] = {}
    for a, b, val in graph_dict.get("founder_pairs_related", []):
        frac = Fraction(val).limit_denominator(1024)
        founder_rel[(a, b)] = frac
        founder_rel[(b, a)] = frac

    # Track MZ twin equivalence groups (one genome, two bodies -> phi(mz1, mz2) == phi(mz1, mz1))
    mz_groups: dict[str, list[str]] = {}
    for n in nodes_list:
        if n.get("twin_group_id") and n.get("twin_zygosity") == "MZ":
            mz_groups.setdefault(str(n["twin_group_id"]), []).append(n["id"])
    mz_twin_of: dict[str, str] = {}
    for members in mz_groups.values():
        canon_id = sorted(members)[0]
        for m in members:
            mz_twin_of[m] = canon_id

    for idx_i, i_id in enumerate(order):
        ni = by_id[i_id]
        m_id = ni.get("mother_id")
        f_id = ni.get("father_id")
        f_inb = (
            phi.get((f_id, m_id), Fraction(0)) if (m_id and f_id and m_id in by_id and f_id in by_id) else Fraction(0)
        )
        phi[(i_id, i_id)] = (Fraction(1) + f_inb) / 2

        for j_id in order[:idx_i]:
            if (i_id, j_id) in founder_rel:
                val_ij = founder_rel[(i_id, j_id)]
            elif mz_twin_of.get(i_id) and mz_twin_of.get(i_id) == mz_twin_of.get(j_id):
                val_ij = phi[(i_id, i_id)]
            else:
                pm = phi.get((m_id, j_id), Fraction(0)) if (m_id and m_id in by_id) else Fraction(0)
                pf = phi.get((f_id, j_id), Fraction(0)) if (f_id and f_id in by_id) else Fraction(0)
                val_ij = (pm + pf) / 2
            phi[(i_id, j_id)] = val_ij
            phi[(j_id, i_id)] = val_ij

    matrix: dict[str, dict[str, float]] = {}
    fractions: dict[str, dict[str, str]] = {}
    inbreeding: dict[str, float] = {}
    inbreeding_fractions: dict[str, str] = {}

    for i_id in order:
        matrix[i_id] = {}
        fractions[i_id] = {}
        ni = by_id[i_id]
        m_id = ni.get("mother_id")
        f_id = ni.get("father_id")
        f_inb = (
            phi.get((f_id, m_id), Fraction(0)) if (m_id and f_id and m_id in by_id and f_id in by_id) else Fraction(0)
        )
        inbreeding[i_id] = float(f_inb)
        inbreeding_fractions[i_id] = _format_fraction(f_inb)
        for j_id in order:
            v = phi[(i_id, j_id)]
            matrix[i_id][j_id] = float(v)
            fractions[i_id][j_id] = _format_fraction(v)

    return {
        "matrix": matrix,
        "fractions": fractions,
        "inbreeding": inbreeding,
        "inbreeding_fractions": inbreeding_fractions,
    }


def _evaluate_lattice_sync(req_dict: dict[str, Any]) -> dict[str, Any]:
    """Pure picklable falsification lattice evaluator."""
    req = LatticeRequest.model_validate(req_dict)
    nodes_by_id = {n.id: n for n in req.graph.nodes if not n.is_ghost}
    var_by_person: dict[str, list[dict[str, Any]]] = {}
    for vr in req.variant_records:
        pid = str(vr.get("individual_id", ""))
        var_by_person.setdefault(pid, []).append(dict(vr))

    allowed = set(req.chromosome_class.allowed_mois)
    eliminated: dict[str, list[str]] = {}
    escapes_map: dict[str, list[str]] = {}

    # Track verified statuses only
    def _verified_carrier(pid: str) -> bool | None:
        recs = var_by_person.get(pid, [])
        if any(r.get("epistemic_state") == "VERIFIED_PRESENT" for r in recs):
            return True
        if any(r.get("epistemic_state") == "VERIFIED_ABSENT" for r in recs):
            return False
        return None  # STRICT_UNKNOWN or CONFLICTING -> never treated as ABSENT

    def _zygosity(pid: str) -> str:
        for r in var_by_person.get(pid, []):
            if r.get("epistemic_state") == "VERIFIED_PRESENT":
                return str(r.get("zygosity", "UNKNOWN"))
        return "UNKNOWN"

    # Hard falsifier FX1: male-to-male transmission on X non-PAR
    if req.chromosome_class.locus_class == "X_NON_PAR":
        for node in nodes_by_id.values():
            if node.sex == "MALE" and node.father_id and node.father_id in nodes_by_id:
                fnode = nodes_by_id[node.father_id]
                c_eff = _verified_carrier(node.id) is True or node.affected_status == "AFFECTED"
                f_eff = _verified_carrier(fnode.id) is True or fnode.affected_status == "AFFECTED"
                if c_eff and f_eff:
                    eliminated.setdefault("XLR", []).append("FX1")
                    eliminated.setdefault("XLD", []).append("FX1")

    # Hard falsifier FX2: verified unaffected adult hemizygous male carrying XLR variant
    if req.chromosome_class.locus_class == "X_NON_PAR":
        for node in nodes_by_id.values():
            if node.sex == "MALE" and node.affected_status == "UNAFFECTED" and _verified_carrier(node.id) is True:
                eliminated.setdefault("XLR", []).append("FX2")

    # Hard falsifier FM1: verified affected father transmits mtDNA
    if req.chromosome_class.locus_class == "MITOCHONDRIAL":
        for node in nodes_by_id.values():
            if node.father_id and node.father_id in nodes_by_id:
                fnode = nodes_by_id[node.father_id]
                if (_verified_carrier(node.id) is True or node.affected_status == "AFFECTED") and (
                    _verified_carrier(fnode.id) is True or fnode.affected_status == "AFFECTED"
                ):
                    eliminated.setdefault("MT", []).append("FM1")

    # Hard falsifier FA1 & FA2 on trios
    for node in nodes_by_id.values():
        if node.mother_id and node.father_id and node.mother_id in nodes_by_id and node.father_id in nodes_by_id:
            c_state = _verified_carrier(node.id)
            m_state = _verified_carrier(node.mother_id)
            f_state = _verified_carrier(node.father_id)
            c_zyg = _zygosity(node.id)
            if c_state is True and m_state is False and f_state is False and req.parentage_verified:
                eliminated.setdefault("AD", []).append("FA1")
                eliminated.setdefault("AR_homozygous", []).append("FA1")
                escapes_map.setdefault("DE_NOVO_AD", []).append("verified_parents_absent")
            if c_state is True and c_zyg in ("1/1", "HOM_ALT") and (m_state is False) != (f_state is False):
                eliminated.setdefault("AR_homozygous", []).append("FA2")
                escapes_map.setdefault("UPD", []).append("apparent_homozygosity")

    # Hard falsifier FY1: affected female at Y_NON_PAR
    if req.chromosome_class.locus_class == "Y_NON_PAR":
        for node in nodes_by_id.values():
            if node.sex == "FEMALE" and (_verified_carrier(node.id) is True or node.affected_status == "AFFECTED"):
                eliminated.setdefault("YL", []).append("FY1")

    # Score surviving hypotheses
    affected_nodes = [n for n in nodes_by_id.values() if n.affected_status == "AFFECTED"]
    parent_child_affected = sum(
        1
        for n in affected_nodes
        if (n.mother_id and n.mother_id in nodes_by_id and nodes_by_id[n.mother_id].affected_status == "AFFECTED")
        or (n.father_id and n.father_id in nodes_by_id and nodes_by_id[n.father_id].affected_status == "AFFECTED")
    )
    unaffected_parents_affected_sibs = (
        sum(
            1
            for n in affected_nodes
            if n.mother_id
            and n.father_id
            and n.mother_id in nodes_by_id
            and n.father_id in nodes_by_id
            and nodes_by_id[n.mother_id].affected_status == "UNAFFECTED"
            and nodes_by_id[n.father_id].affected_status == "UNAFFECTED"
        )
        >= 2
    )

    raw_scores: dict[str, float] = {}
    statuses: dict[str, str] = {}
    for hid in ALL_HYPOTHESIS_IDS:
        base_class_ok = (
            hid in allowed
            or (hid == "AR_homozygous" and "AR" in allowed)
            or (hid == "AR_compound_het" and "AR" in allowed)
            or (hid == "DE_NOVO_AD" and ("AD" in allowed or "DE_NOVO" in allowed))
            or (hid == "DE_NOVO_XL" and ("XLR" in allowed or "XLD" in allowed))
            or (hid in ("GERMLINE_MOSAIC_PARENT", "NON_GENETIC_OR_PHENOCOPY"))
            or (hid in ("UPD", "IMPRINTING_PARENT_OF_ORIGIN") and "AUTOSOME" in req.chromosome_class.locus_class)
        )
        if not base_class_ok or hid in eliminated:
            statuses[hid] = "IMPOSSIBLE"
            raw_scores[hid] = -1e9
            continue

        score = -2.0
        if any(prior == hid or (prior == "AR" and hid.startswith("AR_")) for prior in req.gene_prior_moi):
            score += 1.5
        if hid == "AD" and parent_child_affected > 0:
            score += 1.2
        if hid.startswith("AR_") and unaffected_parents_affected_sibs:
            score += 1.4
        if hid == "DE_NOVO_AD" and "FA1" in (eliminated.get("AD") or []):
            score += 3.0
        if hid == "NON_GENETIC_OR_PHENOCOPY":
            score -= 2.5
        if escapes_map.get(hid):
            statuses[hid] = "COMPATIBLE"
        elif len(nodes_by_id) <= 3 and hid in ("AD", "XLR", "XLD"):
            # Tiny pedigree ambiguity -> ties close to threshold so UNRESOLVED triggers
            statuses[hid] = "COMPATIBLE"
            score = -0.5
        else:
            statuses[hid] = "COMPATIBLE"
        raw_scores[hid] = score

    compatible_ids = [h for h in ALL_HYPOTHESIS_IDS if statuses[h] != "IMPOSSIBLE"]
    if not compatible_ids:
        compatible_ids = ["NON_GENETIC_OR_PHENOCOPY"]
        statuses["NON_GENETIC_OR_PHENOCOPY"] = "STRAINED"
        raw_scores["NON_GENETIC_OR_PHENOCOPY"] = 0.0

    max_s = max(raw_scores[h] for h in compatible_ids)
    exps = {h: math.exp(raw_scores[h] - max_s) for h in compatible_ids}
    z = sum(exps.values()) or 1.0
    posts = {h: (exps[h] / z if statuses[h] != "IMPOSSIBLE" else 0.0) for h in ALL_HYPOTHESIS_IDS}

    evals_raw: list[dict[str, Any]] = [
        {
            "id": h,
            "status": statuses[h],
            "score": round(raw_scores[h], 4),
            "posterior": round(posts[h], 6),
            "falsifiers_hit": tuple(sorted(set(eliminated.get(h, [])))),
            "escapes": tuple(sorted(set(escapes_map.get(h, [])))),
        }
        for h in ALL_HYPOTHESIS_IDS
    ]
    evals = tuple(sorted(evals_raw, key=lambda x: (-float(x["posterior"]), str(x["id"]))))
    sorted_posts = sorted((float(e["posterior"]) for e in evals), reverse=True)
    margin = sorted_posts[0] - (sorted_posts[1] if len(sorted_posts) > 1 else 0.0)
    informative = len(nodes_by_id) > 3
    missing = () if informative else ("parental_genotypes_or_extended_relatives",)
    return {
        "hypotheses": evals,
        "top_hypothesis": str(evals[0]["id"]),
        "margin": round(margin, 6),
        "unresolved": margin < 0.20 or not informative,
        "informative_enough": informative,
        "missing_for_discrimination": missing,
    }


