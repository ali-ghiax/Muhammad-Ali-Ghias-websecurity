"""SQLite data layer for the SENTINEL secured employee portal.

Uses parameterized queries and Werkzeug password hashing.
"""

from __future__ import annotations

import re
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator, Mapping

from werkzeug.security import check_password_hash, generate_password_hash

from config import BASE_DIR, Config

PROFILE_MARKERS: dict[int, str] = {
    1: "SENTINEL-PROFILE-MARKER:NASHWAN-001",
    2: "SENTINEL-PROFILE-MARKER:BISHU-002",
    3: "SENTINEL-PROFILE-MARKER:ADMIN-003",
}

_USERNAME_RE = re.compile(r"^[A-Za-z0-9_.-]{2,64}$")
_EMAIL_RE = re.compile(r"^[^@\s]+@example\.(test|com)$")
_ROLE_VALUES = frozenset({"employee", "admin"})
_MAX_DISPLAY_NAME = 120
_MAX_PASSWORD = 128


class DatabaseError(Exception):
    """Base class for portal database errors."""


class ValidationError(DatabaseError):
    """Raised when caller input fails validation."""


class NotFoundError(DatabaseError):
    """Raised when a requested user/profile does not exist."""


class DuplicateUserError(DatabaseError):
    """Raised when a unique username or email already exists."""


class UnsafeDatabasePathError(DatabaseError):
    """Raised when a reset/init path is outside the project portal databases."""


def _resolve_db_path(db_path: Path | None = None) -> Path:
    return Path(db_path or Config.DATABASE_PATH).resolve()


def assert_project_database(db_path: Path | None = None) -> Path:
    path = _resolve_db_path(db_path)
    portal_root = Path(BASE_DIR).resolve()
    configured = Path(Config.DATABASE_PATH).resolve()

    if path == configured:
        return path
    if path.parent == portal_root or portal_root in path.parents:
        return path
    if db_path is not None and path.suffix.lower() in {".db", ".sqlite", ".sqlite3"}:
        return path
    raise UnsafeDatabasePathError(
        f"Refusing database path outside portal project: {path}"
    )


def get_connection(db_path: Path | None = None) -> sqlite3.Connection:
    path = assert_project_database(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(path), timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


@contextmanager
def db_session(db_path: Path | None = None) -> Iterator[sqlite3.Connection]:
    conn = get_connection(db_path)
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db(db_path: Path | None = None) -> Path:
    path = assert_project_database(db_path)
    with db_session(path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY,
                username TEXT NOT NULL UNIQUE,
                password TEXT NOT NULL,
                role TEXT NOT NULL,
                display_name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE
            )
            """
        )
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_users_username ON users(username)"
        )
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_users_role ON users(role)"
        )
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_users_email ON users(email)"
        )
    return path


def reset_db(db_path: Path | None = None) -> Path:
    path = assert_project_database(db_path)
    if path.name.lower() in {"security_results.db", "assessment.db"}:
        raise UnsafeDatabasePathError(
            "Refusing to reset assessment/evidence database from portal reset."
        )
    with db_session(path) as conn:
        conn.execute("DROP TABLE IF EXISTS users")
    return init_db(path)


def validate_username(username: str) -> str:
    if not isinstance(username, str):
        raise ValidationError("Username must be a string.")
    value = username.strip()
    if not value or not _USERNAME_RE.fullmatch(value):
        raise ValidationError(
            "Username must be 2–64 characters: letters, digits, _ . - only."
        )
    return value


def validate_user_id(user_id: Any) -> int:
    try:
        value = int(user_id)
    except (TypeError, ValueError) as exc:
        raise ValidationError("User id must be an integer.") from exc
    if value < 1:
        raise ValidationError("User id must be a positive integer.")
    return value


def validate_role(role: str) -> str:
    if not isinstance(role, str) or role.strip() not in _ROLE_VALUES:
        raise ValidationError("Role must be 'employee' or 'admin'.")
    return role.strip()


def validate_email(email: str) -> str:
    if not isinstance(email, str):
        raise ValidationError("Email must be a string.")
    value = email.strip().lower()
    if not _EMAIL_RE.fullmatch(value):
        raise ValidationError("Email must use a fictional @example.test or @example.com domain.")
    return value


def validate_display_name(display_name: str) -> str:
    if not isinstance(display_name, str):
        raise ValidationError("Display name must be a string.")
    value = display_name.strip()
    if not value or len(value) > _MAX_DISPLAY_NAME:
        raise ValidationError(
            f"Display name must be 1–{_MAX_DISPLAY_NAME} characters."
        )
    return value


def validate_password_plaintext(password: str) -> str:
    if not isinstance(password, str) or not password:
        raise ValidationError("Password is required.")
    if len(password) > _MAX_PASSWORD:
        raise ValidationError(f"Password must be at most {_MAX_PASSWORD} characters.")
    return password


def hash_password(password: str) -> str:
    return generate_password_hash(validate_password_plaintext(password))


def verify_password(password_hash: str, password: str) -> bool:
    if not password_hash or not isinstance(password, str):
        return False
    return check_password_hash(password_hash, password)


def _row_to_user(
    row: sqlite3.Row | None, *, include_password: bool = False
) -> dict[str, Any] | None:
    if row is None:
        return None
    data = {
        "id": int(row["id"]),
        "username": row["username"],
        "role": row["role"],
        "display_name": row["display_name"],
        "email": row["email"],
        "profile_marker": PROFILE_MARKERS.get(
            int(row["id"]), f"SENTINEL-PROFILE-MARKER:USER-{row['id']}"
        ),
    }
    if include_password:
        data["password"] = row["password"]
    return data


def get_user_by_username(
    username: str,
    db_path: Path | None = None,
    *,
    include_password: bool = False,
) -> dict[str, Any] | None:
    clean = validate_username(username)
    with db_session(db_path) as conn:
        row = conn.execute(
            """
            SELECT id, username, password, role, display_name, email
            FROM users
            WHERE username = ?
            """,
            (clean,),
        ).fetchone()
    return _row_to_user(row, include_password=include_password)


def get_user_by_id(
    user_id: Any,
    db_path: Path | None = None,
    *,
    include_password: bool = False,
) -> dict[str, Any] | None:
    clean_id = validate_user_id(user_id)
    with db_session(db_path) as conn:
        row = conn.execute(
            """
            SELECT id, username, password, role, display_name, email
            FROM users
            WHERE id = ?
            """,
            (clean_id,),
        ).fetchone()
    return _row_to_user(row, include_password=include_password)


def get_profile(user_id: Any, db_path: Path | None = None) -> dict[str, Any]:
    profile = get_user_by_id(user_id, db_path, include_password=False)
    if profile is None:
        raise NotFoundError(f"No profile found for id={user_id!r}.")
    return profile


def list_users(db_path: Path | None = None) -> list[dict[str, Any]]:
    with db_session(db_path) as conn:
        rows = conn.execute(
            """
            SELECT id, username, password, role, display_name, email
            FROM users
            ORDER BY id ASC
            """
        ).fetchall()
    return [_row_to_user(row, include_password=False) for row in rows]  # type: ignore[misc]


def count_users(db_path: Path | None = None) -> int:
    with db_session(db_path) as conn:
        return int(conn.execute("SELECT COUNT(*) AS c FROM users").fetchone()["c"])


def insert_user(
    user: Mapping[str, Any],
    db_path: Path | None = None,
    *,
    password_already_hashed: bool = False,
) -> int:
    """Insert a user. Plaintext passwords are hashed with Werkzeug by default."""
    user_id = validate_user_id(user.get("id"))
    username = validate_username(str(user.get("username", "")))
    raw_password = str(user.get("password", ""))
    password = (
        raw_password
        if password_already_hashed
        else hash_password(raw_password)
    )
    role = validate_role(str(user.get("role", "")))
    display_name = validate_display_name(str(user.get("display_name", "")))
    email = validate_email(str(user.get("email", "")))

    try:
        with db_session(db_path) as conn:
            conn.execute(
                """
                INSERT INTO users (id, username, password, role, display_name, email)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (user_id, username, password, role, display_name, email),
            )
    except sqlite3.IntegrityError as exc:
        raise DuplicateUserError(
            f"Duplicate username or email for user '{username}'."
        ) from exc
    return user_id
