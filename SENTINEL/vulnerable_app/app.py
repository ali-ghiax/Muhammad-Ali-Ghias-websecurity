"""SENTINEL learning-edition employee portal – application factory."""

from __future__ import annotations

import sys
from pathlib import Path

from flask import Flask, render_template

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


def create_app(config_object: type = Config) -> Flask:
    app = Flask(
        __name__,
        template_folder="templates",
        static_folder="static",
    )
    app.config.from_object(config_object)
    app.config["DEBUG"] = False

    init_db()
    _register_blueprints(app)
    _register_context(app)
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
        return {
            "app_name": Config.APP_NAME,
            "app_version": Config.APP_VERSION,
            "edition_label": "Learning Edition",
            "version_marker": Config.VERSION_MARKER,
            "show_lab_warning": True,
            "current_user": current_user() if is_authenticated() else None,
        }


def _register_error_handlers(app: Flask) -> None:
    @app.errorhandler(400)
    def bad_request(error):  # noqa: ARG001
        return (
            render_template(
                "errors/generic.html",
                code=400,
                title="Bad Request",
                message="The request could not be understood.",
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
