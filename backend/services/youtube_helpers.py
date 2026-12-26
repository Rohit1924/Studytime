"""Pure helper functions for YouTube URLs, durations, thumbnails, and queries."""

import html
import re
from urllib.parse import parse_qs, urlparse

_ISO_DURATION_RE = re.compile(
    r"^PT(?:(?P<hours>\d+)H)?(?:(?P<minutes>\d+)M)?(?:(?P<seconds>\d+)S)?$"
)


def clean_text(value: str) -> str:
    """Decode HTML entities returned by YouTube API (e.g., &amp; -> &) and trim."""
    return html.unescape(str(value or "")).strip()


def extract_playlist_id(url: str) -> str | None:
    """Extract YouTube playlist ID from a playlist or watch URL."""
    try:
        parsed = urlparse((url or "").strip())
    except Exception:
        return None
    values = parse_qs(parsed.query).get("list")
    if values and values[0].strip():
        return values[0].strip()
    return None


def parse_iso_duration(iso_value: str) -> int:
    """Convert YouTube ISO-8601 duration (e.g., PT2H15M30S) into total seconds."""
    if not iso_value:
        return 0
    match = _ISO_DURATION_RE.match(iso_value)
    if not match:
        return 0
    hours = int(match.group("hours") or 0)
    minutes = int(match.group("minutes") or 0)
    seconds = int(match.group("seconds") or 0)
    return hours * 3600 + minutes * 60 + seconds


def format_duration_label(total_seconds: int) -> str:
    """Format duration seconds as a compact readable string (e.g., 2h 15m)."""
    total = max(0, int(total_seconds or 0))
    hours = total // 3600
    minutes = (total % 3600) // 60
    seconds = total % 60
    if hours > 0:
        return f"{hours}h {minutes:02d}m"
    if minutes > 0:
        return f"{minutes}m"
    return f"{seconds}s"


def pick_thumbnail(snippet: dict) -> str:
    """Choose the best available thumbnail URL from a YouTube snippet."""
    thumbs = snippet.get("thumbnails", {})
    for key in ("medium", "high", "default"):
        url = thumbs.get(key, {}).get("url")
        if url:
            return url
    return ""


def build_search_query(query: str, category: str = "", one_shot: bool = False) -> str:
    """Build a clean search query without duplicating terms."""
    parts: list[str] = []
    clean_cat = (category or "").strip()
    if clean_cat and clean_cat.lower() != "all":
        parts.append(clean_cat)
    clean_q = (query or "").strip()
    if clean_q:
        parts.append(clean_q)
    if one_shot and "one shot" not in clean_q.lower() and "oneshot" not in clean_q.lower():
        parts.append("one shot")
    return " ".join(parts).strip()
