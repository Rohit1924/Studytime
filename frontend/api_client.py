"""Clean HTTP client wrapper for StudyTube FastAPI backend."""

import requests
import streamlit as st

from config import API_URL


class APIError(Exception):
    """Readable error returned by the StudyTube backend."""

    def __init__(self, message: str, status_code: int = 0):
        super().__init__(message)
        self.message = message
        self.status_code = status_code


def _extract_error(response: requests.Response) -> str:
    try:
        payload = response.json()
        if isinstance(payload, dict):
            return payload.get("detail") or payload.get("message") or response.text
    except Exception:
        pass
    return f"HTTP {response.status_code}: {response.text}"


def _request(method: str, path: str, timeout: int = 25, **kwargs):
    url = f"{API_URL}{path}"
    try:
        response = requests.request(method, url, timeout=timeout, **kwargs)
    except requests.exceptions.RequestException as exc:
        raise APIError(
            "Cannot reach the backend server. Make sure FastAPI is running."
        ) from exc

    if response.status_code >= 400:
        raise APIError(_extract_error(response), status_code=response.status_code)

    try:
        return response.json()
    except ValueError as exc:
        raise APIError("Backend returned an unexpected response.") from exc


# -----------------------------
# Cached Reads
# -----------------------------

@st.cache_data(ttl=25, show_spinner="Loading your saved courses...")
def _get_playlists_cached() -> list[dict]:
    return _request("GET", "/playlists")


def get_playlists() -> list[dict]:
    return _get_playlists_cached()


@st.cache_data(ttl=25, show_spinner="Loading course lectures...")
def _get_playlist_videos_cached(playlist_id: int) -> list[dict]:
    data = _request("GET", f"/playlists/{playlist_id}/videos")
    return data.get("videos", [])


def get_playlist_videos(playlist_id: int) -> list[dict]:
    return _get_playlist_videos_cached(playlist_id)


@st.cache_data(ttl=25, show_spinner="Loading your saved lectures...")
def _get_oneshots_cached() -> list[dict]:
    return _request("GET", "/oneshots")


def get_oneshots() -> list[dict]:
    return _get_oneshots_cached()


@st.cache_data(ttl=15, show_spinner="Loading your study time...")
def _get_study_stats_cached() -> dict:
    return _request("GET", "/study/stats", timeout=15)


def get_study_stats() -> dict:
    return _get_study_stats_cached()


@st.cache_data(ttl=30, show_spinner="Loading usage insights...")
def get_analytics_summary() -> dict:
    return _request("GET", "/analytics/summary", timeout=15)


def clear_library_cache() -> None:
    _get_playlists_cached.clear()
    _get_playlist_videos_cached.clear()
    _get_oneshots_cached.clear()


def clear_stats_cache() -> None:
    _get_study_stats_cached.clear()
    get_analytics_summary.clear()


# -----------------------------
# Discover (shared server cache)
# -----------------------------

def discover_playlists(query: str, category: str = "All") -> dict:
    return _request("GET", "/discover-playlists", params={"q": query, "category": category}, timeout=35)


def discover_oneshots(query: str, category: str = "All") -> dict:
    return _request("GET", "/discover-oneshots", params={"q": query, "category": category}, timeout=35)


def search_saved_videos(query: str) -> list[dict]:
    data = _request("GET", "/search", params={"q": query}, timeout=15)
    return data.get("videos", [])


# -----------------------------
# Playlists & Videos
# -----------------------------

def add_playlist(name: str, url: str) -> dict:
    return _request("POST", "/add-playlist", json={"name": name, "url": url}, timeout=60)


def set_video_watched(video_id: int, watched: int) -> dict:
    return _request("PUT", f"/videos/{video_id}/watched", params={"watched": int(bool(watched))})


# -----------------------------
# One-Shot Videos
# -----------------------------

def save_oneshot(video_data: dict) -> dict:
    return _request(
        "POST",
        "/oneshots",
        json={
            "video_id": video_data.get("video_id", ""),
            "title": video_data.get("title", ""),
            "channel_title": video_data.get("channel_title", ""),
            "thumbnail": video_data.get("thumbnail", ""),
            "description": video_data.get("description", ""),
            "duration_seconds": int(video_data.get("duration_seconds", 0) or 0),
            "duration_label": video_data.get("duration_label", ""),
        },
    )


def set_oneshot_watched(one_shot_id: int, watched: int) -> dict:
    return _request("PUT", f"/oneshots/{one_shot_id}/watched", params={"watched": int(bool(watched))})


# -----------------------------
# Notes
# -----------------------------

def get_note(target_type: str, target_id: int) -> dict:
    return _request("GET", f"/notes/{target_type}/{target_id}", timeout=15)


def save_note(target_type: str, target_id: int, content: str) -> dict:
    return _request("PUT", f"/notes/{target_type}/{target_id}", json={"content": content}, timeout=15)


# -----------------------------
# Study Timer
# -----------------------------

def start_study_session(
    playlist_id: int | None = None,
    video_id: int | None = None,
    one_shot_id: int | None = None,
) -> dict:
    return _request(
        "POST",
        "/study/start",
        json={"playlist_id": playlist_id, "video_id": video_id, "one_shot_id": one_shot_id},
        timeout=15,
    )


def send_heartbeat(session_id: int, playing: bool = True) -> dict:
    return _request("POST", "/study/heartbeat", json={"session_id": session_id, "playing": bool(playing)}, timeout=10)


def pause_study_session(session_id: int) -> dict:
    return _request("POST", "/study/pause", json={"session_id": session_id}, timeout=10)


def resume_study_session(session_id: int) -> dict:
    return _request("POST", "/study/resume", json={"session_id": session_id}, timeout=10)


def stop_study_session(session_id: int) -> dict:
    return _request("POST", "/study/stop", json={"session_id": session_id}, timeout=10)


# -----------------------------
# Visitor Analytics
# -----------------------------

def record_visit(visitor_id: str) -> dict:
    return _request("POST", "/analytics/visit", json={"visitor_id": visitor_id}, timeout=10)
