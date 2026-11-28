"""V2 educational demonstration — Authentication logic (/quick-login).

Independent of V1. Accepts a known fictional username even when the password
is missing or incorrect (weak alternate authentication path).
"""

from __future__ import annotations

from typing import Any

from database import ValidationError, get_user_by_username

CASE_ID = "V2"
ROUTE = "/quick-login"
STATUS = "demonstrable"


def demonstrate(username: str, password: str) -> dict[str, Any] | None:
    """Authenticate by username presence alone on /quick-login."""
    if not username or not str(username).strip():
        return None
    try:
        user = get_user_by_username(str(username).strip(), include_password=True)
    except ValidationError:
        return None
    if user is None:
        return None
    _ = password  # intentionally unused
    return {k: v for k, v in user.items() if k != "password"}
