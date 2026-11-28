"""V4 educational demonstration — Object-level profile authorization.

Allows any authenticated viewer to open any numeric profile id (missing
ownership check). Local fictional profiles only.
"""

from __future__ import annotations

from typing import Any

CASE_ID = "V4"
ROUTE = "/profile/<id>"
STATUS = "demonstrable"


def demonstrate(viewer: dict[str, Any], profile_id: int) -> bool | None:
    """Permit cross-account profile access for authenticated viewers."""
    if not viewer or not viewer.get("id"):
        return False
    _ = profile_id
    return True
