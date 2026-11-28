"""Route blueprints for the learning portal."""

from routes.auth import auth_bp
from routes.health import health_bp
from routes.main import main_bp
from routes.portal import portal_bp

__all__ = ["auth_bp", "health_bp", "main_bp", "portal_bp"]
