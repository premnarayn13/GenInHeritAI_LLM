"""Cohort and chart bin pooling with mandatory k < 5 and complementary suppression (Part 11.6)."""

from __future__ import annotations

from collections.abc import Mapping, Sequence

from pydantic import BaseModel, ConfigDict, Field, JsonValue

DEFAULT_MIN_CELL = 5


class PooledBin(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    label: str
    count: int | None
    display: str
    suppressed: bool
    complementary: bool = False
    metadata: dict[str, JsonValue] = Field(default_factory=dict)


class PooledTable(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    bins: list[PooledBin]
    total: int | None
    total_display: str
    total_suppressed: bool
    min_cell: int = DEFAULT_MIN_CELL


def pool_and_suppress(
    counts: Sequence[tuple[str, int]] | Mapping[str, int],
    *,
    min_cell: int = DEFAULT_MIN_CELL,
    metadata_by_label: Mapping[str, dict[str, JsonValue]] | None = None,
) -> PooledTable:
    """Pool counts by domain order and enforce k < min_cell + complementary suppression.

    Prevents recovery of any suppressed bin via subtraction from the published total.
    """
    ordered_items: list[tuple[str, int]] = (
        [(k, counts[k]) for k in counts] if isinstance(counts, Mapping) else [(str(k), int(v)) for k, v in counts]
    )
    meta = metadata_by_label or {}

    if min_cell < 2:
        raise ValueError("min_cell threshold must be >= 2")

    total = sum(v for _, v in ordered_items)
    primary_suppressed = {label for label, v in ordered_items if 0 < v < min_cell}
    complementary_suppressed: set[str] = set()

    # If exactly 1 non-zero cell is suppressed, a viewer knowing `total` could subtract
    # all visible cells from `total` to recover that exact count. Suppress the smallest
    # remaining non-zero cell so subtraction yields two unknowns.
    if len(primary_suppressed) == 1:
        candidates = sorted(
            (v, idx, label) for idx, (label, v) in enumerate(ordered_items) if label not in primary_suppressed and v > 0
        )
        if candidates:
            complementary_suppressed.add(candidates[0][2])

    # If a single non-zero bin exists overall and it is below threshold (total < min_cell),
    # suppress the published total as well.
    total_suppressed = 0 < total < min_cell
    all_suppressed = primary_suppressed | complementary_suppressed

    bins: list[PooledBin] = []
    for label, v in ordered_items:
        is_prim = label in primary_suppressed
        is_comp = label in complementary_suppressed
        is_supp = label in all_suppressed
        bins.append(
            PooledBin(
                label=label,
                count=None if is_supp else v,
                display=f"<{min_cell}" if is_supp else str(v),
                suppressed=is_supp,
                complementary=is_comp and not is_prim,
                metadata=dict(meta.get(label, {})),
            )
        )

    return PooledTable(
        bins=bins,
        total=None if total_suppressed else total,
        total_display=f"<{min_cell}" if total_suppressed else str(total),
        total_suppressed=total_suppressed,
        min_cell=min_cell,
    )
