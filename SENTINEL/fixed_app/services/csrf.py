"""Lightweight CSRF protection for state-changing forms (secured portal).

Tokens are bound to the Flask session. Learning edition is unchanged.
"""

from __future__ import annotations

import secrets
from typing import Any

from flask import Request, session

CSRF_SESSION_KEY = "_csrf_token"
CSRF_FIELD = "csrf_token"
CSRF_HEADER = "X-CSRF-Token"


def generate_csrf_token() -> str:
    token = secrets.token_urlsafe(32)
    session[CSRF_SESSION_KEY] = token
    session.modified = True
    return token


def get_csrf_token() -> str:
    token = session.get(CSRF_SESSION_KEY)
    if not token or not isinstance(token, str):
        return generate_csrf_token()
    return token


def extract_submitted_token(request: Request) -> str | None:
    form_token = request.form.get(CSRF_FIELD)
    if form_token:
        return str(form_token)
    header = request.headers.get(CSRF_HEADER)
    if header:
        return str(header)
    return None


def validate_csrf(request: Request) -> bool:
    """Return True when the submitted token matches the session token."""
    expected = session.get(CSRF_SESSION_KEY)
    submitted = extract_submitted_token(request)
    if not expected or not submitted:
        return False
    if not isinstance(expected, str):
        return False
    return secrets.compare_digest(expected, submitted)


def csrf_template_context() -> dict[str, Any]:
    return {
        "csrf_token": get_csrf_token(),
        "csrf_field_name": CSRF_FIELD,
    }
