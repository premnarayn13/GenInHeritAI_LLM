"""Declarative visual specification schemas (Pydantic v2, strict, semantic color tokens only)."""

from __future__ import annotations

import json
import re
from enum import StrEnum
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

MAX_PLOTLY_BYTES = 512 * 1024  # 512 KB hard cap (Part 11.3)


class UiToken(StrEnum):
    """Semantic color token names (never raw hex values; avoids static secret-token false positives)."""

    STATE_VERIFIED_PRESENT = "state_verified_present"
    STATE_VERIFIED_ABSENT = "state_verified_absent"
    STATE_UNKNOWN = "state_unknown"
    STATE_CONFLICTING = "state_conflicting"
    STATUS_IMPOSSIBLE = "status_impossible"
    STATUS_STRAINED = "status_strained"
    STATUS_COMPATIBLE = "status_compatible"
    GHOST = "ghost"
    NEUTRAL_PRIMARY = "neutral_primary"
    NEUTRAL_MUTED = "neutral_muted"


SEMANTIC_COLOR_TOKENS: frozenset[str] = frozenset(t.value for t in UiToken)

_HEX_COLOR_RE = re.compile(r"#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{4}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})\b")
_DISALLOWED_URI_OR_SCRIPT_RE = re.compile(
    r"(?i)(?:<\s*script|javascript:|vbscript:|data:text/html|https?://|onerror\s*=|onload\s*=)"
)

ALLOWED_PLOTLY_TRACE_KEYS: frozenset[str] = frozenset(
    {
        "type",
        "name",
        "x",
        "y",
        "z",
        "text",
        "textposition",
        "hovertemplate",
        "marker",
        "line",
        "mode",
        "orientation",
        "error_y",
        "error_x",
        "fill",
        "fillcolor",
        "line_shape",
        "shape",
        "node",
        "link",
        "values",
        "labels",
        "customdata",
        "meta",
        "colorscale",
        "zmin",
        "zmax",
        "showscale",
        "xaxis",
        "yaxis",
        "legendgroup",
        "showlegend",
        "opacity",
        "width",
        "base",
    }
)

ALLOWED_PLOTLY_LAYOUT_KEYS: frozenset[str] = frozenset(
    {
        "title",
        "xaxis",
        "yaxis",
        "barmode",
        "legend",
        "annotations",
        "shapes",
        "hovermode",
        "margin",
        "height",
        "width",
        "showlegend",
    }
)

ALLOWED_PLOTLY_CONFIG_KEYS: frozenset[str] = frozenset(
    {
        "responsive",
        "displayModeBar",
        "staticPlot",
    }
)


def _scan_safe_value(value: JsonValue, path: str = "$") -> None:
    """Reject raw hex colors, inline scripts, and external URLs anywhere in visual payloads."""
    if isinstance(value, str):
        if _HEX_COLOR_RE.search(value):
            raise ValueError(f"raw hex color prohibited at {path}; use semantic color tokens")
        if _DISALLOWED_URI_OR_SCRIPT_RE.search(value):
            raise ValueError(f"disallowed script or external URL at {path}")
        return
    if isinstance(value, list):
        for idx, item in enumerate(value):
            _scan_safe_value(item, f"{path}[{idx}]")
        return
    if isinstance(value, dict):
        for k, v in value.items():
            if _DISALLOWED_URI_OR_SCRIPT_RE.search(str(k)):
                raise ValueError(f"disallowed key at {path}.{k}")
            _scan_safe_value(v, f"{path}.{k}")


class TableColumn(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    key: str
    label: str
    type: Literal["string", "number", "boolean", "fraction", "state"] = "string"


class AccessibleDataTable(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    columns: list[TableColumn] = Field(default_factory=list)
    rows: list[list[JsonValue]] = Field(default_factory=list)


class VisualProvenance(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    function_ids: list[str] = Field(default_factory=list)
    artifact_hashes: list[str] = Field(default_factory=list)


class _VisualBase(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    id: str = Field(min_length=1)
    title: str = Field(min_length=1)
    subtitle: str | None = None
    primary: bool = False
    alt_text: str = Field(min_length=1)
    data_table: AccessibleDataTable
    provenance: VisualProvenance
    role_visibility: list[str] = Field(min_length=1)

    @field_validator("alt_text", "title")
    @classmethod
    def _non_blank(cls, v: str) -> str:
        stripped = v.strip()
        if not stripped:
            raise ValueError("title and alt_text must be non-empty")
        return stripped


class PlotlySpec(_VisualBase):
    kind: Literal["plotly"] = "plotly"
    data: list[dict[str, JsonValue]]
    layout: dict[str, JsonValue] = Field(default_factory=dict)
    config: dict[str, JsonValue] | None = None

    @model_validator(mode="after")
    def _validate_plotly_safety(self) -> PlotlySpec:
        for idx, trace in enumerate(self.data):
            bad = set(trace) - ALLOWED_PLOTLY_TRACE_KEYS
            if bad:
                raise ValueError(f"disallowed plotly trace keys at data[{idx}]: {sorted(bad)}")
            _scan_safe_value(trace, f"data[{idx}]")
        bad_layout = set(self.layout) - ALLOWED_PLOTLY_LAYOUT_KEYS
        if bad_layout:
            raise ValueError(f"disallowed plotly layout keys: {sorted(bad_layout)}")
        _scan_safe_value(self.layout, "layout")
        if self.config is not None:
            bad_cfg = set(self.config) - ALLOWED_PLOTLY_CONFIG_KEYS
            if bad_cfg:
                raise ValueError(f"disallowed plotly config keys: {sorted(bad_cfg)}")
            _scan_safe_value(self.config, "config")
        raw = json.dumps(
            {"data": self.data, "layout": self.layout, "config": self.config},
            separators=(",", ":"),
        ).encode("utf-8")
        if len(raw) > MAX_PLOTLY_BYTES:
            raise ValueError(f"PlotlySpec exceeds 512 KB limit ({len(raw)} bytes)")
        return self


class PedigreeNode(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    id: str
    label: str
    sex: Literal["MALE", "FEMALE", "UNKNOWN", "INTERSEX"]
    karyotype: str = "46,XX"
    affected_state: str = "UNKNOWN"
    epistemic_state: str = "STRICT_UNKNOWN"
    deceased: bool = False
    proband: bool = False
    generation: int = Field(ge=1)
    x: int
    y: int
    badges: list[str] = Field(default_factory=list)


class PedigreeEdge(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid", populate_by_name=True)

    type: str
    from_: str = Field(alias="from")
    to: str
    style: str = "solid"


class PedigreeCouple(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    partner_a: str
    partner_b: str
    consanguineous: bool = False
    style: Literal["standard", "consanguineous"] = "standard"


class PedigreeSibship(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    parent_ids: list[str]
    child_ids: list[str]


class PedigreeTwin(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    twin_group_id: str
    member_ids: list[str]
    zygosity: Literal["mz", "dz", "unknown"] = "unknown"
    bar: bool = False


class PedigreeLegendItem(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    token: str
    label: str

    @field_validator("token")
    @classmethod
    def _token_allowed(cls, v: str) -> str:
        if v not in SEMANTIC_COLOR_TOKENS:
            raise ValueError(f"legend color token {v!r} must be a semantic token")
        return v


class PedigreeBounds(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    min_x: int
    max_x: int
    min_y: int
    max_y: int
    width: int
    height: int


class PedigreeSpec(_VisualBase):
    kind: Literal["pedigree"] = "pedigree"
    nodes: list[PedigreeNode]
    edges: list[PedigreeEdge]
    couples: list[PedigreeCouple]
    sibships: list[PedigreeSibship]
    twins: list[PedigreeTwin]
    legend: list[PedigreeLegendItem]
    bounds: PedigreeBounds

    @model_validator(mode="after")
    def _validate_no_hex(self) -> PedigreeSpec:
        _scan_safe_value(self.model_dump(mode="json", by_alias=True), "pedigree")
        return self


class GraphSpec(_VisualBase):
    kind: Literal["graph"] = "graph"
    nodes: list[dict[str, JsonValue]]
    edges: list[dict[str, JsonValue]]
    direction: Literal["TB", "LR"] = "TB"
    mermaid: str

    @model_validator(mode="after")
    def _validate_safe_mermaid(self) -> GraphSpec:
        if _DISALLOWED_URI_OR_SCRIPT_RE.search(self.mermaid):
            raise ValueError("mermaid string contains disallowed script or URL")
        if _HEX_COLOR_RE.search(self.mermaid):
            raise ValueError("mermaid string must not use raw hex colors")
        for idx, node in enumerate(self.nodes):
            _scan_safe_value(node, f"graph.nodes[{idx}]")
        for idx, edge in enumerate(self.edges):
            _scan_safe_value(edge, f"graph.edges[{idx}]")
        return self


class TableSpec(_VisualBase):
    kind: Literal["table"] = "table"
    columns: list[TableColumn]
    rows: list[list[JsonValue]]
    footnotes: list[str] = Field(default_factory=list)


ChartSpec = Annotated[PlotlySpec | PedigreeSpec | GraphSpec | TableSpec, Field(discriminator="kind")]


class VisualPlan(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    visuals: list[ChartSpec] = Field(default_factory=list, max_length=3)
    primary_id: str | None = None

    @model_validator(mode="after")
    def _validate_primary(self) -> VisualPlan:
        if not self.visuals:
            if self.primary_id is not None:
                raise ValueError("primary_id must be None when visuals is empty")
            return self
        ids = {v.id for v in self.visuals}
        primaries = [v.id for v in self.visuals if v.primary]
        if len(primaries) != 1:
            raise ValueError("exactly one visual must be marked primary=True")
        if self.primary_id != primaries[0] or self.primary_id not in ids:
            raise ValueError("primary_id must match the single primary visual")
        return self
