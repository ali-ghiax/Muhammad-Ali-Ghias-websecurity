"""Foundation smoke tests for SENTINEL architecture stage."""

from __future__ import annotations

from pathlib import Path

import pytest

from tests.portal_loader import ROOT, load_app_dir, purge_portal_modules


@pytest.fixture()
def learning_client(tmp_path, monkeypatch):
    app_dir = ROOT / "vulnerable_app"
    load_app_dir(app_dir)
    monkeypatch.chdir(app_dir)

    import config as vuln_config
    import database as vuln_db
    import app as vuln_app

    db_path = tmp_path / "learning_users.db"
    monkeypatch.setattr(vuln_config.Config, "DATABASE_PATH", db_path)
    monkeypatch.setattr(vuln_db.Config, "DATABASE_PATH", db_path)

    application = vuln_app.create_app()
    application.config["TESTING"] = True
    with application.test_client() as client:
        yield client

    purge_portal_modules()


@pytest.fixture()
def secured_client(tmp_path, monkeypatch):
    app_dir = ROOT / "fixed_app"
    load_app_dir(app_dir)
    monkeypatch.chdir(app_dir)

    import config as fixed_config
    import database as fixed_db
    import app as fixed_app

    db_path = tmp_path / "secured_users.db"
    monkeypatch.setattr(fixed_config.Config, "DATABASE_PATH", db_path)
    monkeypatch.setattr(fixed_db.Config, "DATABASE_PATH", db_path)

    application = fixed_app.create_app()
    application.config["TESTING"] = True
    with application.test_client() as client:
        yield client

    purge_portal_modules()


@pytest.fixture()
def console_client(tmp_path, monkeypatch):
    app_dir = ROOT / "pentest_tool"
    load_app_dir(app_dir)
    monkeypatch.chdir(app_dir)

    import config as tool_config
    import database as tool_db
    import app as tool_app

    db_path = tmp_path / "security_results.db"
    monkeypatch.setattr(tool_config.Config, "DATABASE_PATH", db_path)
    monkeypatch.setattr(tool_db.Config, "DATABASE_PATH", db_path)

    application = tool_app.create_app()
    application.config["TESTING"] = True
    with application.test_client() as client:
        yield client

    purge_portal_modules()


def test_learning_health(learning_client):
    response = learning_client.get("/health")
    assert response.status_code == 200
    data = response.get_json()
    assert data["status"] == "ok"
    assert data["service"] == "vulnerable_app"
    assert data["debug"] is False
    assert "learning" in data["version_marker"]


def test_learning_ready_and_home(learning_client):
    ready = learning_client.get("/ready")
    assert ready.status_code == 200
    assert ready.get_json()["users_table"] is True

    home = learning_client.get("/", follow_redirects=False)
    assert home.status_code in (302, 303)
    assert "/login" in home.headers["Location"]

    login = learning_client.get("/login")
    assert login.status_code == 200
    assert b"Learning Edition" in login.data


def test_learning_error_handlers(learning_client):
    missing = learning_client.get("/does-not-exist")
    assert missing.status_code == 404
    assert b"Not Found" in missing.data


def test_secured_health(secured_client):
    response = secured_client.get("/health")
    assert response.status_code == 200
    data = response.get_json()
    assert data["service"] == "fixed_app"
    assert "secured" in data["version_marker"]
    assert data["debug"] is False


def test_console_health_and_home(console_client):
    health = console_client.get("/health")
    assert health.status_code == 200
    data = health.get_json()
    assert data["service"] == "pentest_tool"
    assert data["target"] == "http://127.0.0.1:5000"
    assert data["debug"] is False

    ready = console_client.get("/ready")
    assert ready.status_code == 200
    assert ready.get_json()["table_count"] >= 5

    home = console_client.get("/")
    assert home.status_code == 200
    assert b"Overview" in home.data
    assert b"127.0.0.1:5000" in home.data


def test_session_cookie_names_are_distinct():
    load_app_dir(ROOT / "vulnerable_app")
    import config as c1

    name1 = c1.Config.SESSION_COOKIE_NAME
    purge_portal_modules()

    load_app_dir(ROOT / "fixed_app")
    import config as c2

    name2 = c2.Config.SESSION_COOKIE_NAME
    purge_portal_modules()

    load_app_dir(ROOT / "pentest_tool")
    import config as c3

    name3 = c3.Config.SESSION_COOKIE_NAME
    purge_portal_modules()

    assert len({name1, name2, name3}) == 3
