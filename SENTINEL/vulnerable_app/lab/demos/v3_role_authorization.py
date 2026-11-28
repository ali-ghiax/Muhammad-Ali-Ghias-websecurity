"""V3 educational demonstration — Role authorization (/admin).

Treats any authenticated session as administrative (client/server role
confusion class of flaw). Local laboratory only.
"""

from __future__ import annotations

from typing import Any

CASE_ID = "V3"
ROUTE = "/admin"
STATUS = "demonstrable"


def demonstrate(user: dict[str, Any]) -> bool | None:
    """Allow /admin for any authenticated laboratory user."""
    if not user or not user.get("id"):
        return False
    return True
