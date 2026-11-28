"""Capture SENTINEL portal + console screenshots into VisioSpark/Pictures."""

from __future__ import annotations

import re
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

OUT = Path(r"C:\Users\muham\OneDrive\Desktop\VisioSpark\Pictures")
PORTAL = "http://127.0.0.1:5000"
CONSOLE = "http://127.0.0.1:5001"
VIEW = {"width": 1440, "height": 900}


def shot(page, name: str) -> None:
    path = OUT / f"{name}.png"
    page.screenshot(path=str(path), full_page=True)
    print(f"saved {path.name}")


def login(page, username: str, password: str, route: str = "/login") -> None:
    page.goto(f"{PORTAL}{route}", wait_until="networkidle")
    page.fill("#username", username)
    page.fill("#password", password)
    page.click('button[type="submit"]')
    page.wait_for_url(re.compile(r".*/dashboard"), timeout=15000)


def logout(page) -> None:
    page.goto(f"{PORTAL}/dashboard", wait_until="networkidle")
    page.click('button[data-confirm-open="#logout-dialog"]')
    page.wait_for_selector("#logout-dialog.is-open, #logout-dialog[open], .dialog-backdrop.is-open", timeout=5000)
    shot(page, "13b-portal-logout-dialog")
    page.locator('#logout-dialog button[type="submit"], .dialog-actions button.btn-danger').click()
    page.wait_for_url(re.compile(r".*/login"), timeout=15000)


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport=VIEW)
        page = context.new_page()

        # --- Portal guest ---
        page.goto(f"{PORTAL}/login", wait_until="networkidle")
        shot(page, "01-portal-login")

        page.goto(f"{PORTAL}/quick-login", wait_until="networkidle")
        shot(page, "02-portal-quick-login")

        page.goto(f"{PORTAL}/about", wait_until="networkidle")
        shot(page, "03-portal-about-guest")

        page.goto(f"{PORTAL}/security-information", wait_until="networkidle")
        shot(page, "04-portal-security-info-guest")

        page.goto(f"{PORTAL}/lab-cases", wait_until="networkidle")
        shot(page, "05-portal-lab-cases-guest")

        # --- Employee session ---
        login(page, "nashwan", "GhiasLab#2026")
        shot(page, "06-portal-dashboard-employee")

        page.goto(f"{PORTAL}/profile/1", wait_until="networkidle")
        shot(page, "07-portal-profile-own")

        page.goto(f"{PORTAL}/search", wait_until="networkidle")
        shot(page, "08-portal-search-empty")

        page.goto(f"{PORTAL}/search?q=nashwan", wait_until="networkidle")
        shot(page, "09-portal-search-results")

        page.goto(f"{PORTAL}/lab-cases", wait_until="networkidle")
        shot(page, "10-portal-lab-cases")

        page.goto(f"{PORTAL}/lab-cases/V1", wait_until="networkidle")
        shot(page, "11-portal-lab-case-V1")

        page.goto(f"{PORTAL}/about", wait_until="networkidle")
        shot(page, "12-portal-about")

        page.goto(f"{PORTAL}/security-information", wait_until="networkidle")
        shot(page, "13-portal-security-info")

        # logout dialog then re-login as admin
        try:
            logout(page)
        except Exception as exc:  # noqa: BLE001
            print(f"logout dialog capture skipped: {exc}")
            page.goto(f"{PORTAL}/login", wait_until="networkidle")

        login(page, "administrator", "AdminLab#2026")
        shot(page, "14-portal-dashboard-admin")

        page.goto(f"{PORTAL}/admin", wait_until="networkidle")
        shot(page, "15-portal-admin-directory")

        page.goto(f"{PORTAL}/profile/2", wait_until="networkidle")
        shot(page, "16-portal-profile-other-as-admin")

        # --- Console ---
        page.goto(f"{CONSOLE}/", wait_until="networkidle")
        shot(page, "20-console-overview")

        page.goto(f"{CONSOLE}/modules", wait_until="networkidle")
        shot(page, "21-console-modules")

        page.goto(f"{CONSOLE}/modules/V1", wait_until="networkidle")
        shot(page, "22-console-module-detail-V1")

        page.goto(f"{CONSOLE}/history", wait_until="networkidle")
        shot(page, "23-console-history")

        page.goto(f"{CONSOLE}/comparison", wait_until="networkidle")
        shot(page, "24-console-comparison")

        page.goto(f"{CONSOLE}/evidence", wait_until="networkidle")
        shot(page, "25-console-evidence")

        # evidence detail if any result exists
        link = page.locator('a[href*="/evidence/"]').first
        if link.count():
            href = link.get_attribute("href")
            if href:
                page.goto(f"{CONSOLE}{href}" if href.startswith("/") else href, wait_until="networkidle")
                shot(page, "26-console-evidence-detail")

        page.goto(f"{CONSOLE}/reports", wait_until="networkidle")
        shot(page, "27-console-reports")

        page.goto(f"{CONSOLE}/settings", wait_until="networkidle")
        shot(page, "28-console-settings")

        # modules run-all dialog
        page.goto(f"{CONSOLE}/modules", wait_until="networkidle")
        page.click('button[data-confirm-open="#run-all-dialog"]')
        page.wait_for_selector("#run-all-dialog.is-open, .dialog-backdrop.is-open", timeout=5000)
        shot(page, "29-console-run-all-dialog")

        # mobile variants of key screens
        page.set_viewport_size({"width": 375, "height": 812})
        page.goto(f"{PORTAL}/dashboard", wait_until="networkidle")
        shot(page, "30-portal-dashboard-mobile-375")
        page.goto(f"{CONSOLE}/", wait_until="networkidle")
        shot(page, "31-console-overview-mobile-375")

        page.set_viewport_size({"width": 768, "height": 1024})
        page.goto(f"{PORTAL}/dashboard", wait_until="networkidle")
        shot(page, "32-portal-dashboard-tablet-768")
        page.goto(f"{CONSOLE}/modules", wait_until="networkidle")
        shot(page, "33-console-modules-tablet-768")

        browser.close()

    files = sorted(OUT.glob("*.png"))
    print(f"\n{len(files)} screenshots in {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
