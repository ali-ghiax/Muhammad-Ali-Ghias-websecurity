"""Authentication helpers for the learning-edition portal.

/login and /quick-login remain independent entry points (V1 vs V2).
"""

from __future__ import annotations

from functools import wraps
from typing import Any, Callable

from flask import abort, redirect, session, url_for

from database import ValidationError, get_user_by_id, get_user_by_username
from lab import integrations as lab_integrations

AUTH_MARKER = "SENTINEL-AUTHENTICATED-USER"
ADMIN_MARKER = "SENTINEL-ADMIN-ACCESS-GRANTED"


def clear_session() -> None:
    for key in list(session.keys()):
        session.pop(key, None)


def establish_session(user: dict[str, Any]) -> None:
    clear_session()
    session.clear()
    session["user_id"] = int(user["id"])
    session["username"] = user["username"]
    session["role"] = user["role"]
    session["display_name"] = user["display_name"]
    session["email"] = user["email"]
    session["auth_marker"] = AUTH_MARKER
    session.permanent = True
    session.modified = True


def current_user() -> dict[str, Any] | None:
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


def _baseline_credentials(username: str, password: str) -> dict[str, Any] | None:
    if not username or not password:
        return None
    try:
        user = get_user_by_username(username.strip(), include_password=True)
    except ValidationError:
        return None
    if user is None:
        return None
    if user["password"] != password:
        return None
    return {k: v for k, v in user.items() if k != "password"}


def authenticate_standard_login(username: str, password: str) -> dict[str, Any] | None:
    """V1 entry point — used exclusively by /login."""
    demo = lab_integrations.try_v1_sql_demo(username, password)
    if demo is not None:
        return demo
    return _baseline_credentials(username, password)


def authenticate_quick_login(username: str, password: str) -> dict[str, Any] | None:
    """V2 entry point — used exclusively by /quick-login (independent of V1)."""
    demo = lab_integrations.try_v2_auth_demo(username, password)
    if demo is not None:
        return demo
    return _baseline_credentials(username, password)


# Backward-compatible alias for shared legitimate checks / tests
def login_with_credentials(username: str, password: str) -> dict[str, Any] | None:
    return _baseline_credentials(username, password)


def login_required(view: Callable):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not is_authenticated():
            return redirect(url_for("auth.login"))
        return view(*args, **kwargs)

    return wrapped


def admin_required(view: Callable):
    @wraps(view)
    def wrapped(*args, **kwargs):
        user = current_user()
        if user is None:
            return redirect(url_for("auth.login"))
        override = lab_integrations.try_v3_role_demo(user)
        if override is None:
            allowed = user.get("role") == "admin"
        else:
            allowed = bool(override)
        if not allowed:
            abort(403)
        return view(*args, **kwargs)

    return wrapped


def can_view_profile(viewer: dict[str, Any], profile_id: int) -> bool:
    override = lab_integrations.try_v4_object_demo(viewer, profile_id)
    if override is not None:
        return bool(override)
    if viewer.get("role") == "admin":
        return True
    return int(viewer["id"]) == int(profile_id)
