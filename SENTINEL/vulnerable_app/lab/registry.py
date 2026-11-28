"""Dedicated registry of the five educational security cases (learning edition).

All cases use fictional accounts, harmless data, and localhost only.
Instructor-approved demonstration modules plug in via lab.integrations.
"""

from __future__ import annotations

from copy import deepcopy
from typing import Any

# Remediation status values used across SENTINEL:
# Pending | Integration Ready | Demonstrable | Remediated | Verified

LAB_CASES: list[dict[str, Any]] = [
    {
        "case_id": "V1",
        "case_title": "SQL query safety",
        "associated_route": "/login",
        "http_method": "POST",
        "educational_objective": (
            "Show why database authentication must use parameterized queries "
            "and never concatenate untrusted input into SQL strings."
        ),
        "expected_secure_behavior": (
            "Valid fictional credentials establish a session for that user only. "
            "Invalid credentials leave the visitor signed out. Query construction "
            "must not interpret input as SQL control structure."
        ),
        "relevant_source_file": "vulnerable_app/services/auth.py "
        "(authenticate_standard_login) → routes/auth.py /login",
        "manual_verification_instructions": (
            "1) Start only the learning portal on 127.0.0.1:5000. "
            "2) Open /login (not /quick-login). "
            "3) Sign in as nashwan with the documented lab password; confirm "
            "SENTINEL-AUTHENTICATED-USER on /dashboard. "
            "4) Sign out. Retry with an incorrect password; confirm no session. "
            "5) Record observations under evidence/before/V1.md when the "
            "instructor-approved demonstration module is enabled."
        ),
        "remediation_status": "Demonstrable",
        "evidence_reference": "evidence/before/V1.md",
        "security_principle": "Parameterized queries / secure query construction",
        "integration_module": "lab.demos.v1_sql_query_safety",
    },
    {
        "case_id": "V2",
        "case_title": "Authentication logic",
        "associated_route": "/quick-login",
        "http_method": "POST",
        "educational_objective": (
            "Show that alternate authentication entry points must enforce the "
            "same credential checks as the primary login form."
        ),
        "expected_secure_behavior": (
            "Missing or incorrect passwords must not establish a session. "
            "Correct fictional credentials may sign in the intended employee. "
            "Behavior must be assessed on /quick-login independently of /login."
        ),
        "relevant_source_file": "vulnerable_app/services/auth.py "
        "(authenticate_quick_login) → routes/auth.py /quick-login",
        "manual_verification_instructions": (
            "1) Use a fresh browser session. "
            "2) Open /quick-login only. "
            "3) Submit username nashwan with an empty or wrong password; confirm "
            "still signed out. "
            "4) Submit correct lab credentials; confirm dashboard marker. "
            "5) Do not reuse a session established via /login for this case."
        ),
        "remediation_status": "Demonstrable",
        "evidence_reference": "evidence/before/V2.md",
        "security_principle": "Consistent authentication enforcement",
        "integration_module": "lab.demos.v2_authentication_logic",
    },
    {
        "case_id": "V3",
        "case_title": "Role authorization",
        "associated_route": "/admin",
        "http_method": "GET",
        "educational_objective": (
            "Show that administrative pages must authorize from trusted "
            "server-side role data, not client-supplied role values."
        ),
        "expected_secure_behavior": (
            "A signed-in standard employee receives access denied (403) without "
            "the admin marker. A genuine administrator sees "
            "SENTINEL-ADMIN-ACCESS-GRANTED and the read-only directory."
        ),
        "relevant_source_file": "vulnerable_app/routes/portal.py (/admin) "
        "and services/auth.py (admin_required)",
        "manual_verification_instructions": (
            "1) Sign in as nashwan via /login. "
            "2) Request /admin; expect 403 and no admin marker. "
            "3) Sign out. Sign in as administrator. "
            "4) Request /admin; confirm SENTINEL-ADMIN-ACCESS-GRANTED."
        ),
        "remediation_status": "Demonstrable",
        "evidence_reference": "evidence/before/V3.md",
        "security_principle": "Server-side role-based access control",
        "integration_module": "lab.demos.v3_role_authorization",
    },
    {
        "case_id": "V4",
        "case_title": "Object-level profile authorization",
        "associated_route": "/profile/<id>",
        "http_method": "GET",
        "educational_objective": (
            "Show that profile records require object-level authorization: "
            "owner or genuine administrator only."
        ),
        "expected_secure_behavior": (
            "Employee nashwan may view /profile/1 and its profile marker. "
            "The same session must not disclose /profile/2 details or marker. "
            "Administrators may view permitted profiles."
        ),
        "relevant_source_file": "vulnerable_app/routes/portal.py (/profile) "
        "and services/auth.py (can_view_profile)",
        "manual_verification_instructions": (
            "1) Sign in as nashwan. "
            "2) Open /profile/1; confirm SENTINEL-PROFILE-MARKER:NASHWAN-001. "
            "3) Open /profile/2; expect denial without Bishu’s marker. "
            "4) As administrator, confirm permitted access to /profile/2."
        ),
        "remediation_status": "Demonstrable",
        "evidence_reference": "evidence/before/V4.md",
        "security_principle": "Object-level / ownership authorization",
        "integration_module": "lab.demos.v4_object_authorization",
    },
    {
        "case_id": "V5",
        "case_title": "Output escaping",
        "associated_route": "/search",
        "http_method": "GET",
        "educational_objective": (
            "Show that untrusted search input must be rendered as text through "
            "template autoescaping, not as executable HTML."
        ),
        "expected_secure_behavior": (
            "A harmless local markup marker appears as literal text in the page. "
            "Raw reflection alone does not prove script execution; record manual "
            "browser confirmation separately."
        ),
        "relevant_source_file": "vulnerable_app/routes/portal.py (/search) "
        "and templates/portal/search.html",
        "manual_verification_instructions": (
            "1) Sign in as any fictional employee. "
            "2) Submit a harmless markup marker via /search?q=… "
            "3) Confirm the term is shown as escaped/literal text. "
            "4) Note automated observation vs manual browser confirmation."
        ),
        "remediation_status": "Demonstrable",
        "evidence_reference": "evidence/before/V5.md",
        "security_principle": "Context-aware output encoding / HTML escaping",
        "integration_module": "lab.demos.v5_output_escaping",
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
