"""Informational and laboratory registry routes for the learning portal."""

from __future__ import annotations

from flask import Blueprint, render_template

from lab.registry import get_case, list_cases
from services.auth import current_user, is_authenticated

main_bp = Blueprint("main", __name__)


@main_bp.get("/about")
def about():
    return render_template(
        "portal/about.html",
        user=current_user() if is_authenticated() else None,
        breadcrumbs=[
            {"label": "Home", "url": "/dashboard" if is_authenticated() else "/login"},
            {"label": "About", "url": None},
        ],
    )


@main_bp.get("/security-information")
def security_information():
    return render_template(
        "portal/security_information.html",
        user=current_user() if is_authenticated() else None,
        lab_cases=list_cases(),
        breadcrumbs=[
            {"label": "Home", "url": "/dashboard" if is_authenticated() else "/login"},
            {"label": "Security information", "url": None},
        ],
    )


@main_bp.get("/lab-cases")
def lab_cases():
    return render_template(
        "portal/lab_cases.html",
        user=current_user() if is_authenticated() else None,
        lab_cases=list_cases(),
        breadcrumbs=[
            {"label": "Home", "url": "/dashboard" if is_authenticated() else "/login"},
            {"label": "Lab cases", "url": None},
        ],
    )


@main_bp.get("/lab-cases/<case_id>")
def lab_case_detail(case_id: str):
    case = get_case(case_id)
    if case is None:
        return render_template(
            "errors/generic.html",
            code=404,
            title="Case not found",
            message="Unknown laboratory case identifier.",
        ), 404
    return render_template(
        "portal/lab_case_detail.html",
        user=current_user() if is_authenticated() else None,
        case=case,
        breadcrumbs=[
            {"label": "Home", "url": "/dashboard" if is_authenticated() else "/login"},
            {"label": "Lab cases", "url": "/lab-cases"},
            {"label": case["case_id"], "url": None},
        ],
    )
