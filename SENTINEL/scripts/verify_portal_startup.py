"""Start each portal briefly and confirm expected routes respond."""

from __future__ import annotations

import subprocess
import sys
import time
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
PYTHON = ROOT / ".venv" / "Scripts" / "python.exe"
ROUTES = ["/", "/login", "/quick-login", "/lab-cases", "/health"]


def wait_health(timeout: float = 12.0) -> bool:
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            r = requests.get("http://127.0.0.1:5000/health", timeout=1)
            if r.status_code == 200:
                return True
        except requests.RequestException:
            time.sleep(0.4)
    return False


def check_edition(app_dir: Path) -> dict:
    proc = subprocess.Popen(
        [str(PYTHON), "app.py"],
        cwd=str(app_dir),
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        if not wait_health():
            return {"app": app_dir.name, "ok": False, "error": "health timeout"}
        health = requests.get("http://127.0.0.1:5000/health", timeout=2).json()
        statuses = {}
        for route in ROUTES:
            statuses[route] = requests.get(
                f"http://127.0.0.1:5000{route}",
                allow_redirects=False,
                timeout=2,
            ).status_code
        warning = False
        if app_dir.name == "vulnerable_app":
            login = requests.get("http://127.0.0.1:5000/login", timeout=2).text
            warning = "AUTHORIZED LABORATORY ONLY" in login
        return {
            "app": app_dir.name,
            "ok": True,
            "service": health.get("service"),
            "routes": statuses,
            "warning_banner": warning,
        }
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()
        time.sleep(0.8)


def main() -> int:
    results = []
    for name in ("vulnerable_app", "fixed_app"):
        results.append(check_edition(ROOT / name))
    for row in results:
        print(row)
    if not all(r.get("ok") for r in results):
        return 1
    # Learning must show banner; secured must not be required here beyond ok
    learning = next(r for r in results if r["app"] == "vulnerable_app")
    if not learning.get("warning_banner"):
        print("Learning edition missing warning banner")
        return 1
    print("BOTH_PORTALS_START_OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
