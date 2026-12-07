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


