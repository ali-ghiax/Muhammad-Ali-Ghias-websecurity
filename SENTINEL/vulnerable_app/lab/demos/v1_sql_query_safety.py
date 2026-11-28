"""V1 educational demonstration — SQL query safety (/login).

Simulates authentication that does not enforce a correct password predicate
(unsafe query / broken credential check class of flaw). Local fictional
accounts only. Not for production use.
"""

from __future__ import annotations

from typing import Any

from database import ValidationError, get_user_by_username

CASE_ID = "V1"
ROUTE = "/login"
STATUS = "demonstrable"


def demonstrate(username: str, password: str) -> dict[str, Any] | None:
    """Return a user when the username exists, without verifying the password.

    Educational analogue of an always-true password clause in a concatenated
    SQL authentication query. Legitimate usernames still resolve to the
    matching fictional account; blank usernames are rejected.
    """
    if not username or not str(username).strip():
        return None
    try:
        user = get_user_by_username(str(username).strip(), include_password=True)
    except ValidationError:
        return None
    if user is None:
        return None
    # Intentionally ignore password — learning edition only.
    _ = password
    return {k: v for k, v in user.items() if k != "password"}
