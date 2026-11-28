"""Extra SENTINEL screenshots into VisioSpark/Pictures."""

from __future__ import annotations

import re
import sqlite3
from pathlib import Path

from playwright.sync_api import sync_playwright

OUT = Path(r"C:\Users\muham\OneDrive\Desktop\VisioSpark\Pictures")
PORTAL = "http://127.0.0.1:5000"
CONSOLE = "http://127.0.0.1:5001"
DB = Path(__file__).resolve().parents[1] / "pentest_tool" / "security_results.db"


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    rid = None
    if DB.exists():
        rows = sqlite3.connect(DB).execute(
            "select id from test_results order by id desc limit 1"
        ).fetchall()
        if rows:
            rid = rows[0][0]

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1440, "height": 900})

        page.goto(f"{PORTAL}/login", wait_until="networkidle")
        page.fill("#username", "nashwan")
        page.fill("#password", "GhiasLab#2026")
        page.click('button[type="submit"]')
        page.wait_for_url(re.compile(r".*/dashboard"), timeout=15000)

        for case in ["V1", "V2", "V3", "V4", "V5"]:
            page.goto(f"{PORTAL}/lab-cases/{case}", wait_until="networkidle")
            page.screenshot(path=str(OUT / f"11-portal-lab-case-{case}.png"), full_page=True)
            print("saved", case)

        page.goto(f"{CONSOLE}/modules/V1", wait_until="networkidle")
        page.screenshot(path=str(OUT / "22-console-module-detail-V1.png"), full_page=True)

        page.goto(f"{CONSOLE}/modules/V3", wait_until="networkidle")
        page.screenshot(path=str(OUT / "22b-console-module-detail-V3.png"), full_page=True)

        if rid is not None:
            page.goto(f"{CONSOLE}/evidence/{rid}", wait_until="networkidle")
            page.screenshot(path=str(OUT / "26-console-evidence-detail.png"), full_page=True)
            print("saved evidence", rid)

        browser.close()

    files = sorted(OUT.glob("*.png"))
    print(f"TOTAL {len(files)}")
    for f in files:
        print(f.name)


if __name__ == "__main__":
    main()
