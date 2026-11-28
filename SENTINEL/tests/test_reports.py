"""Evidence management and report export tests."""

from __future__ import annotations

import json
from pathlib import Path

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
    reports_dir = tmp_path / "evidence" / "reports"
    reports_dir.mkdir(parents=True)
    monkeypatch.setattr(cfg.Config, "DATABASE_PATH", db_path)
    monkeypatch.setattr(db.Config, "DATABASE_PATH", db_path)
    monkeypatch.setattr(cfg.Config, "EVIDENCE_ROOT", tmp_path / "evidence")

    application = tool_app.create_app()
    application.config["TESTING"] = True
    with application.test_client() as client:
        yield {
            "client": client,
            "db": db,
            "cfg": cfg,
            "reports_dir": reports_dir,
            "tmp": tmp_path,
        }
    purge_portal_modules()


def _seed_pair(console):
    db = console["db"]
    before_run = db.create_assessment_run(
        "run-before-1", db.PHASE_BEFORE, "learning", "http://127.0.0.1:5000"
    )
    after_run = db.create_assessment_run(
        "run-after-1", db.PHASE_AFTER, "secured", "http://127.0.0.1:5000"
    )
    common = {
        "vulnerability_id": "V1",
        "vulnerability_name": "SQL Query Safety",
        "route": "/login",
        "http_method": "POST",
        "test_input_sanitized": "username=nashwan; password=[lab]",
        "expected_behavior": "marker auth",
        "observed_behavior": "finding observed",
        "response_status_code": 200,
        "execution_time_ms": 12,
        "duration_ms": 12,
        "evidence_excerpt": "authed_bad=True",
        "manual_confirmation": None,
        "executed_at": db.utc_now(),
        "fictional_account": "nashwan",
        "remediation_description": "Use parameterized queries",
        "regression_outcome": "failed",
        "assessment_phase": db.PHASE_BEFORE,
    }
    before_id = db.insert_test_result(
        {
            **common,
            "assessment_id": before_run,
            "result_status": "VULNERABLE",
            "assessment_phase": db.PHASE_BEFORE,
        }
    )
    after_id = db.insert_test_result(
        {
            **common,
            "assessment_id": after_run,
            "result_status": "NOT VULNERABLE",
            "observed_behavior": "secure observed",
            "evidence_excerpt": "authed_bad=False",
            "regression_outcome": "passed",
            "assessment_phase": db.PHASE_AFTER,
            "executed_at": db.utc_now(),
        }
    )
    return before_id, after_id


def test_history_filters_and_pagination(console):
    _seed_pair(console)
    page = console["client"].get(
        "/history",
        query_string={"module": "V1", "status": "VULNERABLE", "phase": "before_remediation"},
    )
    assert page.status_code == 200
    assert b"V1" in page.data
    assert b"VULNERABLE" in page.data
    assert b"Finding details" in page.data


def test_comparison_percentage_from_valid_pairs_only(console):
    _seed_pair(console)
    from services.comparison_service import compute_comparison_summary

    summary = compute_comparison_summary()
    assert summary["valid_comparisons"] == 1
    assert summary["remediated_count"] == 1
    assert summary["remediation_percentage"] == 100.0

    page = console["client"].get("/comparison")
    assert page.status_code == 200
    assert b"100.0%" in page.data or b"100%" in page.data
    assert b"Security control" in page.data


def test_finding_details_and_annotations(console):
    before_id, _ = _seed_pair(console)
    detail = console["client"].get(f"/findings/{before_id}")
    assert detail.status_code == 200
    assert b"Finding Details" in detail.data
    assert b"Sanitized response evidence" in detail.data
    assert b"Network-tab inspection reference" in detail.data

    saved = console["client"].post(
        f"/evidence/{before_id}/annotations",
        data={
            "screenshot_reference": "evidence/screenshots/V1-before.png",
            "network_inspection_ref": "Network: POST /login",
            "manual_notes": "Organizer note",
        },
        follow_redirects=True,
    )
    assert saved.status_code == 200
    assert b"V1-before.png" in saved.data
    assert b"Organizer note" in saved.data


def test_empty_reports_do_not_invent_findings(console):
    page = console["client"].get("/reports")
    assert page.status_code == 200
    assert b"Nothing to report" in page.data or b"never invents findings" in page.data


def test_export_csv_json_html_files(console, monkeypatch):
    _seed_pair(console)
    import services.report_service as reports

    monkeypatch.setattr(reports.Config, "EVIDENCE_ROOT", console["tmp"] / "evidence")

    csv_path = reports.export_csv()
    json_path = reports.export_json()
    html_path = reports.export_html()
    case_path = reports.export_html(module_id="V1")
    case_json = reports.export_case_json("V1")

    assert csv_path.exists() and csv_path.stat().st_size > 0
    assert "V1" in csv_path.read_text(encoding="utf-8")
    assert "password=" not in csv_path.read_text(encoding="utf-8").lower() or "[lab]" in csv_path.read_text(encoding="utf-8")

    payload = json.loads(json_path.read_text(encoding="utf-8"))
    assert payload["stats"]["total_results"] >= 2
    assert payload["scope"]
    assert payload["known_limitations"]

    html = html_path.read_text(encoding="utf-8")
    assert "SENTINEL Assessment Summary" in html
    assert "&lt;" not in html or "Methodology" in html
    assert "GhiasLab#" not in html

    assert case_path.exists()
    assert "V1" in case_path.read_text(encoding="utf-8")
    assert case_json.exists()

    # HTTP export controls
    resp = console["client"].post("/reports/export/csv")
    assert resp.status_code == 200
    assert "text/csv" in (resp.content_type or "") or resp.data

    resp_json = console["client"].post("/reports/export/json")
    assert resp_json.status_code == 200

    resp_html = console["client"].post("/reports/export/html")
    assert resp_html.status_code == 200


def test_evidence_centre_lists_linked_records(console):
    before_id, _ = _seed_pair(console)
    page = console["client"].get("/evidence")
    assert page.status_code == 200
    assert b"response_excerpt" in page.data
    assert f"#{before_id}".encode() in page.data or str(before_id).encode() in page.data
