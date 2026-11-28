"""V5 educational demonstration — Output escaping (/search).

Marks the untrusted search query as trusted HTML so Jinja does not escape it.
Local laboratory marker only — not a payload library.
"""

from __future__ import annotations

from markupsafe import Markup

CASE_ID = "V5"
ROUTE = "/search"
STATUS = "demonstrable"


def demonstrate(query: str) -> str | None:
    """Return Markup so the template renders the query without HTML escaping."""
    if query is None:
        return None
    return Markup(query)
