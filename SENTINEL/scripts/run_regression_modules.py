"""Execute authorized V1–V5 regression modules against the local portal."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / "pentest_tool"
sys.path.insert(0, str(TOOL))

from services.assessment_service import run_all_modules, run_module  # noqa: E402
from services.target_probe import probe_target  # noqa: E402


def main() -> int:
    target = probe_target()
    print("TARGET", json.dumps(target, indent=2))
    if not target.get("reachable"):
        print("Portal unreachable — aborting live regression.")
        return 2

    # Individual runs first (with V1 fixture + V5 manual field)
    individual = [
        ("V1", {"fixture_username": "Bishu"}),
        ("V2", {}),
        ("V3", {}),
        ("V4", {}),
        ("V5", {"manual_confirmation": "not_confirmed"}),
    ]
    print("\n=== Individual module runs ===")
    for mid, opts in individual:
        outcome = run_module(mid, options=opts)
        result = outcome.get("result") or {}
        print(
            f"{mid}: ok={outcome.get('ok')} ui={outcome.get('ui_state')} "
            f"status={result.get('result_status')} "
            f"obs={result.get('observed_behavior')}"
        )
        if not outcome.get("ok"):
            print("  ERROR", outcome.get("error"))
            return 1

    print("\n=== Sequential run-all ===")
    batch = run_all_modules()
    print(f"ok={batch.get('ok')} assessment_id={batch.get('assessment_id')}")
    if not batch.get("ok"):
        print("ERROR", batch.get("error"))
        return 1
    for row in batch.get("results") or []:
        print(
            f"{row.get('vulnerability_id')}: {row.get('result_status')} "
            f"| {row.get('observed_behavior')}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
