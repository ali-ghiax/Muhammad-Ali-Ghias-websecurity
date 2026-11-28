"""Integration points for instructor-approved educational demonstrations.

Each hook imports an optional demo module. If the module is absent or returns
None, the portal continues with the baseline legitimate workflow.

Constraints (enforced by design):
- Fictional accounts and harmless laboratory data only
- Localhost competition environment only
- No credential harvesting, destructive DB ops, external callbacks,
  arbitrary scanning, or reusable attack-payload libraries
"""

from __future__ import annotations

import importlib
import logging
from typing import Any, Callable

logger = logging.getLogger("sentinel.lab")


def _load_hook(module_name: str, attr: str) -> Callable[..., Any] | None:
    try:
        module = importlib.import_module(module_name)
    except ImportError:
        logger.debug("Lab demo module not present: %s", module_name)
        return None
    func = getattr(module, attr, None)
    if not callable(func):
        logger.warning("Lab demo %s missing callable %s", module_name, attr)
        return None
    return func


def try_v1_sql_demo(username: str, password: str) -> dict[str, Any] | None:
    """Optional instructor hook for V1 (/login) — returns user dict or None."""
    hook = _load_hook("lab.demos.v1_sql_query_safety", "demonstrate")
    if hook is None:
        return None
    return hook(username=username, password=password)


def try_v2_auth_demo(username: str, password: str) -> dict[str, Any] | None:
    """Optional instructor hook for V2 (/quick-login)."""
    hook = _load_hook("lab.demos.v2_authentication_logic", "demonstrate")
    if hook is None:
        return None
    return hook(username=username, password=password)


def try_v3_role_demo(user: dict[str, Any]) -> bool | None:
    """Optional instructor hook for V3 (/admin). None = use baseline RBAC."""
    hook = _load_hook("lab.demos.v3_role_authorization", "demonstrate")
    if hook is None:
        return None
    return hook(user=user)


def try_v4_object_demo(viewer: dict[str, Any], profile_id: int) -> bool | None:
    """Optional instructor hook for V4 (/profile/<id>)."""
    hook = _load_hook("lab.demos.v4_object_authorization", "demonstrate")
    if hook is None:
        return None
    return hook(viewer=viewer, profile_id=profile_id)


def try_v5_output_demo(query: str) -> str | None:
    """Optional instructor hook for V5 (/search) rendering helper."""
    hook = _load_hook("lab.demos.v5_output_escaping", "demonstrate")
    if hook is None:
        return None
    return hook(query=query)
