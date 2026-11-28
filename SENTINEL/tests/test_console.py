"""SENTINEL Security Assurance dashboard tests."""

from __future__ import annotations

import pytest

from tests.portal_loader import ROOT, load_app_dir, purge_portal_modules


@pytest.fixture()
def console(tmp_path, monkeypatch):
    app_dir = ROOT / "pentest_tool"
    load_app_dir(app_dir)
    monkeypatch.chdir(app_dir)

    import config as cfg
    import database as db
    import app as tool_app

    db_path = tmp_path / "security_results.db"
    monkeypatch.setattr(cfg.Config, "DATABASE_PATH", db_path)
    monkeypatch.setattr(db.Config, "DATABASE_PATH", db_path)

    application = tool_app.create_app()
    application.config["TESTING"] = True
    with application.test_client() as client:
        yield {"client": client, "db": db, "cfg": cfg, "app": application}
    purge_portal_modules()


NAV_PATHS = [
    "/",
    "/modules",
    "/history",
    "/comparison",
    "/evidence",
    "/reports",
    "/settings",
]


def test_all_nav_pages_render(console):
    client = console["client"]
    for path in NAV_PATHS:
        response = client.get(path)
        assert response.status_code == 200, path


def test_empty_overview_has_no_fabricated_counts(console):
    page = console["client"].get("/")
    assert page.status_code == 200
    assert b"No assessments yet" in page.data or b"No activity yet" in page.data
    assert b"Total test modules" in page.data
    # Five modules advertised, zero completed implied by empty chart/activity
    assert b">5<" in page.data or b"5</div>" in page.data


def test_module_cards_present(console):
    page = console["client"].get("/modules")
    assert page.status_code == 200
    for vid in (b"V1", b"V2", b"V3", b"V4", b"V5"):
        assert vid in page.data
    assert b"Run All Tests" in page.data
    assert b"Run Test" in page.data
    assert b"http://127.0.0.1:5000" in page.data


def test_phase_selector_persists(console):
    client = console["client"]
    response = client.post(
        "/settings/phase",
        data={"assessment_phase": "after_remediation"},
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert console["db"].get_assessment_phase() == "after_remediation"
    settings = client.get("/settings")
    assert b"after_remediation" in settings.data


def test_offline_module_run_stores_inconclusive(console, monkeypatch):
    import services.assessment_service as svc
    import services.target_probe as probe

    monkeypatch.setattr(
        probe,
        "probe_target",
        lambda: {
            "reachable": False,
            "version_identity": "Version unverified",
            "message": "Portal unreachable",
        },
    )
    monkeypatch.setattr(svc, "probe_target", probe.probe_target)

    outcome = svc.run_module("V1")
    assert outcome["ok"] is True
    assert outcome["result"]["result_status"] == "INCONCLUSIVE/ERROR"
    assert outcome.get("ui_state") == "unavailable_target"

    stats = console["db"].dashboard_stats()
    assert stats["total_results"] == 1
    assert stats["inconclusive_results"] == 1

    history = console["client"].get("/history")
    assert b"INCONCLUSIVE/ERROR" in history.data
    assert b"V1" in history.data


def test_target_readonly_on_settings(console):
    page = console["client"].get("/settings")
    assert b"http://127.0.0.1:5000" in page.data
    assert b"Assessment phase" in page.data


def test_module_dashboard_controls_and_options(console):
    modules = console["client"].get("/modules")
    assert modules.status_code == 200
    for control in (b"run-v1", b"run-v2", b"run-v3", b"run-v4", b"run-v5"):
        assert control in modules.data

    v1 = console["client"].get("/modules/V1")
    assert v1.status_code == 200
    assert b'id="run-v1"' in v1.data
    assert b"fixture_username" in v1.data
    assert b"Organizer-approved fixture" in v1.data

    v5 = console["client"].get("/modules/V5")
    assert v5.status_code == 200
    assert b'id="run-v5"' in v5.data
    assert b"manual_confirmation" in v5.data
    assert b"Manual browser verification" in v5.data


def test_module_run_accepts_v5_manual_field(console, monkeypatch):
    import routes.console as console_routes

    captured = {}

    def fake_run(module_id, options=None):
        captured["options"] = options or {}
        return {
            "ok": True,
            "result_id": 1,
            "ui_state": "success",
            "result": {
                "vulnerability_id": module_id,
                "result_status": "NOT VULNERABLE",
                "manual_confirmation": (options or {}).get("manual_confirmation"),
            },
        }

    monkeypatch.setattr(console_routes, "run_module", fake_run)
    response = console["client"].post(
        "/modules/V5/run",
        data={"manual_confirmation": "escaped_in_browser"},
        headers={"X-Requested-With": "fetch"},
    )
    assert response.status_code == 200
    assert captured["options"]["manual_confirmation"] == "escaped_in_browser"
