"""Scope, transport, session isolation, and classification tests."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest
import requests

from tests.portal_loader import ROOT, load_app_dir, purge_portal_modules


@pytest.fixture()
def tool(tmp_path, monkeypatch):
    app_dir = ROOT / "pentest_tool"
    load_app_dir(app_dir)
    monkeypatch.chdir(app_dir)

    import config as cfg
    import database as db

    db_path = tmp_path / "security_results.db"
    monkeypatch.setattr(cfg.Config, "DATABASE_PATH", db_path)
    monkeypatch.setattr(db.Config, "DATABASE_PATH", db_path)
    db.init_db(db_path)

    import services.scope as scope
    import services.http_client as http_client
    import services.evidence_service as evidence_service
    import services.validation_service as validation_service
    import services.result_model as result_model
    import services.assessment_service as assessment_service
    import services.target_probe as target_probe

    yield {
        "scope": scope,
        "http": http_client,
        "evidence": evidence_service,
        "validation": validation_service,
        "result_model": result_model,
        "assessment": assessment_service,
        "probe": target_probe,
        "cfg": cfg,
        "db": db,
    }
    purge_portal_modules()


def test_fixed_target_hard_coded(tool):
    assert tool["scope"].fixed_target_base() == "http://127.0.0.1:5000"
    assert tool["cfg"].Config.TARGET_BASE_URL == "http://127.0.0.1:5000"


def test_rejects_external_target_urls(tool):
    scope = tool["scope"]
    with pytest.raises(scope.ScopeViolation):
        scope.reject_external_target("http://evil.example/login")
    with pytest.raises(scope.ScopeViolation):
        scope.reject_external_target("http://127.0.0.1:8080")
    with pytest.raises(scope.ScopeViolation):
        scope.build_portal_url("https://example.com/login")
    # probe also rejects
    result = tool["probe"].probe_target("http://attacker.test")
    assert result["reachable"] is False
    assert result["error"] == "scope_violation"


def test_route_allowlist_enforced(tool):
    scope = tool["scope"]
    assert scope.is_allowlisted_path("/login")
    assert scope.is_allowlisted_path("/profile/2")
    assert not scope.is_allowlisted_path("/profile/abc")
    assert not scope.is_allowlisted_path("/admin/delete")
    with pytest.raises(scope.ScopeViolation):
        scope.build_portal_url("/not-a-real-route")


def test_redirect_validation_rejects_external(tool):
    scope = tool["scope"]
    ok = scope.validate_local_redirect(
        "http://127.0.0.1:5000/login", "/dashboard"
    )
    assert ok.startswith("http://127.0.0.1:5000/dashboard")
    with pytest.raises(scope.ScopeViolation):
        scope.validate_local_redirect(
            "http://127.0.0.1:5000/login", "http://evil.test/phish"
        )
    with pytest.raises(scope.ScopeViolation):
        scope.validate_local_redirect(
            "http://127.0.0.1:5000/login", "http://127.0.0.1:5001/health"
        )


def test_http_client_rejects_target_override(tool):
    response = tool["http"].get(
        "/health",
        target_override="http://evil.example",
    )
    assert response["ok"] is False
    assert response["error"] == "scope_violation"


def test_timeout_classified_inconclusive(tool):
    http = tool["http"]
    validation = tool["validation"]

    with patch.object(http.requests.Session, "request", side_effect=requests.Timeout):
        with http.portal_session() as portal:
            response = http.get("/health", portal=portal)
    assert response["ok"] is False
    assert response["error"] == "timeout"
    assert validation.is_transport_failure(response)
    assert (
        validation.classify_from_observations(
            transport_ok=False,
            vulnerable_condition=True,
            secure_condition=True,
        )
        == validation.STATUS_INCONCLUSIVE
    )


def test_connection_failure_inconclusive(tool):
    http = tool["http"]
    with patch.object(
        http.requests.Session,
        "request",
        side_effect=requests.ConnectionError("refused"),
    ):
        response = http.post("/login", data={"username": "x", "password": "y"})
    assert response["ok"] is False
    assert tool["validation"].is_transport_failure(response)


def test_session_isolation_separate_cookie_jars(tool):
    http = tool["http"]
    a = http.create_session()
    b = http.create_session()
    try:
        assert a.session is not b.session
        a.session.cookies.set("sentinel_a", "1", domain="127.0.0.1")
        assert b.session.cookies.get("sentinel_a") is None
    finally:
        a.close()
        b.close()


def test_request_budget_limits_per_session(tool):
    http = tool["http"]
    scope = tool["scope"]
    with http.portal_session(max_requests=1) as portal:
        with patch.object(
            portal.session,
            "request",
            return_value=_fake_response(200, "ok"),
        ):
            first = http.get("/health", portal=portal)
            assert first["ok"] is True
            second = http.get("/ready", portal=portal)
            assert second["ok"] is False
            assert second["error"] == "scope_violation"


def test_evidence_redacts_secrets(tool):
    cfg = tool["cfg"].Config
    evidence = tool["evidence"]
    dirty = (
        f"password={cfg.LAB_EMPLOYEE_PASS}; Cookie: session=abc; "
        f"Authorization: Bearer secret-token"
    )
    clean = evidence.sanitize_evidence(dirty)
    assert cfg.LAB_EMPLOYEE_PASS not in clean
    assert "Bearer secret-token" not in clean
    assert "session=abc" not in clean
    evidence.assert_no_secrets(clean)


def test_result_model_normalizes_and_persists(tool):
    model = tool["result_model"]
    db = tool["db"]
    run_id = db.create_assessment_run(
        "test-run-1",
        db.PHASE_BEFORE,
        "Version unverified",
        "http://127.0.0.1:5000",
    )
    result = model.TestResult(
        vulnerability_id="V1",
        vulnerability_name="SQL Query Safety",
        route="/login",
        http_method="POST",
        expected_behavior="secure",
        observed_behavior=f"saw {tool['cfg'].Config.LAB_EMPLOYEE_PASS}",
        result_status="NOT A REAL STATUS",
        evidence_excerpt=f"cookie={tool['cfg'].Config.LAB_ADMIN_PASS}",
        assessment_id=run_id,
        assessment_phase=db.PHASE_BEFORE,
    )
    assert result.result_status == tool["validation"].STATUS_INCONCLUSIVE
    assert tool["cfg"].Config.LAB_EMPLOYEE_PASS not in result.observed_behavior
    rid = db.insert_test_result(result.to_db_payload())
    assert rid >= 1
    stored = db.latest_result_for("V1")
    assert stored["result_status"] == "INCONCLUSIVE/ERROR"


def test_generic_http_200_is_not_a_finding(tool):
    validation = tool["validation"]
    # No marker-derived conditions → inconclusive even if transport succeeded
    status = validation.classify_from_observations(
        transport_ok=True,
        vulnerable_condition=None,
        secure_condition=None,
    )
    assert status == validation.STATUS_INCONCLUSIVE


def test_overlapping_run_all_blocked(tool, monkeypatch):
    assessment = tool["assessment"]
    # Simulate an active run
    monkeypatch.setattr(assessment, "_running", True)
    # Lock is free but _running flag / acquire path — force acquire failure
    held = assessment._lock.acquire(blocking=False)
    assert held is True
    try:
        outcome = assessment.run_all_modules()
        assert outcome["ok"] is False
        assert "already running" in outcome["error"].lower()
        single = assessment.run_module("V1")
        assert single["ok"] is False
    finally:
        assessment._lock.release()
        monkeypatch.setattr(assessment, "_running", False)


def test_dashboard_survives_probe_failure(tool, monkeypatch, tmp_path):
    import app as tool_app
    import routes.console as console_routes
    import config as cfg
    import database as db

    db_path = tmp_path / "ui_probe.db"
    monkeypatch.setattr(cfg.Config, "DATABASE_PATH", db_path)
    monkeypatch.setattr(db.Config, "DATABASE_PATH", db_path)
    monkeypatch.setattr(
        console_routes,
        "probe_target",
        lambda *a, **k: (_ for _ in ()).throw(RuntimeError("boom")),
    )
    application = tool_app.create_app()
    application.config["TESTING"] = True
    client = application.test_client()
    page = client.get("/")
    assert page.status_code == 200
    assert b"Overview" in page.data


def _fake_response(status: int, text: str):
    response = MagicMock()
    response.status_code = status
    response.is_redirect = False
    response.url = "http://127.0.0.1:5000/health"
    response.headers = {"Content-Type": "text/plain"}
    response.content = text.encode("utf-8")
    response.encoding = "utf-8"
    response.elapsed.total_seconds.return_value = 0.01
    return response
