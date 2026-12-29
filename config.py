import os
from dotenv import load_dotenv
from sqlalchemy import URL

load_dotenv()


def _env_value(name, railway_name=None, default=None):
    """Prefer the app's DB_* names, with Railway's native names as fallback."""
    value = os.getenv(name)
    if value is None or not value.strip():
        value = os.getenv(railway_name) if railway_name else None
    if value is None or not value.strip():
        return default
    return value.strip()


def _database_port():
    raw_port = _env_value("DB_PORT", "MYSQLPORT", "3306")
    try:
        port = int(raw_port)
    except (TypeError, ValueError) as exc:
        raise RuntimeError("DB_PORT must be a valid integer.") from exc
    if not 1 <= port <= 65535:
        raise RuntimeError("DB_PORT must be between 1 and 65535.")
    return port


_is_railway = bool(os.getenv("RAILWAY_ENVIRONMENT") or os.getenv("RAILWAY_PROJECT_ID"))
_is_production = _is_railway or os.getenv("FLASK_ENV", "").lower() == "production"
_secret_key = _env_value("SECRET_KEY")
if _is_production and not _secret_key:
    raise RuntimeError("SECRET_KEY must be set for production deployments.")

_db_host = _env_value("DB_HOST", "MYSQLHOST")
_db_user = _env_value("DB_USER", "MYSQLUSER")
_db_password = _env_value("DB_PASSWORD", "MYSQLPASSWORD")
_db_name = _env_value("DB_NAME", "MYSQLDATABASE")
if _is_production:
    _missing_db_settings = [
        name
        for name, value in (
            ("DB_HOST", _db_host),
            ("DB_USER", _db_user),
            ("DB_PASSWORD", _db_password),
            ("DB_NAME", _db_name),
        )
        if not value
    ]
    if _missing_db_settings:
        missing = ", ".join(_missing_db_settings)
        raise RuntimeError(
            f"Missing production database settings: {missing}. "
            "Configure them on the application service."
        )

class Config:
    SECRET_KEY = _secret_key or "local-development-only-change-me"
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = _is_production
    PERMANENT_SESSION_LIFETIME = 1800

    SQLALCHEMY_DATABASE_URI = URL.create(
        drivername="mysql+pymysql",
        username=_db_user,
        password=_db_password,
        host=_db_host,
        port=_database_port(),
        database=_db_name
    )

    SQLALCHEMY_TRACK_MODIFICATIONS = False
    # Set UPLOAD_FOLDER to a Railway Volume mount (for example /data/uploads)
    # so resumes survive deploys and service restarts.
    UPLOAD_FOLDER = os.getenv("UPLOAD_FOLDER") or os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "app", "uploads"
    )

    MAX_CONTENT_LENGTH = 5 * 1024 * 1024  # 5 MB maximum
