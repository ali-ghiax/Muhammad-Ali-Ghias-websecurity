"""Authentication routes for the secured employee portal.

V1 = /login, V2 = /quick-login — independent routes, shared secure verifier.
"""

from __future__ import annotations

from flask import Blueprint, flash, redirect, render_template, request, url_for

from config import Config
from services.auth import (
    authenticate_quick_login,
    authenticate_standard_login,
    clear_session,
    establish_session,
    is_authenticated,
    log_auth_event,
)

auth_bp = Blueprint("auth", __name__)

_MAX_USERNAME = Config.MAX_USERNAME_LENGTH
_MAX_PASSWORD = Config.MAX_PASSWORD_LENGTH
_GENERIC_AUTH_ERROR = "Invalid username or password."


@auth_bp.get("/")
def index():
    if is_authenticated():
        return redirect(url_for("portal.dashboard"))
    return redirect(url_for("auth.login"))


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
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
        log_auth_event("login_missing_fields")
    else:
        user = authenticate_standard_login(username, password)
        if user is None:
            # Do not establish a session on failed authentication.
            error = _GENERIC_AUTH_ERROR
            log_auth_event("login_rejected")
        else:
            establish_session(user)
            log_auth_event("login_success")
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
    if not username.strip() or not password:
        error = "Enter both username and password."
        log_auth_event("quick_login_missing_fields")
    else:
        user = authenticate_quick_login(username, password)
        if user is None:
            error = _GENERIC_AUTH_ERROR
            log_auth_event("quick_login_rejected")
        else:
            establish_session(user)
            log_auth_event("quick_login_success")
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
    log_auth_event("logout")
    flash("You have been signed out.", "success")
    return redirect(url_for("auth.login"))
