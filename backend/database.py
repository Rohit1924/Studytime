"""SQLAlchemy database engine, session factory, and safe schema migrations."""

from sqlalchemy import create_engine, event, inspect, text
from sqlalchemy.orm import declarative_base, sessionmaker

from config import DATABASE_URL

is_sqlite = DATABASE_URL.startswith("sqlite")

engine_kwargs: dict = {}
if is_sqlite:
    engine_kwargs["connect_args"] = {"check_same_thread": False}
else:
    engine_kwargs["pool_pre_ping"] = True

engine = create_engine(DATABASE_URL, **engine_kwargs)

if is_sqlite:
    @event.listens_for(engine, "connect")
    def _set_sqlite_pragma(dbapi_connection, _connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()


SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    """FastAPI dependency that yields a database session and closes it safely."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def _ensure_column(inspector, table_name: str, column_name: str, sql_type: str) -> None:
    if table_name not in inspector.get_table_names():
        return
    existing = {c["name"] for c in inspector.get_columns(table_name)}
    if column_name not in existing:
        with engine.begin() as conn:
            conn.execute(text(f"ALTER TABLE {table_name} ADD COLUMN {column_name} {sql_type}"))


def run_safe_migrations() -> None:
    """
    Create missing tables and add new optional columns safely so existing
    study_tool.db data (playlists, videos, study_sessions) is never lost.
    """
    import models  # noqa: F401 - register ORM models before create_all

    Base.metadata.create_all(bind=engine)
    inspector = inspect(engine)

    _ensure_column(inspector, "study_sessions", "one_shot_id", "INTEGER")
    _ensure_column(inspector, "study_sessions", "user_id", "INTEGER")
    _ensure_column(inspector, "playlists", "user_id", "INTEGER")
    _ensure_column(inspector, "playlists", "last_accessed_at", "TIMESTAMP")
    _ensure_column(inspector, "playlists", "api_data_fetched_at", "TIMESTAMP")
    _ensure_column(inspector, "one_shot_videos", "user_id", "INTEGER")
    _ensure_column(inspector, "notes", "user_id", "INTEGER")
