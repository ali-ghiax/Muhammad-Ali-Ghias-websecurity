"""Helpers for isolating Flask app imports across SENTINEL portals."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

PORTAL_MODULE_PREFIXES = (
    "app",
    "config",
    "database",
    "seed",
    "routes",
    "services",
    "modules",
    "lab",
)

# Also clear nested imported modules like routes.auth / services.auth / lab.*
NESTED_PREFIXES = ("routes.", "services.", "modules.", "lab.")


def purge_portal_modules() -> None:
    for name in list(sys.modules):
        if name in PORTAL_MODULE_PREFIXES or name.startswith(PORTAL_MODULE_PREFIXES + NESTED_PREFIXES):
            sys.modules.pop(name, None)


def load_app_dir(app_dir: Path) -> None:
    purge_portal_modules()
    portal_roots = {
        (ROOT / "vulnerable_app").resolve(),
        (ROOT / "fixed_app").resolve(),
        (ROOT / "pentest_tool").resolve(),
    }
    cleaned = [p for p in sys.path if Path(p).resolve() not in portal_roots]
    sys.path[:] = cleaned
    sys.path.insert(0, str(app_dir))
