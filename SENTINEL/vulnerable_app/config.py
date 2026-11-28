"""Centralized configuration for the vulnerable (learning) employee portal."""

from __future__ import annotations

import os
import secrets
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BASE_DIR.parent
INSTANCE_DIR = PROJECT_ROOT / "instance"
SECRET_FILE = INSTANCE_DIR / "vulnerable_app_secret.txt"

load_dotenv(PROJECT_ROOT / ".env")


def _load_or_create_secret(env_key: str, secret_path: Path) -> str:
    """Prefer environment secret; otherwise persist a local secret across restarts."""
    env_value = os.environ.get(env_key, "").strip()
    if env_value:
        return env_value

    INSTANCE_DIR.mkdir(parents=True, exist_ok=True)
    if secret_path.exists():
        stored = secret_path.read_text(encoding="utf-8").strip()
        if stored:
            return stored

    generated = secrets.token_hex(32)
    secret_path.write_text(generated, encoding="utf-8")
    return generated


class Config:
    """Flask configuration for the laboratory learning portal."""

    APP_NAME = "SENTINEL Employee Portal – Learning Edition"
    APP_VERSION = "learning-0.1.0"
    VERSION_MARKER = "SENTINEL-PORTAL-VERSION:learning"

    SECRET_KEY = _load_or_create_secret("VULNERABLE_APP_SECRET", SECRET_FILE)
    SESSION_COOKIE_NAME = "sentinel_learning_session"
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = False  # localhost HTTP laboratory only
    PERMANENT_SESSION_LIFETIME = 3600

    DEBUG = False
    TESTING = False
    TEMPLATES_AUTO_RELOAD = False

    HOST = os.environ.get("PORTAL_HOST", "127.0.0.1")
    PORT = int(os.environ.get("PORTAL_PORT", "5000"))

    DATABASE_PATH = BASE_DIR / "users.db"

    # Hard restriction: never bind publicly by default
    ALLOWED_BIND_HOSTS = ("127.0.0.1", "localhost")
