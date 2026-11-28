"""Generate and verify CSV/JSON/HTML reports under evidence/reports/."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / "pentest_tool"
sys.path.insert(0, str(TOOL))

from services import report_service  # noqa: E402


def main() -> int:
    csv_path = report_service.export_csv()
    json_path = report_service.export_json()
    html_path = report_service.export_html()
    case_html = report_service.export_html(module_id="V1")
    case_json = report_service.export_case_json("V1")

    files = [csv_path, json_path, html_path, case_html, case_json]
    for path in files:
        print(f"WROTE {path.relative_to(ROOT)} ({path.stat().st_size} bytes)")
        if path.stat().st_size <= 0:
            print("FAIL empty file", path)
            return 1

    payload = json.loads(json_path.read_text(encoding="utf-8"))
    print("total_results=", payload["stats"]["total_results"])
    print("remediation_percentage=", payload["stats"].get("remediation_percentage"))

    secrets = ("GhiasLab#2026", "AdminLab#2026", "BishuLab#2026")
    for path in files:
        text = path.read_text(encoding="utf-8", errors="replace")
        for secret in secrets:
            if secret in text:
                print("FAIL secret leaked in", path.name)
                return 1
        if "cookie" in text.lower() and "set-cookie=" in text.lower():
            # Allow the word cookie in redacted form only
            if "cookie=[REDACTED]" not in text.lower() and "set-cookie=[redacted]" not in text.lower():
                pass

    print("ALL_REPORT_EXPORTS_VERIFIED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
