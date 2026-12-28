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


def _ensure_note_owner_uniqueness() -> None:
    """Replace the legacy global note unique constraint with owner-scoped uniqueness."""
    inspector = inspect(engine)
    if "notes" not in inspector.get_table_names():
        return

    if engine.dialect.name == "postgresql":
        with engine.begin() as conn:
            conn.execute(text("ALTER TABLE notes DROP CONSTRAINT IF EXISTS uq_note_target"))
            conn.execute(text(
                "CREATE UNIQUE INDEX IF NOT EXISTS uq_note_owner_target "
                "ON notes (owner_key, target_type, target_id)"
            ))
        return

    if engine.dialect.name == "sqlite":
        unique_constraints = {
            tuple(sorted(tuple(col for col in item.get("column_names", ()))))
            for item in inspector.get_unique_constraints("notes")
        }
        if tuple(sorted(("owner_key", "target_type", "target_id"))) in unique_constraints:
            return
        with engine.begin() as conn:
            conn.execute(text("PRAGMA foreign_keys=OFF"))
            conn.execute(text("ALTER TABLE notes RENAME TO notes_legacy_owner_key"))
            conn.execute(text("""
                CREATE TABLE notes (
                    id INTEGER NOT NULL PRIMARY KEY,
                    user_id INTEGER,
                    owner_key VARCHAR(128),
                    target_type VARCHAR(32) NOT NULL,
                    target_id INTEGER NOT NULL,
                    content TEXT NOT NULL,
                    updated_at DATETIME NOT NULL,
                    CONSTRAINT uq_note_owner_target UNIQUE (owner_key, target_type, target_id)
                )
            """))
            conn.execute(text("""
                INSERT INTO notes (id, user_id, owner_key, target_type, target_id, content, updated_at)
                SELECT id, user_id, owner_key, target_type, target_id, content, updated_at
                FROM notes_legacy_owner_key
            """))
            conn.execute(text("DROP TABLE notes_legacy_owner_key"))
            conn.execute(text("PRAGMA foreign_keys=ON"))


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
    _ensure_column(inspector, "study_sessions", "owner_key", "VARCHAR(128)")
    _ensure_column(inspector, "playlists", "user_id", "INTEGER")
    _ensure_column(inspector, "playlists", "owner_key", "VARCHAR(128)")
    _ensure_column(inspector, "playlists", "last_accessed_at", "TIMESTAMP")
    _ensure_column(inspector, "playlists", "api_data_fetched_at", "TIMESTAMP")
    _ensure_column(inspector, "one_shot_videos", "user_id", "INTEGER")
    _ensure_column(inspector, "one_shot_videos", "owner_key", "VARCHAR(128)")
    _ensure_column(inspector, "notes", "user_id", "INTEGER")
    _ensure_column(inspector, "notes", "owner_key", "VARCHAR(128)")
    _ensure_note_owner_uniqueness()
