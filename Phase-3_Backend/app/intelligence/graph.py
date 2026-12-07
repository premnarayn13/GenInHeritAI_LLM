"""Property graph builder, bounded subgraph query (<=500 nodes / <=2000 edges), and path explainer (Part 7)."""

from __future__ import annotations

from collections import deque
from typing import Any, Protocol

import networkx as nx  # type: ignore[import-untyped]  # networkx lacks bundled type stubs
from pydantic import BaseModel, ConfigDict, Field, JsonValue


class KnowledgeLookup(Protocol):
    """Structural protocol for gene MOI/penetrance lookup without importing clients layer."""

    def gene_moi(self, gene_symbol: str) -> Any: ...


MAX_SUBGRAPH_NODES = 500
MAX_SUBGRAPH_EDGES = 2000


class GraphNode(BaseModel):
    model_config = ConfigDict(frozen=True)

    node_id: str
    node_type: str  # Individual | Variant | Phenotype | Assay | Record | Hypothesis | Insight
    attrs: dict[str, JsonValue] = Field(default_factory=dict)


class GraphEdge(BaseModel):
    model_config = ConfigDict(frozen=True)

    src: str
    dst: str
    edge_type: str
    attrs: dict[str, JsonValue] = Field(default_factory=dict)
    evidence_ref: str | None = None


class PropertyGraph(BaseModel):
    model_config = ConfigDict(frozen=True)

    family_id: str
    ledger_version: int
    nodes: tuple[GraphNode, ...]
    edges: tuple[GraphEdge, ...]

    def to_nx(self) -> nx.MultiDiGraph:
        g = nx.MultiDiGraph()
        for n in self.nodes:
            g.add_node(n.node_id, node_type=n.node_type, **n.attrs)
        for e in self.edges:
            g.add_edge(e.src, e.dst, edge_type=e.edge_type, evidence_ref=e.evidence_ref, **e.attrs)
        return g


def build_property_graph(
    ledger: dict[str, Any],
    *,
    knowledge: KnowledgeLookup | None = None,
    hypotheses: list[dict[str, Any]] | None = None,
) -> PropertyGraph:
    """Materialise the biological property graph from a verified ledger snapshot (Part 7.2)."""
    fam_id = str(ledger.get("family_id", ""))
    ver = int(ledger.get("version", 0))
    nodes_map: dict[str, GraphNode] = {}
    edges: list[GraphEdge] = []

    def _add_node(nid: str, ntype: str, attrs: dict[str, JsonValue]) -> None:
        if nid not in nodes_map:
            nodes_map[nid] = GraphNode(node_id=nid, node_type=ntype, attrs=attrs)

    individuals: list[dict[str, Any]] = ledger.get("individuals", [])
    mothers_by_child: dict[str, str] = {}
    fathers_by_child: dict[str, str] = {}

    for ind in individuals:
        iid = str(ind["id"])
        _add_node(
            iid,
            "Individual",
            {
                "pedigree_id": str(ind.get("pedigree_id", iid)),
                "sex": str(ind.get("sex", "UNKNOWN")),
                "karyotype": str(ind.get("karyotype", "46,XX")),
                "affected_status": str(ind.get("affected_status", "UNKNOWN")),
                "birth_year": ind.get("birth_year"),
                "death_year": ind.get("death_year"),
                "is_proband": bool(ind.get("is_proband", False)),
                "is_ghost": bool(ind.get("is_ghost", False)),
            },
        )

    for edge in ledger.get("genomic_edges", []):
        et = str(edge.get("edge_type", ""))
        src = str(edge["parent_id"])
        dst = str(edge["child_id"])
        non_genomic = et in ("GESTATIONAL_CARRIER", "SOCIAL_PARENT")
        edges.append(
            GraphEdge(
                src=src,
                dst=dst,
                edge_type="PARENT_OF",
                attrs={"subtype": et, "non_genomic": non_genomic},
            )
        )
        if not non_genomic:
            if et == "NUCLEAR_MOTHER":
                mothers_by_child[dst] = src
            elif et == "NUCLEAR_FATHER":
                fathers_by_child[dst] = src

    # Derived edges: PARTNER_OF, TWIN_OF, HALF_SIB_OF
    couples_seen: set[tuple[str, str]] = set()
    for cid, mid in mothers_by_child.items():
        fid = fathers_by_child.get(cid)
        if fid:
            pair = (min(mid, fid), max(mid, fid))
            if pair not in couples_seen:
                couples_seen.add(pair)
                edges.append(GraphEdge(src=pair[0], dst=pair[1], edge_type="PARTNER_OF"))

    twin_groups: dict[str, list[dict[str, Any]]] = {}
    for ind in individuals:
        tg = ind.get("twin_group_id")
        if tg:
            twin_groups.setdefault(str(tg), []).append(ind)
    for members in twin_groups.values():
        if len(members) >= 2:
            zyg = str(members[0].get("twin_zygosity") or "unknown").lower()
            edges.append(
                GraphEdge(
                    src=str(members[0]["id"]),
                    dst=str(members[1]["id"]),
                    edge_type="TWIN_OF",
                    attrs={"zygosity": zyg},
                )
            )

    all_iids = [str(i["id"]) for i in individuals]
    for idx, a in enumerate(all_iids):
        for b in all_iids[idx + 1 :]:
            ma, fa = mothers_by_child.get(a), fathers_by_child.get(a)
            mb, fb = mothers_by_child.get(b), fathers_by_child.get(b)
            same_m = ma is not None and ma == mb
            same_f = fa is not None and fa == fb
            if same_m != same_f:
                edges.append(GraphEdge(src=a, dst=b, edge_type="HALF_SIB_OF"))

    # Evidence items & Assays
    for ev in ledger.get("evidence_items", []):
        ev_id = str(ev["id"])
        _add_node(
            ev_id,
            "Record",
            {
                "tier": str(ev.get("tier", "T1")),
                "lab_id": str(ev.get("lab_id", "UNKNOWN")),
                "report_date": str(ev.get("report_date") or ""),
            },
        )
        assay_id = f"assay:{ev.get('assay_type', 'UNKNOWN')}"
        scope_d = ev.get("assay_scope", {})
        _add_node(
            assay_id,
            "Assay",
            {
                "assay_type": str(ev.get("assay_type", "UNKNOWN")),
                "min_vaf": scope_d.get("min_vaf", 0.05) if isinstance(scope_d, dict) else 0.05,
            },
        )

    # Variant records & conflict detection between Tier-1 sources
    by_person_locus: dict[tuple[str, str], list[dict[str, Any]]] = {}
    for vr in ledger.get("variant_records", []):
        gene = str(vr.get("gene_symbol", "UNKNOWN"))
        hgvs = str(vr.get("hgvs_c") or vr.get("hgvs_g") or vr.get("locus_id", gene))
        vid = f"var:{gene}:{hgvs}"
        moi_hint = ""
        if knowledge is not None:
            gm = knowledge.gene_moi(gene)
            if gm is not None:
                moi_hint = ",".join(gm.moi_priors)
        _add_node(vid, "Variant", {"gene": gene, "hgvs": hgvs, "moi_prior": moi_hint})

        iid = str(vr["individual_id"])
        state = str(vr.get("epistemic_state", "STRICT_UNKNOWN"))
        ev_ref = vr.get("evidence_id")
        edges.append(
            GraphEdge(
                src=iid,
                dst=vid,
                edge_type="CARRIES",
                attrs={
                    "state": state,
                    "zygosity": str(vr.get("zygosity", "UNKNOWN")),
                    "unknown_subtype": vr.get("unknown_subtype"),
                },
                evidence_ref=str(ev_ref) if ev_ref else None,
            )
        )
        if ev_ref:
            edges.append(GraphEdge(src=iid, dst=f"assay:{vr.get('assay_type', 'UNKNOWN')}", edge_type="TESTED_BY"))
            if str(ev_ref) in nodes_map:
                edges.append(GraphEdge(src=vid, dst=str(ev_ref), edge_type="SUPPORTED_BY", evidence_ref=str(ev_ref)))

        if state in ("VERIFIED_PRESENT", "VERIFIED_ABSENT", "CONFLICTING"):
            by_person_locus.setdefault((iid, str(vr.get("locus_id", gene))), []).append(vr)

    for recs in by_person_locus.values():
        states = {str(r.get("epistemic_state")) for r in recs}
        if len(recs) >= 2 and (
            ("VERIFIED_PRESENT" in states and "VERIFIED_ABSENT" in states) or "CONFLICTING" in states
        ):
            r0 = recs[0].get("evidence_id")
            r1 = recs[1].get("evidence_id")
            if r0 and r1 and r0 != r1:
                edges.append(GraphEdge(src=str(r0), dst=str(r1), edge_type="CONTRADICTS"))

    # Phenotype observations
    for phe in ledger.get("phenotype_observations", []):
        hpo = str(phe["hpo_id"])
        pid = f"pheno:{hpo}"
        _add_node(
            pid,
            "Phenotype",
            {"hpo_id": hpo, "label": str(phe.get("hpo_label", hpo)), "onset_age": phe.get("onset_age")},
        )
        edges.append(
            GraphEdge(
                src=str(phe["individual_id"]),
                dst=pid,
                edge_type="HAS_PHENOTYPE",
                attrs={"state": str(phe.get("epistemic_state", "VERIFIED_PRESENT")), "onset_age": phe.get("onset_age")},
                evidence_ref=str(phe["evidence_id"]) if phe.get("evidence_id") else None,
            )
        )

    # Hypotheses from lattice
    for hyp in hypotheses or []:
        hid = f"hyp:{hyp['id']}"
        _add_node(hid, "Hypothesis", {"hypothesis_id": str(hyp["id"]), "status": str(hyp["status"])})
        etype = "EXCLUDES" if hyp["status"] == "IMPOSSIBLE" else "EXPLAINS"
        for nid, node in nodes_map.items():
            if node.node_type == "Variant":
                edges.append(GraphEdge(src=hid, dst=nid, edge_type=etype))

    return PropertyGraph(
        family_id=fam_id,
        ledger_version=ver,
        nodes=tuple(nodes_map.values()),
        edges=tuple(edges),
    )


def query_subgraph(
    graph: PropertyGraph,
    *,
    center: str | None = None,
    radius: int = 2,
    node_types: set[str] | None = None,
    edge_types: set[str] | None = None,
) -> PropertyGraph:
    """Return bounded subgraph adhering to hard limits (<=500 nodes, <=2000 edges, Part 7.6)."""
    nodes_by_id = {n.node_id: n for n in graph.nodes}
    selected_ids: set[str]

    if center and center in nodes_by_id:
        adj: dict[str, list[str]] = {nid: [] for nid in nodes_by_id}
        for e in graph.edges:
            if edge_types and e.edge_type not in edge_types:
                continue
            adj.setdefault(e.src, []).append(e.dst)
            adj.setdefault(e.dst, []).append(e.src)
        visited: set[str] = {center}
        q: deque[tuple[str, int]] = deque([(center, 0)])
        while q and len(visited) < MAX_SUBGRAPH_NODES:
            cur, depth = q.popleft()
            if depth >= radius:
                continue
            for nxt in adj.get(cur, []):
                if nxt not in visited:
                    visited.add(nxt)
                    q.append((nxt, depth + 1))
                    if len(visited) >= MAX_SUBGRAPH_NODES:
                        break
        selected_ids = visited
    else:
        selected_ids = set(list(nodes_by_id)[:MAX_SUBGRAPH_NODES])

    if node_types:
        selected_ids = {nid for nid in selected_ids if nodes_by_id[nid].node_type in node_types}

    nodes_out = tuple(nodes_by_id[nid] for nid in sorted(selected_ids))[:MAX_SUBGRAPH_NODES]
    kept_set = {n.node_id for n in nodes_out}
    edges_out = tuple(
        e
        for e in graph.edges
        if e.src in kept_set and e.dst in kept_set and (not edge_types or e.edge_type in edge_types)
    )[:MAX_SUBGRAPH_EDGES]

    return PropertyGraph(
        family_id=graph.family_id,
        ledger_version=graph.ledger_version,
        nodes=nodes_out,
        edges=edges_out,
    )


def shortest_evidence_path(
    graph: PropertyGraph,
    *,
    src: str,
    dst: str,
) -> list[dict[str, str]]:
    """Return shortest evidence path between two nodes with edge types (Part 7.5)."""
    adj: dict[str, list[tuple[str, GraphEdge]]] = {}
    for e in graph.edges:
        adj.setdefault(e.src, []).append((e.dst, e))
        adj.setdefault(e.dst, []).append((e.src, e))

    if src == dst:
        return []
    visited = {src}
    q: deque[tuple[str, list[GraphEdge]]] = deque([(src, [])])
    while q:
        cur, path = q.popleft()
        for nxt, edge in adj.get(cur, []):
            if nxt in visited:
                continue
            new_path = [*path, edge]
            if nxt == dst:
                return [
                    {
                        "from": e.src,
                        "to": e.dst,
                        "edge_type": e.edge_type,
                        "evidence_ref": e.evidence_ref or "",
                    }
                    for e in new_path
                ]
            visited.add(nxt)
            q.append((nxt, new_path))
    return []
