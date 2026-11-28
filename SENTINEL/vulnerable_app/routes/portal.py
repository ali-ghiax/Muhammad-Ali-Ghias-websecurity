"""Authenticated employee portal routes for the learning edition."""

from __future__ import annotations

from flask import Blueprint, abort, render_template, request

from database import NotFoundError, ValidationError, get_profile, list_users
from lab import integrations as lab_integrations
from services.auth import (
    ADMIN_MARKER,
    AUTH_MARKER,
    admin_required,
    can_view_profile,
    current_user,
    login_required,
)

portal_bp = Blueprint("portal", __name__)

_MAX_QUERY = 200


def _search_employees(query: str) -> list[dict]:
    query_l = query.lower()
    results = []
    for user in list_users():
        haystack = " ".join(
            [
                user["username"],
                user["display_name"],
                user["email"],
                user["role"],
            ]
        ).lower()
        if query_l in haystack:
            results.append(user)
    return results


@portal_bp.get("/dashboard")
@login_required
def dashboard():
    user = current_user()
    return render_template(
        "portal/dashboard.html",
        user=user,
        auth_marker=AUTH_MARKER,
        breadcrumbs=[
            {"label": "Home", "url": None},
            {"label": "Dashboard", "url": None},
        ],
    )


@portal_bp.get("/admin")
@admin_required
def admin():
    user = current_user()
    employees = list_users()
    role_counts = {"employee": 0, "admin": 0}
    for emp in employees:
        role_counts[emp["role"]] = role_counts.get(emp["role"], 0) + 1
    return render_template(
        "portal/admin.html",
        user=user,
        employees=employees,
        total_employees=len(employees),
        role_counts=role_counts,
        admin_marker=ADMIN_MARKER,
        breadcrumbs=[
            {"label": "Home", "url": "/dashboard"},
            {"label": "Administration", "url": None},
        ],
    )


@portal_bp.get("/profile/<int:profile_id>")
@login_required
def profile(profile_id: int):
    viewer = current_user()
    if not can_view_profile(viewer, profile_id):
        abort(403)
    try:
        person = get_profile(profile_id)
    except (NotFoundError, ValidationError):
        abort(404)
    return render_template(
        "portal/profile.html",
        user=viewer,
        profile=person,
        breadcrumbs=[
            {"label": "Home", "url": "/dashboard"},
            {"label": "Profile", "url": None},
        ],
    )


@portal_bp.get("/search")
@login_required
def search():
    """Case V5 route — output escaping (baseline uses Jinja autoescape)."""
    viewer = current_user()
    raw = request.args.get("q", "")
    query = raw[:_MAX_QUERY]
    demo_query = lab_integrations.try_v5_output_demo(query)
    display_query = query if demo_query is None else demo_query
    results = _search_employees(query.strip()) if query.strip() else []
    return render_template(
        "portal/search.html",
        user=viewer,
        query=display_query,
        results=results,
        searched=bool(query.strip()),
        breadcrumbs=[
            {"label": "Home", "url": "/dashboard"},
            {"label": "Search", "url": None},
        ],
    )
