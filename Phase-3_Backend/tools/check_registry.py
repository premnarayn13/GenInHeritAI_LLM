"""Verify the 105-function registry, op counts, envelope markers, acyclic DAG, and docs/REGISTRY.md sync."""

from __future__ import annotations

import argparse
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.orchestrator.full_registry import build_full_registry  # noqa: E402
from app.orchestrator.plan_selector import INITIAL_BLACKBOARD_KEYS  # noqa: E402

EXPECTED_TOTAL = 105
EXPECTED_OP_COUNTS: dict[str, int] = {
    "READ": 13,
    "COMPUTE": 50,
    "INFER": 2,
    "VERIFY": 18,
    "SEARCH": 9,
    "RENDER": 8,
    "COMPOSE": 5,
}
EXPECTED_ENVELOPE_IDS = frozenset(
    {"F001", "F002", "F003", "F004", "F005", "F007", "F008", "F009", "F010", "F012", "F099", "F102", "F103", "F105"}
)


def render_registry_markdown() -> str:
    """Render deterministic markdown specification for all 105 registered functions."""
    reg = build_full_registry()
    ids = reg.ids()
    op_counts = dict(sorted(Counter(reg.spec(fid).op.value for fid in ids).items()))
    lines = [
        "# GenInherit 105-Function Registry",
        "",
        f"Total functions: **{len(ids)}** (Envelope: **{len(EXPECTED_ENVELOPE_IDS)}**, "
        f"Selectable: **{len(ids) - len(EXPECTED_ENVELOPE_IDS)}**)",
        "",
        "## Operation Distribution",
        "",
        "| Operation | Count |",
        "| :--- | :-: |",
    ]
    for op in ("READ", "COMPUTE", "INFER", "VERIFY", "SEARCH", "RENDER", "COMPOSE"):
        lines.append(f"| `{op}` | {op_counts.get(op, 0)} |")

    lines.extend(
        [
            "",
            "## Registered Functions (F001-F105)",
            "",
            "| ID | Name | Op | Envelope | Roles | Degradable | Cacheable | Requires | Provides | Trace Title |",
            "| :-: | :--- | :-: | :-: | :-: | :-: | :-: | :--- | :--- | :--- |",
        ]
    )
    for fid in ids:
        s = reg.spec(fid)
        roles_str = ",".join(sorted(r.value for r in s.roles))
        req_str = ", ".join(s.requires) if s.requires else "-"
        prov_str = ", ".join(s.provides) if s.provides else "-"
        lines.append(
            f"| `{s.id}` | `{s.name}` | `{s.op.value}` | {'yes' if s.envelope else 'no'} | "
            f"`{roles_str}` | {'yes' if s.degradable else 'no'} | {'yes' if s.cacheable else 'no'} | "
            f"{req_str} | {prov_str} | {s.trace_title} |"
        )
    lines.append("")
    return "\n".join(lines)


def verify_registry(*, write_doc: bool = False) -> int:
    """Validate registry invariants and optionally regenerate `docs/REGISTRY.md`."""
    reg = build_full_registry()
    ids = reg.ids()
    expected_ids = [f"F{i:03d}" for i in range(1, EXPECTED_TOTAL + 1)]
    if ids != expected_ids:
        sys.stderr.write(f"ERROR: Expected IDs F001..F105, got count={len(ids)}\n")
        return 1

    op_counts = dict(Counter(reg.spec(fid).op.value for fid in ids))
    if op_counts != EXPECTED_OP_COUNTS:
        sys.stderr.write(f"ERROR: Op distribution mismatch: {op_counts} != {EXPECTED_OP_COUNTS}\n")
        return 1

    env_ids = frozenset(fid for fid in ids if reg.spec(fid).envelope)
    if env_ids != EXPECTED_ENVELOPE_IDS:
        sys.stderr.write(f"ERROR: Envelope set mismatch: {sorted(env_ids)}\n")
        return 1

    reg.validate(INITIAL_BLACKBOARD_KEYS)

    expected_md = render_registry_markdown()
    doc_path = ROOT / "docs" / "REGISTRY.md"
    if write_doc:
        doc_path.parent.mkdir(parents=True, exist_ok=True)
        doc_path.write_text(expected_md, encoding="utf-8")
        sys.stdout.write(f"Wrote {doc_path} ({len(ids)} functions verified)\n")
        return 0

    if not doc_path.exists():
        sys.stderr.write(f"ERROR: Missing {doc_path}; run `python tools/check_registry.py --write`\n")
        return 1

    actual_md = doc_path.read_text(encoding="utf-8").replace("\r\n", "\n")
    if actual_md != expected_md:
        sys.stderr.write("ERROR: docs/REGISTRY.md is out of date; run `python tools/check_registry.py --write`\n")
        return 1

    sys.stdout.write(f"Registry check OK: {len(ids)} functions, DAG acyclic, docs/REGISTRY.md up to date.\n")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Verify 105-function registry and docs/REGISTRY.md")
    parser.add_argument("--write", action="store_true", help="Regenerate docs/REGISTRY.md from registry specs")
    args = parser.parse_args(argv)
    return verify_registry(write_doc=bool(args.write))


if __name__ == "__main__":
    raise SystemExit(main())
