"""Educational content filtering rules (single source of truth)."""

EDUCATION_KEYWORDS: tuple[str, ...] = (
    # General
    "course",
    "tutorial",
    "lecture",
    "class",
    "lesson",
    "education",
    "learning",
    "study",
    # Coding
    "coding",
    "programming",
    "dsa",
    "data structures",
    "algorithms",
    "python",
    "java",
    "javascript",
    "c++",
    "react",
    "node",
    "web development",
    # AI / ML
    "machine learning",
    "deep learning",
    "artificial intelligence",
    "generative ai",
    "llm",
    "nlp",
    # Maths
    "mathematics",
    "maths",
    "algebra",
    "calculus",
    "geometry",
    "trigonometry",
    # Science
    "physics",
    "chemistry",
    "biology",
    # Exams
    "jee",
    "neet",
    "upsc",
    "gate",
    "banking",
    "ssc",
)

SKIPPED_VIDEO_TITLES: frozenset[str] = frozenset({"deleted video", "private video"})


def is_educational(title: str, description: str = "") -> bool:
    """Return True only if title or description matches the existing educational keywords."""
    combined = f"{title or ''} {description or ''}".lower()
    return any(keyword in combined for keyword in EDUCATION_KEYWORDS)


def is_playable_title(title: str) -> bool:
    """Return False for empty, deleted, or private YouTube playlist entries."""
    cleaned = (title or "").strip().lower()
    return bool(cleaned) and cleaned not in SKIPPED_VIDEO_TITLES
