"""Health and readiness endpoints for the learning portal."""

from __future__ import annotations

from flask import Blueprint, current_app, jsonify

from config import Config
from database import get_connection

health_bp = Blueprint("health", __name__)


@health_bp.get("/health")
def health():
    """Liveness check — process is running and bound locally."""
    return jsonify(
        {
            "status": "ok",
            "service": "vulnerable_app",
            "app_name": Config.APP_NAME,
            "version": Config.APP_VERSION,
            "version_marker": Config.VERSION_MARKER,
            "bind": f"{Config.HOST}:{Config.PORT}",
            "debug": bool(current_app.debug),
        }
    )


@health_bp.get("/ready")
def ready():
    """Readiness check — database file is reachable."""
    try:
        conn = get_connection()
        try:
            row = conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name='users'"
            ).fetchone()
            users_table = row is not None
            user_count = 0
            if users_table:
                user_count = conn.execute("SELECT COUNT(*) AS c FROM users").fetchone()["c"]
        finally:
            conn.close()
        return jsonify(
            {
                "status": "ready" if users_table else "degraded",
                "database": str(Config.DATABASE_PATH),
                "users_table": users_table,
                "user_count": user_count,
            }
        )
    except Exception as exc:  # noqa: BLE001 — surface readiness failure safely
        return (
            jsonify(
                {
                    "status": "not_ready",
                    "error": type(exc).__name__,
                    "message": "Database unavailable",
                }
            ),
            503,
        )
