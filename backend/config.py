"""Central backend configuration loaded from root .env file."""

import os
import secrets
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BASE_DIR.parent
ENV_FILE = PROJECT_ROOT / ".env"


def _load_env_file(path: Path) -> None:
    """Load .env using python-dotenv if available, with a tiny stdlib fallback."""
    if not path.exists():
        return

    try:
        from dotenv import load_dotenv

        load_dotenv(dotenv_path=path, override=False)
        return
    except ImportError:
        pass

    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


_load_env_file(ENV_FILE)

YOUTUBE_API_KEY: str = os.getenv("YOUTUBE_API_KEY", "").strip()

# Absolute default path ensures the exact same SQLite DB is used regardless
# of whether uvicorn is started from project root or backend/.
_default_db = f"sqlite:///{(BASE_DIR / 'study_tool.db').as_posix()}"
DATABASE_URL: str = os.getenv("DATABASE_URL", "").strip() or _default_db
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql+psycopg://", 1)
elif DATABASE_URL.startswith("postgresql://"):
    DATABASE_URL = DATABASE_URL.replace("postgresql://", "postgresql+psycopg://", 1)

# YouTube API Services Developer Policy (Section III.E.4) allows caching
# public metadata for at most 30 calendar days without refreshing.
try:
    _raw_ttl = int(os.getenv("SEARCH_CACHE_TTL_DAYS", "7"))
except ValueError:
    _raw_ttl = 7
SEARCH_CACHE_TTL_DAYS: int = max(1, min(_raw_ttl, 30))

APP_TIMEZONE: str = os.getenv("APP_TIMEZONE", "Asia/Kolkata").strip() or "Asia/Kolkata"

PUBLIC_DEMO_LIMITS: bool = os.getenv("PUBLIC_DEMO_LIMITS", "").strip().lower() in {
    "1",
    "true",
    "yes",
}
PUBLIC_DEMO_MAX_PLAYLISTS = 10
PUBLIC_DEMO_MAX_VIDEOS = 1000
PUBLIC_DEMO_PLAYLIST_RETENTION_DAYS = 15
try:
    PUBLIC_DEMO_ACTIVITY_RETENTION_DAYS = max(
        1, int(os.getenv("PUBLIC_DEMO_ACTIVITY_RETENTION_DAYS", "90"))
    )
except ValueError:
    PUBLIC_DEMO_ACTIVITY_RETENTION_DAYS = 90
try:
    MAX_SEARCH_CACHE_ENTRIES = max(
        1, int(os.getenv("MAX_SEARCH_CACHE_ENTRIES", "250"))
    )
except ValueError:
    MAX_SEARCH_CACHE_ENTRIES = 250

AUTH_SECRET: str = (
    os.getenv("AUTH_SECRET", "").strip()
    or secrets.token_urlsafe(32)
)

_raw_origins = os.getenv("CORS_ORIGINS", "*").strip()
CORS_ORIGINS: list[str] = (
    ["*"]
    if _raw_origins == "*" or not _raw_origins
    else [o.strip() for o in _raw_origins.split(",") if o.strip()]
)
