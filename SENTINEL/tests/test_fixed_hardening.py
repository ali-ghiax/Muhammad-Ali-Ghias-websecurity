"""Secured-edition hardening checks (CSRF, headers, session, escaping)."""

from __future__ import annotations

import re

import pytest

from tests.portal_loader import ROOT, load_app_dir, purge_portal_modules

_CSRF_RE = re.compile(
    r'name=["\']csrf_token["\'][^>]*value=["\']([^"\']+)["\']',
    re.IGNORECASE,
)


@pytest.fixture()
def fixed(tmp_path, monkeypatch):
    app_dir = ROOT / "fixed_app"
    load_app_dir(app_dir)
    monkeypatch.chdir(app_dir)

    import config as cfg
    import database as db
    import seed as seed_mod
    import app as portal_app

    db_path = tmp_path / "fixed_hardening.db"
    monkeypatch.setattr(cfg.Config, "DATABASE_PATH", db_path)
    monkeypatch.setattr(db.Config, "DATABASE_PATH", db_path)
    seed_mod.seed_users(db_path, reset=True)

    application = portal_app.create_app()
    application.config["TESTING"] = True
    with application.test_client() as client:
        yield {"client": client, "app": application, "cfg": cfg}
    purge_portal_modules()


def _csrf(html: bytes) -> str:
    match = _CSRF_RE.search(html.decode())
    assert match, "csrf_token missing from secured form"
    return match.group(1)


def _login(client, username="nashwan", password="GhiasLab#2026"):
    page = client.get("/login")
    token = _csrf(page.data)
    return client.post(
        "/login",
        data={"username": username, "password": password, "csrf_token": token},
        follow_redirects=False,
    )


def test_csrf_rejects_login_without_token(fixed):
    response = fixed["client"].post(
        "/login",
        data={"username": "nashwan", "password": "GhiasLab#2026"},
        follow_redirects=False,
    )
    assert response.status_code == 400
    dash = fixed["client"].get("/dashboard", follow_redirects=False)
    assert dash.status_code in (302, 303)


def test_csrf_rejects_forged_token(fixed):
    fixed["client"].get("/login")
    response = fixed["client"].post(
        "/login",
        data={
            "username": "nashwan",
            "password": "GhiasLab#2026",
            "csrf_token": "not-a-real-token",
        },
    )
    assert response.status_code == 400


def test_security_headers_present(fixed):
    response = fixed["client"].get("/login")
    assert response.headers.get("X-Content-Type-Options") == "nosniff"
    assert response.headers.get("X-Frame-Options") == "DENY"
    assert "same-origin" in (response.headers.get("Referrer-Policy") or "")
    csp = response.headers.get("Content-Security-Policy", "")
    assert "default-src 'self'" in csp
    assert "frame-ancestors 'none'" in csp


def test_debug_disabled_and_env_secret(fixed):
    assert fixed["cfg"].Config.DEBUG is False
    assert fixed["app"].config["DEBUG"] is False
    assert fixed["cfg"].Config.SESSION_COOKIE_HTTPONLY is True
    assert fixed["cfg"].Config.SESSION_COOKIE_SAMESITE == "Lax"
    assert fixed["cfg"].Config.SECRET_KEY


def test_client_role_query_ignored(fixed):
    _login(fixed["client"])
    response = fixed["client"].get("/admin?role=admin")
    assert response.status_code == 403
    assert b"SENTINEL-ADMIN-ACCESS-GRANTED" not in response.data


def test_parameterized_login_still_works(fixed):
    response = _login(fixed["client"])
    assert response.status_code in (302, 303)
    dash = fixed["client"].get("/dashboard")
    assert b"SENTINEL-AUTHENTICATED-USER" in dash.data


def test_jinja_autoescape_enabled(fixed):
    assert fixed["app"].jinja_env.autoescape is True or callable(
        fixed["app"].jinja_env.autoescape
    )
