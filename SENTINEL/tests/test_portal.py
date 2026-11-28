"""Employee portal workflow tests for learning and secured editions."""

from __future__ import annotations

import re

import pytest

from tests.portal_loader import ROOT, load_app_dir, purge_portal_modules

_CSRF_RE = re.compile(
    r'name=["\']csrf_token["\'][^>]*value=["\']([^"\']+)["\']'
    r'|value=["\']([^"\']+)["\'][^>]*name=["\']csrf_token["\']',
    re.IGNORECASE,
)


@pytest.fixture(params=["vulnerable_app", "fixed_app"])
def portal_client(request, tmp_path, monkeypatch):
    app_dir = ROOT / request.param
    load_app_dir(app_dir)
    monkeypatch.chdir(app_dir)

    import config as cfg
    import database as db
    import seed as seed_mod
    import app as portal_app

    db_path = tmp_path / f"{request.param}_portal.db"
    monkeypatch.setattr(cfg.Config, "DATABASE_PATH", db_path)
    monkeypatch.setattr(db.Config, "DATABASE_PATH", db_path)
    seed_mod.seed_users(db_path, reset=True)

    application = portal_app.create_app()
    application.config["TESTING"] = True
    with application.test_client() as client:
        yield {
            "client": client,
            "name": request.param,
            "db": db,
            "db_path": db_path,
        }

    purge_portal_modules()


def _extract_csrf(html: bytes | str) -> str | None:
    text = html.decode() if isinstance(html, bytes) else html
    match = _CSRF_RE.search(text)
    if not match:
        return None
    return match.group(1) or match.group(2)


def _form_data(client, route: str, **fields) -> dict:
    page = client.get(route)
    data = dict(fields)
    token = _extract_csrf(page.data)
    if token:
        data["csrf_token"] = token
    return data


def _login(client, username="nashwan", password="GhiasLab#2026", route="/login"):
    return client.post(
        route,
        data=_form_data(client, route, username=username, password=password),
        follow_redirects=False,
    )


def test_root_redirects_to_login(portal_client):
    response = portal_client["client"].get("/")
    assert response.status_code in (302, 303)
    assert "/login" in response.headers["Location"]


def test_login_page_renders(portal_client):
    response = portal_client["client"].get("/login")
    assert response.status_code == 200
    assert b"Sign in" in response.data
    assert b"password" in response.data
    assert b"Local educational environment" in response.data
    if portal_client["name"] == "fixed_app":
        assert b"csrf_token" in response.data


def test_valid_login_reaches_dashboard(portal_client):
    client = portal_client["client"]
    response = _login(client)
    assert response.status_code in (302, 303)
    assert "/dashboard" in response.headers["Location"]

    dash = client.get("/dashboard")
    assert dash.status_code == 200
    assert b"Nashwan Abbas" in dash.data
    assert b"SENTINEL-AUTHENTICATED-USER" in dash.data
    assert b"nashwan" in dash.data


def test_quick_login_valid_and_invalid(portal_client):
    client = portal_client["client"]
    bad = client.post(
        "/quick-login",
        data=_form_data(client, "/quick-login", username="nashwan", password="wrong"),
        follow_redirects=False,
    )
    if portal_client["name"] == "vulnerable_app":
        # Learning V2 demo accepts incorrect passwords.
        assert bad.status_code in (302, 303)
        assert "/dashboard" in bad.headers["Location"]
    else:
        bad_follow = client.post(
            "/quick-login",
            data=_form_data(client, "/quick-login", username="nashwan", password="wrong"),
            follow_redirects=True,
        )
        assert b"Invalid username or password" in bad_follow.data
        good = _login(client, route="/quick-login")
        assert good.status_code in (302, 303)
        assert "/dashboard" in good.headers["Location"]


def test_invalid_login_rejected(portal_client):
    client = portal_client["client"]
    response = client.post(
        "/login",
        data=_form_data(client, "/login", username="nashwan", password="nope"),
        follow_redirects=False,
    )
    if portal_client["name"] == "vulnerable_app":
        # Learning V1 demo ignores password predicate.
        assert response.status_code in (302, 303)
        assert "/dashboard" in response.headers["Location"]
        assert b"SENTINEL-AUTHENTICATED-USER" in client.get("/dashboard").data
    else:
        followed = client.post(
            "/login",
            data=_form_data(client, "/login", username="nashwan", password="nope"),
            follow_redirects=True,
        )
        assert b"Invalid username or password" in followed.data
        dash = client.get("/dashboard", follow_redirects=False)
        assert dash.status_code in (302, 303)
        assert "/login" in dash.headers["Location"]


def test_employee_cannot_access_admin(portal_client):
    client = portal_client["client"]
    _login(client)
    response = client.get("/admin")
    if portal_client["name"] == "vulnerable_app":
        assert response.status_code == 200
        assert b"SENTINEL-ADMIN-ACCESS-GRANTED" in response.data
    else:
        assert response.status_code == 403
        assert b"Access denied" in response.data


def test_admin_dashboard_marker(portal_client):
    client = portal_client["client"]
    _login(client, username="administrator", password="AdminLab#2026")
    response = client.get("/admin")
    assert response.status_code == 200
    assert b"SENTINEL-ADMIN-ACCESS-GRANTED" in response.data
    assert b"Employee directory" in response.data
    assert b"nashwan" in response.data


def test_profile_owner_and_idor_denial(portal_client):
    client = portal_client["client"]
    _login(client)
    own = client.get("/profile/1")
    assert own.status_code == 200
    assert b"SENTINEL-PROFILE-MARKER:NASHWAN-001" in own.data
    assert b"nashwan@example.test" in own.data

    other = client.get("/profile/2")
    if portal_client["name"] == "vulnerable_app":
        assert other.status_code == 200
        assert b"SENTINEL-PROFILE-MARKER:BISHU-002" in other.data
    else:
        assert other.status_code == 403

    missing = client.get("/profile/99")
    assert missing.status_code in (403, 404)
    if portal_client["name"] == "fixed_app":
        assert missing.status_code == 404


def test_admin_can_view_other_profile(portal_client):
    client = portal_client["client"]
    _login(client, username="administrator", password="AdminLab#2026")
    response = client.get("/profile/2")
    assert response.status_code == 200
    assert b"SENTINEL-PROFILE-MARKER:BISHU-002" in response.data


def test_search_safe_output_and_empty_state(portal_client):
    client = portal_client["client"]
    _login(client)
    empty = client.get("/search")
    assert empty.status_code == 200
    assert b"Start a search" in empty.data

    found = client.get("/search?q=nashwan")
    assert found.status_code == 200
    assert b"Showing results for:" in found.data
    assert b"nashwan" in found.data

    marker = "<script>alert(1)</script>"
    reflected = client.get("/search", query_string={"q": marker})
    assert reflected.status_code == 200
    assert b"Showing results for:" in reflected.data
    if portal_client["name"] == "vulnerable_app":
        # Learning V5 marks query as trusted HTML (educational only).
        assert b"<script>alert(1)</script>" in reflected.data
    else:
        assert b"<script>alert(1)</script>" not in reflected.data
        assert b"&lt;script&gt;alert(1)&lt;/script&gt;" in reflected.data


def test_logout_clears_session(portal_client):
    client = portal_client["client"]
    _login(client)
    dash = client.get("/dashboard")
    assert dash.status_code == 200
    payload = {}
    token = _extract_csrf(dash.data)
    if token:
        payload["csrf_token"] = token
    logout = client.post("/logout", data=payload, follow_redirects=False)
    assert logout.status_code in (302, 303)
    blocked = client.get("/dashboard", follow_redirects=False)
    assert blocked.status_code in (302, 303)
    assert "/login" in blocked.headers["Location"]
