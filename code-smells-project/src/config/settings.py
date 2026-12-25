import os
import secrets


def _parse_origins(raw):
    if "," in raw:
        return [origin.strip() for origin in raw.split(",")]
    return raw


class Settings:
    SECRET_KEY = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
    DEBUG = os.environ.get("FLASK_DEBUG", "false").lower() == "true"
    HOST = os.environ.get("HOST", "0.0.0.0")
    PORT = int(os.environ.get("PORT", "5000"))
    DB_PATH = os.environ.get("DB_PATH", "loja.db")
    CORS_ORIGINS = _parse_origins(os.environ.get("CORS_ORIGINS", "*"))
    TOKEN_MAX_AGE = int(os.environ.get("TOKEN_MAX_AGE_SECONDS", str(60 * 60 * 24)))
    ADMIN_SEED_PASSWORD = os.environ.get("ADMIN_SEED_PASSWORD")
    USER_SEED_PASSWORD = os.environ.get("USER_SEED_PASSWORD")
