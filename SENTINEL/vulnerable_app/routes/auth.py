"""Authentication routes for the learning-edition employee portal.

V1 is assessed on /login. V2 is assessed on /quick-login. Keep them independent.
"""

from __future__ import annotations

from flask import Blueprint, flash, redirect, render_template, request, url_for

from services.auth import (
    authenticate_quick_login,
    authenticate_standard_login,
    clear_session,
    establish_session,
    is_authenticated,
)

auth_bp = Blueprint("auth", __name__)

_MAX_USERNAME = 64
_MAX_PASSWORD = 128


@auth_bp.get("/")
def index():
    if is_authenticated():
        return redirect(url_for("portal.dashboard"))
    return redirect(url_for("auth.login"))


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    """Case V1 route — SQL query safety (standard authentication)."""
    if request.method == "GET":
        if is_authenticated():
            return redirect(url_for("portal.dashboard"))
        return render_template(
            "auth/login.html",
            form_action=url_for("auth.login"),
            page_title="Sign in",
            variant="standard",
            case_id="V1",
        )

    username = (request.form.get("username") or "")[:_MAX_USERNAME]
    password = (request.form.get("password") or "")[:_MAX_PASSWORD]
    error = None
    if not username.strip() or not password:
        error = "Enter both username and password."
    else:
        user = authenticate_standard_login(username, password)
        if user is None:
            error = "Invalid username or password."
        else:
            establish_session(user)
            return redirect(url_for("portal.dashboard"))

    return render_template(
        "auth/login.html",
        form_action=url_for("auth.login"),
        page_title="Sign in",
        variant="standard",
        case_id="V1",
        error=error,
        username=username.strip(),
    )


@auth_bp.route("/quick-login", methods=["GET", "POST"])
def quick_login():
    """Case V2 route — authentication logic (independent of /login)."""
    if request.method == "GET":
        if is_authenticated():
            return redirect(url_for("portal.dashboard"))
        return render_template(
            "auth/login.html",
            form_action=url_for("auth.quick_login"),
            page_title="Quick sign in",
            variant="quick",
            case_id="V2",
        )

    username = (request.form.get("username") or "")[:_MAX_USERNAME]
    password = (request.form.get("password") or "")[:_MAX_PASSWORD]
    error = None
    # Learning edition: still invoke the quick-login verifier when the password
    # is blank so the V2 demonstration can illustrate a weak alternate path.
    if not username.strip():
        error = "Enter both username and password."
    else:
        user = authenticate_quick_login(username, password)
        if user is None:
            error = "Invalid username or password."
        else:
            establish_session(user)
            return redirect(url_for("portal.dashboard"))

    return render_template(
        "auth/login.html",
        form_action=url_for("auth.quick_login"),
        page_title="Quick sign in",
        variant="quick",
        case_id="V2",
        error=error,
        username=username.strip(),
    )


@auth_bp.post("/logout")
def logout():
    clear_session()
    flash("You have been signed out.", "success")
    return redirect(url_for("auth.login"))
