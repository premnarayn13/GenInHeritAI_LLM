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


