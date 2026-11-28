"""SQLite data layer for the SENTINEL learning-edition employee portal.

Uses parameterized queries only. Restricted reset targets project databases.
"""

from __future__ import annotations

import re
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator, Mapping

from config import BASE_DIR, Config

# Stable laboratory identity markers (not passwords / secrets).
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
    """Allow portal package DBs, the active Config path, or explicit test paths."""
    path = _resolve_db_path(db_path)
    portal_root = Path(BASE_DIR).resolve()
    configured = Path(Config.DATABASE_PATH).resolve()

    # Active configured database (including pytest-monkeypatched temp paths).
    if path == configured:
        return path
    # Default location under this portal package.
    if path.parent == portal_root or portal_root in path.parents:
        return path
    # Explicit temporary/test databases when the caller passes db_path.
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
    """Open a connection, commit on success, rollback on error, always close."""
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
    """Create the users table if missing. Returns the database path."""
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
    """Drop and recreate users. Never touches assessment evidence databases."""
    path = assert_project_database(db_path)
    # Extra guard: never allow filenames associated with the console DB.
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


def _row_to_user(row: sqlite3.Row | None, *, include_password: bool = False) -> dict[str, Any] | None:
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
    """Look up a user by username using a parameterized query."""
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
    """Look up a user by id using a parameterized query."""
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
    """Return a public profile dict (never includes password). Raises NotFoundError."""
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


def insert_user(user: Mapping[str, Any], db_path: Path | None = None) -> int:
    """Insert a single user with validation. Password stored as provided (lab edition)."""
    user_id = validate_user_id(user.get("id"))
    username = validate_username(str(user.get("username", "")))
    password = validate_password_plaintext(str(user.get("password", "")))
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
