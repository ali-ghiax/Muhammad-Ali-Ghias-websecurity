"""Quick live workflow check against http://127.0.0.1:5000."""

from __future__ import annotations

import re
import sys

import requests

_CSRF_RE = re.compile(
    r'name=["\']csrf_token["\'][^>]*value=["\']([^"\']+)["\']'
    r'|value=["\']([^"\']+)["\'][^>]*name=["\']csrf_token["\']',
    re.IGNORECASE,
)


def _csrf(html: str) -> str | None:
    match = _CSRF_RE.search(html or "")
    if not match:
        return None
    return match.group(1) or match.group(2)


def _post_form(session: requests.Session, base: str, path: str, fields: dict) -> requests.Response:
    page = session.get(f"{base}{path}")
    data = dict(fields)
    token = _csrf(page.text)
    if token:
        data["csrf_token"] = token
    return session.post(f"{base}{path}", data=data, allow_redirects=False)


def main() -> int:
    base = "http://127.0.0.1:5000"
    s = requests.Session()
    checks: list[tuple[str, bool]] = []

    r = s.get(f"{base}/", allow_redirects=False)
    checks.append(
        (
            "root_redirect",
            r.status_code in (302, 303) and "/login" in r.headers.get("Location", ""),
        )
    )

    r = s.get(f"{base}/login")
    checks.append(("login_page", r.status_code == 200 and "Sign in" in r.text))

    r = _post_form(s, base, "/login", {"username": "nashwan", "password": "GhiasLab#2026"})
    checks.append(
        (
            "login_post",
            r.status_code in (302, 303) and "/dashboard" in r.headers.get("Location", ""),
        )
    )

    r = s.get(f"{base}/dashboard")
    checks.append(
        (
            "dashboard",
            r.status_code == 200
            and "SENTINEL-AUTHENTICATED-USER" in r.text
            and "Nashwan Abbas" in r.text,
        )
    )

    r = s.get(f"{base}/profile/1")
    checks.append(
        ("own_profile", r.status_code == 200 and "SENTINEL-PROFILE-MARKER:NASHWAN-001" in r.text)
    )

    r = s.get(f"{base}/profile/2")
    checks.append(("idor_denied", r.status_code == 403))

    r = s.get(f"{base}/search", params={"q": "<b>nashwan</b>"})
    checks.append(
        (
            "search_escaped",
            r.status_code == 200
            and "&lt;b&gt;nashwan&lt;/b&gt;" in r.text
            and "<b>nashwan</b>" not in r.text,
        )
    )

    r = s.get(f"{base}/admin")
    checks.append(("employee_admin_denied", r.status_code == 403))

    admin = requests.Session()
    _post_form(
        admin,
        base,
        "/quick-login",
        {"username": "administrator", "password": "AdminLab#2026"},
    )
    # Follow redirect manually if needed
    if admin.get(f"{base}/dashboard").status_code == 200:
        pass
    r = admin.get(f"{base}/admin")
    checks.append(("admin_ok", r.status_code == 200 and "SENTINEL-ADMIN-ACCESS-GRANTED" in r.text))

    # Logout needs CSRF from an authenticated page
    dash = s.get(f"{base}/dashboard")
    token = _csrf(dash.text)
    logout_data = {"csrf_token": token} if token else {}
    r = s.post(f"{base}/logout", data=logout_data, allow_redirects=False)
    checks.append(("logout", r.status_code in (302, 303)))
    r = s.get(f"{base}/dashboard", allow_redirects=False)
    checks.append(
        (
            "session_cleared",
            r.status_code in (302, 303) and "/login" in r.headers.get("Location", ""),
        )
    )

    failed = [name for name, ok in checks if not ok]
    for name, ok in checks:
        print(f"{'PASS' if ok else 'FAIL'} {name}")
    if failed:
        print("FAILED:", ", ".join(failed))
        return 1
    print("ALL_LIVE_CHECKS_PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
