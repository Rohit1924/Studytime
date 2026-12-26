"""Frontend configuration loaded from root .env file."""

import os
from pathlib import Path

ENV_FILE = Path(__file__).resolve().parent.parent / ".env"


def _load_env_file(path: Path) -> None:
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

API_URL: str = os.getenv("API_URL", "http://127.0.0.1:8000").strip().rstrip("/")

# Display label -> clean API keyword (prevents emojis from polluting YouTube search!)
CATEGORY_OPTIONS: dict[str, str] = {
    "All Subjects": "All",
    "Coding / DSA": "coding dsa",
    "AI / Machine Learning": "machine learning",
    "Mathematics": "mathematics",
    "Physics": "physics",
    "Chemistry": "chemistry",
    "Biology": "biology",
    "JEE": "jee",
    "NEET": "neet",
    "UPSC": "upsc",
    "GATE": "gate",
    "Banking / SSC": "banking ssc",
    "Web Development": "web development",
}
