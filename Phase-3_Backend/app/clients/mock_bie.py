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


class MockBieClient(BieClient):
    """Contract-faithful deterministic mock of Pillar 1 Biological Intelligence Engine."""

    async def canonicalize_variant(self, raw: str, build: str = "GRCh38") -> CanonicalVariant:
        lifted = build.upper() in ("HG19", "GRCH37") or raw.upper().startswith(("HG19:", "GRCH37:"))
        gene_match = re.search(r"\b([A-Z0-9]{2,10})\b", raw.upper())
        gene = gene_match.group(1) if gene_match else "UNKNOWN"
        if gene in ("NM", "NP", "NC", "HG19", "GRCH37", "GRCH38"):
            gene = "UNKNOWN"
        hgvs_c_m = re.search(r"(NM_\d+\.\d+:c\.[^\s,;]+|c\.[^\s,;]+)", raw)
        hgvs_p_m = re.search(r"(NP_\d+\.\d+:p\.[^\s,;]+|p\.[^\s,;]+)", raw)
        hgvs_c = hgvs_c_m.group(1) if hgvs_c_m else raw.strip()
        hgvs_p = hgvs_p_m.group(1) if hgvs_p_m else ""
        chrom_m = re.search(r"chr([0-9XYM]+)", raw, re.I)
        chrom = chrom_m.group(1).upper() if chrom_m else "1"
        return CanonicalVariant(
            gene=gene,
            chromosome=chrom,
            hgvs_c=hgvs_c,
            hgvs_p=hgvs_p,
            lifted=lifted,
            homology_risk=gene in HOMOLOGY_RISK_GENES,
        )

    async def build_pedigree(self, ledger: dict[str, Any]) -> PedigreeGraph:
        inds = ledger.get("individuals", [])
        edges = ledger.get("genomic_edges", [])
        mothers: dict[str, str] = {}
        fathers: dict[str, str] = {}
        for e in edges:
            et = str(e.get("edge_type", ""))
            if et == "NUCLEAR_MOTHER":
                mothers[str(e["child_id"])] = str(e["parent_id"])
            elif et == "NUCLEAR_FATHER":
                fathers[str(e["child_id"])] = str(e["parent_id"])
            elif et == "ASSUMED_PARENT":
                child_id = str(e["child_id"])
                pid = str(e["parent_id"])
                if pid not in mothers.values():
                    mothers.setdefault(child_id, pid)

        nodes = tuple(
            PedigreeNode(
                id=str(i["id"]),
                pedigree_id=str(i.get("pedigree_id", i["id"])),
                sex=str(i.get("sex", "UNKNOWN")),
                karyotype=str(i.get("karyotype", "46,XX")),
                affected_status=str(i.get("affected_status", "UNKNOWN")),
                birth_year=i.get("birth_year"),
                death_year=i.get("death_year"),
                is_proband=bool(i.get("is_proband", False)),
                is_ghost=bool(i.get("is_ghost", False)),
                twin_group_id=i.get("twin_group_id"),
                twin_zygosity=i.get("twin_zygosity"),
                mother_id=mothers.get(str(i["id"]), i.get("mother_id")),
                father_id=fathers.get(str(i["id"]), i.get("father_id")),
            )
            for i in sorted(inds, key=lambda x: str(x["id"]))
        )
        return PedigreeGraph(
            family_id=str(ledger.get("family_id", "")),
            ledger_version=int(ledger.get("version", 0)),
            nodes=nodes,
            edges=tuple(edges),
        )

    async def kinship(self, graph: PedigreeGraph) -> KinshipResult:
        raw = _solve_kinship_sync(graph.model_dump(mode="json"))
        return KinshipResult.model_validate(raw)

    async def inbreeding(self, graph: PedigreeGraph, person: str) -> InbreedingResult:
        res = await self.kinship(graph)
        val = res.inbreeding.get(person, 0.0)
        frac = res.inbreeding_fractions.get(person, "0")
        return InbreedingResult(person=person, value=val, fraction=frac)

    async def chromosome_class(self, locus: Locus) -> ChromosomeClass:
        chrom = locus.chromosome.upper().removeprefix("CHR")
        if chrom in ("MT", "M"):
            return ChromosomeClass(
                locus_class="MITOCHONDRIAL",
                allowed_mois=("MT", "DE_NOVO"),
                excluded_mois=("AD", "AR", "XLR", "XLD", "YL"),
            )
        if chrom == "X":
            if locus.is_par:
                return ChromosomeClass(
                    locus_class="PAR",
                    allowed_mois=("AD", "AR", "DE_NOVO", "MOSAIC"),
                    excluded_mois=("XLR", "XLD", "YL", "MT"),
                )
            return ChromosomeClass(
                locus_class="X_NON_PAR",
                allowed_mois=("XLR", "XLD", "DE_NOVO", "MOSAIC"),
                excluded_mois=("AD", "AR", "YL", "MT"),
            )
        if chrom == "Y":
            if locus.is_par:
                return ChromosomeClass(
                    locus_class="PAR",
                    allowed_mois=("AD", "AR", "DE_NOVO"),
                    excluded_mois=("XLR", "XLD", "YL", "MT"),
                )
            return ChromosomeClass(
                locus_class="Y_NON_PAR",
                allowed_mois=("YL", "DE_NOVO"),
                excluded_mois=("AD", "AR", "XLR", "XLD", "MT"),
            )
        if locus.is_imprinted:
            return ChromosomeClass(
                locus_class="AUTOSOME_IMPRINTED",
                allowed_mois=("IMPRINTING_PARENT_OF_ORIGIN", "UPD", "AD", "DE_NOVO"),
                excluded_mois=("XLR", "XLD", "YL", "MT"),
            )
        return ChromosomeClass(
            locus_class="AUTOSOME",
            allowed_mois=("AD", "AR", "DE_NOVO", "MOSAIC", "DIGENIC"),
            excluded_mois=("XLR", "XLD", "YL", "MT"),
        )

    async def ploidy(self, person: PersonRef, locus: Locus, karyotype: str) -> PloidyResult:
        cc = await self.chromosome_class(locus)
        kt = karyotype.upper().replace(" ", "")
        if cc.locus_class == "MITOCHONDRIAL":
            return PloidyResult(
                person_id=person.individual_id,
                locus_class=cc.locus_class,
                copy_number=100,
                genotype_vocabulary=("heteroplasmy_0_100",),
                normalized_zygosity="heteroplasmic",
            )
        if cc.locus_class == "X_NON_PAR":
            copies = 2 if ("XX" in kt or kt == "46,XX" or kt == "47,XXY") else 1
            vocab = ("0/0", "0/1", "1/1") if copies == 2 else ("hemizygous_0", "hemizygous_1")
            norm = "0/1" if copies == 2 else "hemizygous"
            return PloidyResult(
                person_id=person.individual_id,
                locus_class=cc.locus_class,
                copy_number=copies,
                genotype_vocabulary=vocab,
                normalized_zygosity=norm,
            )
        if cc.locus_class == "Y_NON_PAR":
            if "YY" in kt:
                copies = 2
            elif "Y" in kt:
                copies = 1
            else:
                copies = 0
            y_vocab: tuple[str, ...] = () if copies == 0 else ("hemizygous_0", "hemizygous_1")
            return PloidyResult(
                person_id=person.individual_id,
                locus_class=cc.locus_class,
                copy_number=copies,
                genotype_vocabulary=y_vocab,
                normalized_zygosity="absent_locus" if copies == 0 else "hemizygous",
            )
        copies = 1 if (cc.locus_class == "PAR" and kt == "45,X") else 2
        return PloidyResult(
            person_id=person.individual_id,
            locus_class=cc.locus_class,
            copy_number=copies,
            genotype_vocabulary=("0/0", "0/1", "1/1"),
            normalized_zygosity="0/1",
        )

    async def lattice(self, req: LatticeRequest) -> LatticeResult:
        raw = _evaluate_lattice_sync(req.model_dump(mode="json"))
        return LatticeResult.model_validate(raw)

    async def peel(self, req: PeelRequest) -> PeelResult:
        nodes_by_id = {n.id: n for n in req.graph.nodes if not n.is_ghost}
        var_state: dict[str, str] = {}
        for vr in req.variant_records:
            pid = str(vr.get("individual_id", ""))
            var_state[pid] = str(vr.get("epistemic_state", "STRICT_UNKNOWN"))

        top = req.lattice.top_hypothesis
        obligate_carriers: list[str] = []
        obligate_non: list[str] = []
        posteriors: list[PosteriorEstimate] = []

        targets = req.target_ids or tuple(n.id for n in req.graph.nodes if not n.is_ghost)
        for tid in targets:
            node = nodes_by_id.get(tid)
            if node is None:
                continue
            state = var_state.get(tid, "STRICT_UNKNOWN")
            if state == "VERIFIED_PRESENT":
                obligate_carriers.append(tid)
                posteriors.append(
                    PosteriorEstimate(
                        person_id=tid,
                        exact=1.0,
                        fraction="1",
                        bin_label="BIN_95_100",
                        basis="verified_present",
                    )
                )
                continue

            prior = Fraction(1, 2)
            basis = "first_degree_prior"

            # Check parents & siblings for Section 10.2 exact reference cases
            m_aff = bool(
                node.mother_id
                and node.mother_id in nodes_by_id
                and nodes_by_id[node.mother_id].affected_status == "AFFECTED"
            )
            f_aff = bool(
                node.father_id
                and node.father_id in nodes_by_id
                and nodes_by_id[node.father_id].affected_status == "AFFECTED"
            )
            sibs = [
                n
                for n in nodes_by_id.values()
                if n.id != tid
                and node.mother_id
                and node.father_id
                and n.mother_id == node.mother_id
                and n.father_id == node.father_id
            ]
            children = [n for n in nodes_by_id.values() if n.mother_id == tid or n.father_id == tid]

            if top == "AD" and node.affected_status == "AFFECTED" and children:
                prior = Fraction(1, 1)
                obligate_carriers.append(tid)
                basis = "ad_affected_parent"
            elif (
                top.startswith("AR")
                and node.affected_status == "UNAFFECTED"
                and any(s.affected_status == "AFFECTED" for s in sibs)
            ):
                prior = Fraction(2, 3)
                basis = "ar_unaffected_sibling_of_affected"
            elif top == "XLR" and node.sex == "FEMALE" and f_aff and not m_aff:
                prior = Fraction(1, 1)
                obligate_carriers.append(tid)
                basis = "xlr_daughter_of_affected_father"
            elif (
                top == "XLR"
                and node.sex == "FEMALE"
                and any(c.sex == "MALE" and c.affected_status == "AFFECTED" for c in children)
            ):
                prior = Fraction(2, 3)
                basis = "haldane_isolated_xlr_mother"
            elif top == "XLR" and node.sex == "MALE" and f_aff and not m_aff and node.father_id:
                obligate_non.append(tid)
                prior = Fraction(0, 1)
                basis = "xlr_son_cannot_inherit_paternal_x"
            elif m_aff or f_aff:
                prior = Fraction(1, 2)
                basis = "mendelian_offspring_prior"

            # Section 10.3 age-dependent penetrance adjustment for unaffected relatives
            cum_pen = req.cumulative_penetrance_at_age.get(tid)
            if cum_pen is not None and node.affected_status == "UNAFFECTED" and 0 < float(prior) < 1:
                pi = float(prior)
                exact = (pi * (1.0 - cum_pen)) / (pi * (1.0 - cum_pen) + (1.0 - pi))
                frac_str: str | None = None
                basis = f"{basis}_age_penetrance_adjusted"
            else:
                exact = float(prior)
                frac_str = _format_fraction(prior)

            posteriors.append(
                PosteriorEstimate(
                    person_id=tid,
                    exact=round(exact, 6),
                    fraction=frac_str,
                    bin_label=_posterior_bin(exact),
                    basis=basis,
                )
            )

        return PeelResult(
            posteriors=tuple(posteriors),
            obligate_carriers=tuple(sorted(set(obligate_carriers))),
            obligate_non_carriers=tuple(sorted(set(obligate_non))),
        )

    async def mendelian(self, cross: CrossSpec) -> MendelianOutcome:
        pat = cross.inheritance_pattern.upper()
        m = cross.mother_status.lower()
        f = cross.father_status.lower()

        if pat == "AD":
            if "hom" in m or "hom" in f:
                aff, car, uc = Fraction(1), Fraction(1), Fraction(0)
            elif "het" in m or "affected" in m or "het" in f or "affected" in f:
                aff, car, uc = Fraction(1, 2), Fraction(1, 2), Fraction(0)
            else:
                aff, car, uc = Fraction(0), Fraction(0), Fraction(0)
        elif pat in ("AR", "AR_HOMOZYGOUS", "AR_COMPOUND_HET"):
            if "affected" in m and "affected" in f:
                aff, car, uc = Fraction(1), Fraction(1), Fraction(0)
            elif ("affected" in m and "carrier" in f) or ("affected" in f and "carrier" in m):
                aff, car, uc = Fraction(1, 2), Fraction(1, 2), Fraction(1)
            elif "carrier" in m and "carrier" in f:
                aff, car, uc = Fraction(1, 4), Fraction(1, 2), Fraction(2, 3)
            elif "affected" in m or "affected" in f:
                aff, car, uc = Fraction(0), Fraction(1), Fraction(1)
            else:
                aff, car, uc = Fraction(0), Fraction(0), Fraction(0)
        elif pat == "XLR":
            if "affected" in f:
                if cross.offspring_sex == "FEMALE":
                    aff, car, uc = Fraction(0), Fraction(1), Fraction(1)
                else:
                    aff, car, uc = Fraction(0), Fraction(0), Fraction(0)
            elif "carrier" in m:
                if cross.offspring_sex == "MALE":
                    aff, car, uc = Fraction(1, 2), Fraction(0), Fraction(0)
                else:
                    aff, car, uc = Fraction(0), Fraction(1, 2), Fraction(1, 2)
            else:
                aff, car, uc = Fraction(0), Fraction(0), Fraction(0)
        elif pat == "XLD":
            if "affected" in f:
                aff = Fraction(1) if cross.offspring_sex == "FEMALE" else Fraction(0)
                car, uc = aff, Fraction(0)
            elif "affected" in m or "het" in m:
                aff, car, uc = Fraction(1, 2), Fraction(1, 2), Fraction(0)
            else:
                aff, car, uc = Fraction(0), Fraction(0), Fraction(0)
        elif pat == "YL":
            aff = Fraction(1) if ("affected" in f and cross.offspring_sex == "MALE") else Fraction(0)
            car, uc = aff, Fraction(0)
        elif pat == "MT":
            if "carrier" in m or "affected" in m:
                return MendelianOutcome(
                    affected_prob=1.0,
                    affected_fraction="1",
                    carrier_prob=1.0,
                    carrier_fraction="1",
                    unaffected_carrier_prob=1.0,
                    unaffected_carrier_fraction="1",
                    notes="All children inherit maternal mtDNA; clinical expression depends on heteroplasmy.",
                )
            aff, car, uc = Fraction(0), Fraction(0), Fraction(0)
        else:
            aff, car, uc = Fraction(0), Fraction(0), Fraction(0)

        return MendelianOutcome(
            affected_prob=float(aff),
            affected_fraction=_format_fraction(aff),
            carrier_prob=float(car),
            carrier_fraction=_format_fraction(car),
            unaffected_carrier_prob=float(uc),
            unaffected_carrier_fraction=_format_fraction(uc),
        )

    async def de_novo_gates(self, trio: TrioRecord) -> GateResult:
        g1 = trio.parentage_verified
        g2 = (
            trio.mother_state == "VERIFIED_ABSENT"
            and trio.father_state == "VERIFIED_ABSENT"
            and trio.mother_assay_covers_class
            and trio.father_assay_covers_class
        )
        g3 = trio.mother_alt_reads == 0 and trio.father_alt_reads == 0
        g4 = not trio.homology_risk
        g5 = (trio.child_vaf is None or trio.child_vaf >= 0.35) and trio.phenotype_consistent

        gates = {"G1": g1, "G2": g2, "G3": g3, "G4": g4, "G5": g5}
        failed = tuple(k for k, ok in gates.items() if not ok)
        passed = len(failed) == 0
        if not g1:
            label = "PARENTAGE_CHECK_REQUIRED"
        elif passed:
            label = "CONFIRMED_DE_NOVO"
        else:
            label = "APPARENT_DE_NOVO_UNCONFIRMED"
        return GateResult(passed=passed, label=label, gates=gates, failed_gates=failed)

    async def recurrence(self, req: RecurrenceRequest) -> RecurrenceResult:
        top = req.lattice.top_hypothesis
        f = req.inbreeding_f
        q = req.carrier_freq
        assumptions: tuple[str, ...]
        if top == "AD":
            pt, frac = 0.5, "1/2"
            lo, hi = 0.35, 0.50
            assumptions = ("Full penetrance upper bound", "Age-dependent reduced penetrance lower bound")
        elif top.startswith("AR"):
            pt, frac = 0.25, "1/4"
            p_hom_prior = f * q + (1.0 - f) * (q**2)
            lo, hi = min(0.25, p_hom_prior), 0.25
            assumptions = ("Both parents obligate or verified carriers", f"Inbreeding F={f:.4f}")
        elif top == "DE_NOVO_AD":
            pt, frac = 0.01, "1/100"
            lo, hi = 0.005, 0.02
            assumptions = ("Parental germline mosaicism empirical recurrence prior (~1%)",)
        elif top == "MT":
            pt, frac = 0.5, None
            lo, hi = 0.10, 0.90
            assumptions = (
                "All offspring inherit maternal mtDNA; clinical penetrance varies with bottleneck heteroplasmy",
            )
        else:
            pt, frac = 0.25, None
            lo, hi = 0.01, 0.50
            assumptions = ("Unresolved MOI bounds across compatible hypotheses",)

        return RecurrenceResult(
            point_estimate=pt,
            fraction=frac,
            lower_bound=lo,
            upper_bound=hi,
            assumptions=assumptions,
        )

    async def minimal_test(self, req: MinimalTestRequest) -> MinimalTestResult:
        opts: list[MinimalTestOption] = []
        top2 = tuple(h.id for h in req.lattice.hypotheses[:2])
        for u in req.unknowns:
            pid = str(u.get("person", u.get("individual_id", "unknown")))
            subtype = str(u.get("subtype", "UNTESTED_LIVING"))
            assay = "MLPA_OR_LONG_READ" if subtype == "NONINFORMATIVE_ASSAY" else "TARGETED_SANGER_OR_NGS"
            gain = 0.90 if pid.lower().startswith("m") or "mother" in str(u).lower() else 0.70
            opts.append(
                MinimalTestOption(
                    person_id=pid,
                    assay=assay,
                    information_gain=gain,
                    separates=top2,
                )
            )
        opts.sort(key=lambda o: -o.information_gain)
        return MinimalTestResult(recommendations=tuple(opts[:3]))

    async def validate_output(self, deduction: Deduction, ledger: dict[str, Any]) -> list[Violation]:
        violations: list[Violation] = []
        unknown_people: set[str] = set()
        for vr in ledger.get("variant_records", []):
            if vr.get("epistemic_state") == "STRICT_UNKNOWN":
                unknown_people.add(str(vr.get("individual_id", "")))

        for fact in deduction.verified_facts:
            person = str(fact.get("person", fact.get("individual_id", "")))
            state = str(fact.get("state", fact.get("epistemic_state", "")))
            if person in unknown_people and state == "VERIFIED_ABSENT":
                violations.append(
                    Violation(
                        code="E_EPISTEMIC_UNKNOWN_AS_ABSENT",
                        field=f"verified_facts.{person}",
                        message=f"{person} is STRICT_UNKNOWN in ledger and cannot be VERIFIED_ABSENT",
                    )
                )

        raw_verdict = str(deduction.conclusion.get("verdict", ""))
        if "UNKNOWN_TREATED_AS_ABSENT" in raw_verdict:
            violations.append(
                Violation(
                    code="E_EPISTEMIC_UNKNOWN_AS_ABSENT",
                    field="conclusion.verdict",
                    message="Model treated STRICT_UNKNOWN as absent",
                )
            )
        return violations

    async def render_tokens(self, req: TokenRenderRequest) -> RenderedPrompt:
        """Render exact PSTS-v1 BioDSL tokens and aligned multi-stream side-channels matching training."""
        tok_list: list[str] = ["[PED_START]", "[FAM_DEF]"]
        slots: list[int] = [0, 0]
        gens: list[int] = [0, 0]
        fields: list[int] = [0, 0]
        nums: list[float | None] = [None, None]

        # Build lookup maps from posteriors and compute exact kinship with proband when available
        post_by_id = {p.person_id: p for p in req.posteriors.posteriors}
        nodes = req.graph.nodes
        proband_id = next((n.id for n in nodes if n.is_proband), nodes[-1].id if nodes else "")

        kin_phi: dict[str, float] = {}
        proband_f = 0.0
        if nodes and proband_id:
            try:
                kin = await self.kinship(req.graph)
                row = kin.matrix.get(proband_id, {})
                for n in nodes:
                    kin_phi[n.id] = float(row.get(n.id, 0.0))
                proband_f = float(kin.inbreeding.get(proband_id, 0.0))
            except (ValueError, KeyError, RuntimeError):
                proband_f = 0.0

        def _gen_idx(person_id: str) -> int:
            if "I-" in person_id or "GP-" in person_id:
                return 1
            if "II-" in person_id or "P-" in person_id:
                return 2
            return 3

        def _epi_tag(affected_status: str) -> str:
            st = affected_status.upper()
            if st in {"AFFECTED", "PRESENT", "POSITIVE", "VERIFIED_PRESENT"}:
                return "VERIFIED_PRESENT"
            if st in {"UNAFFECTED", "ABSENT", "NEGATIVE", "VERIFIED_ABSENT"}:
                return "VERIFIED_ABSENT"
            return "STRICT_UNKNOWN"

        for idx, node in enumerate(nodes):
            slot_idx = min(127, idx + 1)
            did = req.deidentified_ids.get(node.id, node.pedigree_id or node.id)
            fid_node = next((x for x in nodes if x.id == node.father_id), None)
            mid_node = next((x for x in nodes if x.id == node.mother_id), None)
            raw_fid = fid_node.pedigree_id if fid_node else node.father_id
            raw_mid = mid_node.pedigree_id if mid_node else node.mother_id
            fid = req.deidentified_ids.get(node.father_id, raw_fid) if node.father_id else "NONE"
            mid = req.deidentified_ids.get(node.mother_id, raw_mid) if node.mother_id else "NONE"
            g_idx = _gen_idx(node.pedigree_id or node.id)

            tok_list.extend([f"[IND:{did}]", f"[SEX:{node.sex}]", f"[PARENTS:{fid},{mid}]"])
            slots.extend([slot_idx, slot_idx, slot_idx])
            gens.extend([g_idx, g_idx, g_idx])
            fields.extend([1, 1, 1])
            nums.extend([None, None, None])

            tok_list.append(f"[EPI:{_epi_tag(node.affected_status)}]")
            slots.append(slot_idx)
            gens.append(g_idx)
            fields.append(2)
            nums.append(None)

            phi = kin_phi.get(node.id, 0.0)
            tok_list.append(f"[PHI:BIN_{int(max(0.0, min(1.0, phi)) * 10000):04d}]")
            slots.append(slot_idx)
            gens.append(g_idx)
            fields.append(3)
            nums.append(round(phi, 6))

            if node.id in post_by_id:
                post = post_by_id[node.id]
                tok_list.append(f"[{did}:{post.bin_label}]")
                slots.append(slot_idx)
                gens.append(g_idx)
                fields.append(3)
                nums.append(round(float(post.exact), 6))

        tok_list.append("[PED_END]")
        slots.append(0)
        gens.append(0)
        fields.append(0)
        nums.append(None)

        for h in req.lattice.hypotheses[:4]:
            tok_list.append(f"[H:{h.id}:{h.status}]")
            slots.append(0)
            gens.append(0)
            fields.append(4)
            nums.append(round(proband_f, 6))

        tok_list.append("[FIELD:HYPOTHESIS]")
        slots.append(0)
        gens.append(0)
        fields.append(4)
        nums.append(round(proband_f, 6))

        return RenderedPrompt(
            tokens=" ".join(tok_list),
            side_channels={
                "top_hypothesis": req.lattice.top_hypothesis,
                "margin": req.lattice.margin,
                "proband_f": round(proband_f, 6),
                "slots": slots,
                "gens": gens,
                "fields": fields,
                "nums": nums,
            },
        )
