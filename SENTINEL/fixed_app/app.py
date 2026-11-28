"""SENTINEL secured employee portal – application factory."""

from __future__ import annotations

import logging
import sys
from pathlib import Path

from flask import Flask, abort, render_template, request
from jinja2 import select_autoescape

APP_DIR = Path(__file__).resolve().parent
if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))

from config import Config  # noqa: E402
from database import init_db  # noqa: E402
from routes.auth import auth_bp  # noqa: E402
from routes.health import health_bp  # noqa: E402
from routes.main import main_bp  # noqa: E402
from routes.portal import portal_bp  # noqa: E402
from services.auth import current_user, is_authenticated  # noqa: E402
from services.csrf import csrf_template_context, validate_csrf  # noqa: E402

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("sentinel.fixed_app")

# Paths exempt from CSRF (read-only probes).
_CSRF_EXEMPT_ENDPOINTS = frozenset(
    {
        "health.health",
        "health.ready",
        "static",
    }
)


def create_app(config_object: type = Config) -> Flask:
    app = Flask(
        __name__,
        template_folder="templates",
        static_folder="static",
    )
    app.config.from_object(config_object)
    app.config["DEBUG"] = False
    # Explicit autoescaping for HTML/XML templates (V5).
    app.jinja_env.autoescape = select_autoescape(
        enabled_extensions=("html", "htm", "xml"),
        default_for_string=True,
        default=True,
    )

    init_db()
    _register_blueprints(app)
    _register_context(app)
    _register_security(app)
    _register_error_handlers(app)
    return app


def _register_blueprints(app: Flask) -> None:
    app.register_blueprint(health_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(portal_bp)
    app.register_blueprint(main_bp)


def _register_context(app: Flask) -> None:
    @app.context_processor
    def inject_globals():
        ctx = {
            "app_name": Config.APP_NAME,
            "app_version": Config.APP_VERSION,
            "edition_label": "Secured Edition",
            "version_marker": Config.VERSION_MARKER,
            "show_lab_warning": False,
            "current_user": current_user() if is_authenticated() else None,
        }
        ctx.update(csrf_template_context())
        return ctx


def _register_security(app: Flask) -> None:
    @app.before_request
    def enforce_csrf():
        if request.method in ("GET", "HEAD", "OPTIONS", "TRACE"):
            return None
        if not app.config.get("CSRF_ENABLED", True):
            return None
        endpoint = request.endpoint or ""
        if endpoint in _CSRF_EXEMPT_ENDPOINTS or endpoint.startswith("static"):
            return None
        if not validate_csrf(request):
            logger.info("csrf_rejected method=%s path=%s", request.method, request.path)
            abort(400)
        return None

    @app.after_request
    def set_security_headers(response):
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "same-origin"
        response.headers["Permissions-Policy"] = "geolocation=(), microphone=(), camera=()"
        response.headers.setdefault("Cache-Control", "no-store")
        # Lab-appropriate CSP: self only for script/style; no inline trusted HTML.
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; "
            "script-src 'self'; "
            "style-src 'self'; "
            "img-src 'self' data:; "
            "font-src 'self'; "
            "connect-src 'self'; "
            "base-uri 'self'; "
            "form-action 'self'; "
            "frame-ancestors 'none'"
        )
        return response


def _register_error_handlers(app: Flask) -> None:
    @app.errorhandler(400)
    def bad_request(error):  # noqa: ARG001
        return (
            render_template(
                "errors/generic.html",
                code=400,
                title="Bad Request",
                message="The request could not be validated. Refresh the form and try again.",
            ),
            400,
        )

    @app.errorhandler(403)
    def forbidden(error):  # noqa: ARG001
        return (
            render_template(
                "errors/generic.html",
                code=403,
                title="Access denied",
                message="You do not have permission to view this resource.",
            ),
            403,
        )

    @app.errorhandler(404)
    def not_found(error):  # noqa: ARG001
        return (
            render_template(
                "errors/generic.html",
                code=404,
                title="Not Found",
                message="The requested page was not found.",
            ),
            404,
        )

    @app.errorhandler(405)
    def method_not_allowed(error):  # noqa: ARG001
        return (
            render_template(
                "errors/generic.html",
                code=405,
                title="Method Not Allowed",
                message="This HTTP method is not allowed for the requested URL.",
            ),
            405,
        )

    @app.errorhandler(500)
    def server_error(error):  # noqa: ARG001
        logger.exception("Unhandled laboratory error")
        return (
            render_template(
                "errors/generic.html",
                code=500,
                title="Internal Server Error",
                message="An unexpected laboratory error occurred.",
            ),
            500,
        )


def _assert_local_bind(host: str) -> None:
    if host not in Config.ALLOWED_BIND_HOSTS:
        raise RuntimeError(
            f"Refusing to bind to '{host}'. SENTINEL portals must use 127.0.0.1 only."
        )


app = create_app()


if __name__ == "__main__":
    _assert_local_bind(Config.HOST)
    app.run(
        host=Config.HOST,
        port=Config.PORT,
        debug=False,
        use_reloader=False,
    )
