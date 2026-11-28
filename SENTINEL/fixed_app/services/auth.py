"""Authentication and authorization helpers for the secured portal.

/login and /quick-login remain independent routes sharing secure verification.
Authorization decisions always reload identity and role from the database —
never from client-supplied role values.
"""

from __future__ import annotations

import logging
from functools import wraps
from typing import Any, Callable

from flask import abort, redirect, session, url_for

from database import (
    ValidationError,
    get_user_by_id,
    get_user_by_username,
    verify_password,
)

AUTH_MARKER = "SENTINEL-AUTHENTICATED-USER"
ADMIN_MARKER = "SENTINEL-ADMIN-ACCESS-GRANTED"

logger = logging.getLogger("sentinel.fixed_app.auth")


def clear_session() -> None:
    """Remove all session data (logout / failed identity recovery)."""
    session.clear()
    session.modified = True


def establish_session(user: dict[str, Any]) -> None:
    """Create a fresh authenticated session after successful credential checks.

    Only the server-validated user id is authoritative for later authorization.
    Display fields are cached for UI convenience; role checks re-read the DB.
    """
    clear_session()
    session["user_id"] = int(user["id"])
    session["username"] = user["username"]
    session["display_name"] = user["display_name"]
    session["email"] = user["email"]
    session["auth_marker"] = AUTH_MARKER
    session.permanent = True
    session.modified = True


def current_user() -> dict[str, Any] | None:
    """Load the authenticated user from trusted database records."""
    user_id = session.get("user_id")
    if not user_id:
        return None
    user = get_user_by_id(user_id, include_password=False)
    if user is None:
        clear_session()
        return None
    return user


def is_authenticated() -> bool:
    return current_user() is not None


def _secure_credentials(username: str, password: str) -> dict[str, Any] | None:
    """Shared verifier: parameterized username lookup + Werkzeug hash check."""
    if not username or not password:
        return None
    try:
        user = get_user_by_username(username.strip(), include_password=True)
    except ValidationError:
        return None
    if user is None:
        return None
    if not verify_password(user["password"], password):
        return None
    # Never return password material to callers.
    return {k: v for k, v in user.items() if k != "password"}


def authenticate_standard_login(username: str, password: str) -> dict[str, Any] | None:
    """V1 route helper — /login only."""
    return _secure_credentials(username, password)


def authenticate_quick_login(username: str, password: str) -> dict[str, Any] | None:
    """V2 route helper — /quick-login only (same rules, separate entry point)."""
    return _secure_credentials(username, password)


def login_with_credentials(username: str, password: str) -> dict[str, Any] | None:
    return _secure_credentials(username, password)


def login_required(view: Callable):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not is_authenticated():
            return redirect(url_for("auth.login"))
        return view(*args, **kwargs)

    return wrapped


def admin_required(view: Callable):
    """Administrator-only access based on DB role (ignores client role hints)."""

    @wraps(view)
    def wrapped(*args, **kwargs):
        user = current_user()
        if user is None:
            return redirect(url_for("auth.login"))
        # Authoritative role comes from the database record loaded by current_user().
        if user.get("role") != "admin":
            abort(403)
        return view(*args, **kwargs)

    return wrapped


def can_view_profile(viewer: dict[str, Any], profile_id: int) -> bool:
    """Object-level authorization: owner or genuine administrator."""
    if viewer.get("role") == "admin":
        return True
    return int(viewer["id"]) == int(profile_id)


def log_auth_event(event: str) -> None:
    """Structured auth logging without credentials or tokens."""
    logger.info("auth_event=%s", event)
