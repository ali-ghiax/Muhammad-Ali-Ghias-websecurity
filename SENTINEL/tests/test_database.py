"""Database layer tests for learning and secured employee portals."""

from __future__ import annotations

from pathlib import Path

import pytest
from werkzeug.security import check_password_hash

from tests.portal_loader import ROOT, load_app_dir, purge_portal_modules


def _load_portal(portal: str):
    """Import a portal's database/seed modules in isolation."""
    app_dir = ROOT / portal
    load_app_dir(app_dir)
    import database as db
    import seed as seed_mod

    return app_dir, db, seed_mod


def _unload_portal(app_dir: Path) -> None:  # noqa: ARG001
    purge_portal_modules()


@pytest.fixture(params=["vulnerable_app", "fixed_app"])
def portal(request, tmp_path):
    app_dir, db, seed_mod = _load_portal(request.param)
    db_path = tmp_path / f"{request.param}_users.db"
    yield {
        "name": request.param,
        "app_dir": app_dir,
        "db": db,
        "seed": seed_mod,
        "db_path": db_path,
    }
    _unload_portal(app_dir)


def test_init_creates_users_table(portal):
    db = portal["db"]
    path = db.init_db(portal["db_path"])
    assert path.exists()
    assert db.count_users(portal["db_path"]) == 0


def test_repeatable_seed_creates_three_accounts(portal):
    seed = portal["seed"]
    db = portal["db"]
    db_path = portal["db_path"]

    first = seed.seed_users(db_path, reset=True)
    second = seed.seed_users(db_path, reset=True)
    assert first == 3
    assert second == 3
    assert db.count_users(db_path) == 3

    users = db.list_users(db_path)
    assert [u["username"] for u in users] == ["nashwan", "Bishu", "administrator"]
    assert [u["role"] for u in users] == ["employee", "employee", "admin"]
    assert users[0]["display_name"] == "Nashwan Abbas"
    assert users[1]["email"] == "bishun@example.test"
    assert users[2]["email"] == "ghias@example.com"


def test_seed_is_idempotent_without_reset(portal):
    seed = portal["seed"]
    db = portal["db"]
    db_path = portal["db_path"]

    seed.seed_users(db_path, reset=True)
    again = seed.seed_users(db_path, reset=False)
    assert again == 3
    assert db.count_users(db_path) == 3


def test_account_lookup_by_username_and_id(portal):
    seed = portal["seed"]
    db = portal["db"]
    db_path = portal["db_path"]
    seed.seed_users(db_path, reset=True)

    by_name = db.get_user_by_username("nashwan", db_path)
    assert by_name is not None
    assert by_name["id"] == 1
    assert by_name["profile_marker"] == db.PROFILE_MARKERS[1]
    assert "password" not in by_name

    by_id = db.get_user_by_id(2, db_path)
    assert by_id["username"] == "Bishu"
    assert by_id["profile_marker"] == db.PROFILE_MARKERS[2]

    profile = db.get_profile(3, db_path)
    assert profile["username"] == "administrator"
    assert profile["role"] == "admin"
    assert profile["profile_marker"] == db.PROFILE_MARKERS[3]
    assert "password" not in profile


def test_invalid_ids_and_usernames(portal):
    seed = portal["seed"]
    db = portal["db"]
    db_path = portal["db_path"]
    seed.seed_users(db_path, reset=True)

    assert db.get_user_by_id(999, db_path) is None
    with pytest.raises(db.ValidationError):
        db.get_user_by_id(0, db_path)
    with pytest.raises(db.ValidationError):
        db.get_user_by_id("abc", db_path)
    with pytest.raises(db.NotFoundError):
        db.get_profile(42, db_path)
    with pytest.raises(db.ValidationError):
        db.get_user_by_username("", db_path)
    with pytest.raises(db.ValidationError):
        db.get_user_by_username("bad user!", db_path)


def test_duplicate_username_rejected(portal):
    seed = portal["seed"]
    db = portal["db"]
    db_path = portal["db_path"]
    seed.seed_users(db_path, reset=True)

    with pytest.raises(db.DuplicateUserError):
        db.insert_user(
            {
                "id": 99,
                "username": "nashwan",
                "password": "AnotherLab#2026",
                "role": "employee",
                "display_name": "Duplicate Person",
                "email": "duplicate@example.test",
            },
            db_path,
        )


def test_duplicate_email_rejected(portal):
    seed = portal["seed"]
    db = portal["db"]
    db_path = portal["db_path"]
    seed.seed_users(db_path, reset=True)

    with pytest.raises(db.DuplicateUserError):
        db.insert_user(
            {
                "id": 98,
                "username": "otheruser",
                "password": "OtherLab#2026",
                "role": "employee",
                "display_name": "Other Person",
                "email": "nashwan@example.test",
            },
            db_path,
        )


def test_connection_cleanup(portal):
    db = portal["db"]
    db_path = portal["db_path"]
    db.init_db(db_path)
    with db.db_session(db_path) as conn:
        conn.execute("SELECT 1")
    # Connection should be closed; using it again must fail.
    with pytest.raises(Exception):
        conn.execute("SELECT 1")


def test_unsafe_assessment_db_reset_blocked(portal, tmp_path):
    db = portal["db"]
    evidence = tmp_path / "security_results.db"
    evidence.write_text("", encoding="utf-8")
    with pytest.raises(db.UnsafeDatabasePathError):
        db.reset_db(evidence)


def test_secured_passwords_are_hashed_learning_are_plaintext(tmp_path):
    v_dir, v_db, v_seed = _load_portal("vulnerable_app")
    v_db_path = tmp_path / "learning.db"
    v_seed.seed_users(v_db_path, reset=True)
    row = v_db.get_user_by_username("nashwan", v_db_path, include_password=True)
    assert row["password"] == "GhiasLab#2026"
    _unload_portal(v_dir)

    f_dir, f_db, f_seed = _load_portal("fixed_app")
    f_db_path = tmp_path / "secured.db"
    f_seed.seed_users(f_db_path, reset=True)
    row = f_db.get_user_by_username("nashwan", f_db_path, include_password=True)
    assert row["password"] != "GhiasLab#2026"
    assert check_password_hash(row["password"], "GhiasLab#2026")
    assert f_db.verify_password(row["password"], "GhiasLab#2026")
    assert not f_db.verify_password(row["password"], "wrong")
    _unload_portal(f_dir)


def test_separate_database_files_configured():
    v_dir, v_db, _ = _load_portal("vulnerable_app")
    v_path = Path(v_db.Config.DATABASE_PATH).resolve()
    _unload_portal(v_dir)

    f_dir, f_db, _ = _load_portal("fixed_app")
    f_path = Path(f_db.Config.DATABASE_PATH).resolve()
    _unload_portal(f_dir)

    assert v_path != f_path
    assert v_path.name == "users.db"
    assert f_path.name == "users.db"
    assert "vulnerable_app" in str(v_path)
    assert "fixed_app" in str(f_path)
