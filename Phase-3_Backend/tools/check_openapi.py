"""Verify FastAPI OpenAPI schema matches frozen `openapi.snapshot.json` (Part 19.1)."""

from __future__ import annotations

import argparse
import asyncio
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.core.config import Env, Settings, reset_settings_cache  # noqa: E402
from app.main import create_app  # noqa: E402


def _build_canonical_openapi() -> str:
    reset_settings_cache()
    cfg = Settings(
        env=Env.TEST,
        database_url="sqlite+aiosqlite:///:memory:",
        json_logs=False,
    )
    app = create_app(cfg)
    try:
        schema = app.openapi()
        return json.dumps(schema, sort_keys=True, indent=2) + "\n"
    finally:
        asyncio.run(app.state.container.shutdown())


def verify_openapi(*, update: bool = False) -> int:
    """Compare live OpenAPI JSON against `openapi.snapshot.json` (or update if `--update`)."""
    rendered = _build_canonical_openapi()
    snap_path = ROOT / "openapi.snapshot.json"
    if update:
        snap_path.write_text(rendered, encoding="utf-8")
        sys.stdout.write(f"Updated {snap_path} ({len(rendered)} bytes)\n")
        return 0

    if not snap_path.exists():
        sys.stderr.write(f"ERROR: Missing {snap_path}; run `python tools/check_openapi.py --update`\n")
        return 1

    existing = snap_path.read_text(encoding="utf-8").replace("\r\n", "\n")
    if existing != rendered:
        sys.stderr.write("ERROR: openapi.snapshot.json does not match live OpenAPI schema\n")
        return 1

    sys.stdout.write(f"OpenAPI snapshot check OK ({len(rendered)} bytes matched).\n")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check frozen OpenAPI snapshot against FastAPI app")
    parser.add_argument("--update", action="store_true", help="Write current OpenAPI schema to openapi.snapshot.json")
    args = parser.parse_args(argv)
    return verify_openapi(update=bool(args.update))


if __name__ == "__main__":
    raise SystemExit(main())
