"""Case registry for the secured edition (remediation targets documented)."""

from __future__ import annotations

from copy import deepcopy
from typing import Any

LAB_CASES: list[dict[str, Any]] = [
    {
        "case_id": "V1",
        "case_title": "SQL query safety",
        "associated_route": "/login",
        "http_method": "POST",
        "educational_objective": (
            "Verify authentication uses parameterized username lookup and "
            "Werkzeug password hash verification."
        ),
        "expected_secure_behavior": (
            "Only matching fictional credentials create a session. Invalid "
            "input cannot alter SQL structure or bypass password verification."
        ),
        "relevant_source_file": "fixed_app/services/auth.py "
        "(authenticate_standard_login) → database.get_user_by_username",
        "manual_verification_instructions": (
            "Sign in via /login with nashwan / documented password; confirm "
            "dashboard marker. Confirm wrong password leaves session empty."
        ),
        "remediation_status": "Remediated",
        "evidence_reference": "evidence/after/V1.md",
        "security_principle": "Parameterized queries / password hashing",
        "integration_module": None,
    },
    {
        "case_id": "V2",
        "case_title": "Authentication logic",
        "associated_route": "/quick-login",
        "http_method": "POST",
        "educational_objective": (
            "Verify /quick-login reuses the same credential verification rules "
            "as /login while remaining a separate route."
        ),
        "expected_secure_behavior": (
            "Missing or incorrect passwords never establish a session on "
            "/quick-login. Correct credentials sign in the intended user."
        ),
        "relevant_source_file": "fixed_app/services/auth.py "
        "(authenticate_quick_login) → routes/auth.py /quick-login",
        "manual_verification_instructions": (
            "On /quick-login, reject empty/wrong passwords; accept documented "
            "credentials in a fresh session."
        ),
        "remediation_status": "Remediated",
        "evidence_reference": "evidence/after/V2.md",
        "security_principle": "Consistent authentication enforcement",
        "integration_module": None,
    },
    {
        "case_id": "V3",
        "case_title": "Role authorization",
        "associated_route": "/admin",
        "http_method": "GET",
        "educational_objective": (
            "Verify administrative access uses server-side role from the database."
        ),
        "expected_secure_behavior": (
            "Employees receive 403 without admin marker. Administrators see "
            "SENTINEL-ADMIN-ACCESS-GRANTED."
        ),
        "relevant_source_file": "fixed_app/routes/portal.py + services/auth.py",
        "manual_verification_instructions": (
            "Compare employee vs administrator access to /admin."
        ),
        "remediation_status": "Remediated",
        "evidence_reference": "evidence/after/V3.md",
        "security_principle": "Server-side RBAC",
        "integration_module": None,
    },
    {
        "case_id": "V4",
        "case_title": "Object-level profile authorization",
        "associated_route": "/profile/<id>",
        "http_method": "GET",
        "educational_objective": (
            "Verify profile access is limited to owner or genuine administrator."
        ),
        "expected_secure_behavior": (
            "Cross-user profile details and markers are not disclosed to "
            "unauthorized employees."
        ),
        "relevant_source_file": "fixed_app/routes/portal.py (can_view_profile)",
        "manual_verification_instructions": (
            "As nashwan, allow /profile/1 and deny /profile/2. As administrator, "
            "allow /profile/2."
        ),
        "remediation_status": "Remediated",
        "evidence_reference": "evidence/after/V4.md",
        "security_principle": "Object-level authorization",
        "integration_module": None,
    },
    {
        "case_id": "V5",
        "case_title": "Output escaping",
        "associated_route": "/search",
        "http_method": "GET",
        "educational_objective": (
            "Verify search query reflection uses Jinja autoescaping."
        ),
        "expected_secure_behavior": (
            "Markup in q is shown as literal text; not executed as HTML."
        ),
        "relevant_source_file": "fixed_app/templates/portal/search.html",
        "manual_verification_instructions": (
            "Submit a harmless markup marker and confirm escaped rendering."
        ),
        "remediation_status": "Remediated",
        "evidence_reference": "evidence/after/V5.md",
        "security_principle": "Output encoding",
        "integration_module": None,
    },
]


def list_cases() -> list[dict[str, Any]]:
    return deepcopy(LAB_CASES)


def get_case(case_id: str) -> dict[str, Any] | None:
    needle = (case_id or "").strip().upper()
    for case in LAB_CASES:
        if case["case_id"] == needle:
            return deepcopy(case)
    return None
