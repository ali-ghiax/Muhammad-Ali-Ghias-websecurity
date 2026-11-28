"""Registry and route-structure tests for educational lab cases."""

from __future__ import annotations

import pytest

from tests.portal_loader import ROOT, load_app_dir, purge_portal_modules

REQUIRED_FIELDS = {
    "case_id",
    "case_title",
    "associated_route",
    "http_method",
    "educational_objective",
    "expected_secure_behavior",
    "relevant_source_file",
    "manual_verification_instructions",
    "remediation_status",
    "evidence_reference",
}

EXPECTED_ROUTES = {
    "/",
    "/login",
    "/quick-login",
    "/dashboard",
    "/admin",
    "/profile/<int:profile_id>",
    "/search",
    "/logout",
    "/lab-cases",
    "/health",
}


@pytest.fixture(params=["vulnerable_app", "fixed_app"])
def portal_app(request, tmp_path, monkeypatch):
    app_dir = ROOT / request.param
    load_app_dir(app_dir)
    monkeypatch.chdir(app_dir)

    import config as cfg
    import database as db
    import seed as seed_mod
    import app as portal_app
    import lab.registry as registry

    db_path = tmp_path / f"{request.param}_lab.db"
    monkeypatch.setattr(cfg.Config, "DATABASE_PATH", db_path)
    monkeypatch.setattr(db.Config, "DATABASE_PATH", db_path)
    seed_mod.seed_users(db_path, reset=True)

    application = portal_app.create_app()
    application.config["TESTING"] = True
    yield {
        "name": request.param,
        "app": application,
        "client": application.test_client(),
        "registry": registry,
    }
    purge_portal_modules()


def test_registry_has_five_complete_cases(portal_app):
    cases = portal_app["registry"].list_cases()
    assert [c["case_id"] for c in cases] == ["V1", "V2", "V3", "V4", "V5"]
    for case in cases:
        assert REQUIRED_FIELDS.issubset(case.keys())
        assert case["associated_route"]
        assert case["http_method"]
        assert case["evidence_reference"]


def test_v1_and_v2_use_independent_routes(portal_app):
    cases = {c["case_id"]: c for c in portal_app["registry"].list_cases()}
    assert cases["V1"]["associated_route"] == "/login"
    assert cases["V2"]["associated_route"] == "/quick-login"
    assert cases["V1"]["associated_route"] != cases["V2"]["associated_route"]


def test_route_structure_preserved(portal_app):
    rules = {rule.rule for rule in portal_app["app"].url_map.iter_rules()}
    missing = EXPECTED_ROUTES - rules
    assert not missing, f"Missing routes: {missing}"


def test_lab_cases_pages_render(portal_app):
    client = portal_app["client"]
    listing = client.get("/lab-cases")
    assert listing.status_code == 200
    assert b"V1" in listing.data
    assert b"SQL query safety" in listing.data

    detail = client.get("/lab-cases/V3")
    assert detail.status_code == 200
    assert b"Role authorization" in detail.data
    assert b"/admin" in detail.data


def test_learning_edition_shows_warning_banner():
    load_app_dir(ROOT / "vulnerable_app")
    import app as vuln_app

    application = vuln_app.create_app()
    application.config["TESTING"] = True
    client = application.test_client()
    page = client.get("/login")
    assert page.status_code == 200
    assert b"AUTHORIZED LABORATORY ONLY" in page.data
    assert b"never" in page.data.lower()
    purge_portal_modules()


def test_secured_edition_omits_learning_warning():
    load_app_dir(ROOT / "fixed_app")
    import app as fixed_app

    application = fixed_app.create_app()
    application.config["TESTING"] = True
    client = application.test_client()
    page = client.get("/login")
    assert page.status_code == 200
    assert b"AUTHORIZED LABORATORY ONLY" not in page.data
    purge_portal_modules()


def test_login_and_quick_login_remain_independent_endpoints(portal_app):
    client = portal_app["client"]
    login_page = client.get("/login")
    quick_page = client.get("/quick-login")
    assert login_page.status_code == 200
    assert quick_page.status_code == 200
    assert b'action="/login"' in login_page.data or b"/login" in login_page.data
    assert b"/quick-login" in quick_page.data
