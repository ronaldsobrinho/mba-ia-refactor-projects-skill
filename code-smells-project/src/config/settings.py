import os
import secrets

DEFAULT_CORS_ORIGINS = "http://localhost:3000,http://localhost:5173,http://127.0.0.1:3000,http://127.0.0.1:5173"


def _parse_origins(raw):
    return [origin.strip() for origin in raw.split(",") if origin.strip()]


class Settings:
    SECRET_KEY = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
    DEBUG = os.environ.get("FLASK_DEBUG", "false").lower() == "true"
    AMBIENTE = os.environ.get("APP_ENV", "producao")
    LOG_LEVEL = os.environ.get("LOG_LEVEL", "INFO").upper()
    HOST = os.environ.get("HOST", "0.0.0.0")
    PORT = int(os.environ.get("PORT", "5000"))
    DB_PATH = os.environ.get("DB_PATH", "loja.db")
    CORS_ORIGINS = _parse_origins(os.environ.get("CORS_ORIGINS") or DEFAULT_CORS_ORIGINS)
    TOKEN_MAX_AGE = int(os.environ.get("TOKEN_MAX_AGE_SECONDS", str(60 * 60 * 24)))
    ADMIN_SEED_PASSWORD = os.environ.get("ADMIN_SEED_PASSWORD")
    USER_SEED_PASSWORD = os.environ.get("USER_SEED_PASSWORD")
