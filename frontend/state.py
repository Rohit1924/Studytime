"""Streamlit session state and formatting helpers."""

import html
import time
import uuid

import streamlit as st

from api_client import APIError, clear_stats_cache, stop_study_session

DEFAULTS = {
    "active_page": "Discover",
    "selected_playlist": None,
    "selected_playlist_name": "Study Playlist",
    "selected_video": None,
    "selected_oneshot": None,
    "show_all_videos": False,
    "show_all_saved_playlists": False,
    "discover_mode": "Playlists",
    "discover_playlists_results": [],
    "discover_oneshots_results": [],
    "discover_last_cached": None,
    "discover_last_query": "",
    "discover_results_context": None,
    "study_session_id": None,
    "study_target_key": None,
    "study_timer_paused": False,
    "study_session_finished": False,
    "study_session_seconds": 0,
    "last_study_heartbeat": 0.0,
    "visit_logged": False,
    "loaded_note_key": None,
    "note_updated_at": None,
    "browser_owner_key": None,
}


def init_state() -> None:
    for key, value in DEFAULTS.items():
        if key not in st.session_state:
            st.session_state[key] = value
    if "visitor_id" not in st.session_state:
        st.session_state.visitor_id = uuid.uuid4().hex


def safe_text(value: str) -> str:
    """Decode YouTube HTML entities (like &amp;), then safely escape for HTML."""
    return html.escape(html.unescape(str(value or "")))


def format_study_time(seconds: int | float) -> str:
    total = max(0, int(seconds or 0))
    hours = total // 3600
    minutes = (total % 3600) // 60
    secs = total % 60
    if hours:
        return f"{hours}h {minutes:02d}m {secs:02d}s"
    if minutes:
        return f"{minutes}m {secs:02d}s"
    return f"{secs}s"


def format_clock(seconds: int | float) -> str:
    """Clean tabular clock format (MM:SS or HH:MM:SS) for the calm timer."""
    total = max(0, int(seconds or 0))
    hours = total // 3600
    minutes = (total % 3600) // 60
    secs = total % 60
    if hours:
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
    return f"{minutes:02d}:{secs:02d}"


def thumbnail_for_video(video_id: str | None) -> str | None:
    if not video_id:
        return None
    return f"https://i.ytimg.com/vi/{video_id}/mqdefault.jpg"


def end_active_timer(mark_finished: bool = False) -> None:
    """Stop and persist the currently running/paused study session safely."""
    session_id = st.session_state.study_session_id
    if session_id:
        try:
            data = stop_study_session(session_id)
            st.session_state.study_session_seconds = int(data.get("seconds", 0))
        except APIError:
            pass
        clear_stats_cache()

    st.session_state.study_session_id = None
    if not mark_finished:
        st.session_state.study_target_key = None
    st.session_state.study_session_finished = mark_finished
    st.session_state.study_timer_paused = False
    st.session_state.last_study_heartbeat = 0.0


def open_playlist_player(
    playlist_id: int,
    playlist_name: str,
    videos: list[dict],
    start_video: dict | None = None,
) -> None:
    end_active_timer()
    st.session_state.selected_oneshot = None
    st.session_state.selected_playlist = playlist_id
    st.session_state.selected_playlist_name = playlist_name or "Study Playlist"
    st.session_state.selected_video = start_video or (videos[0] if videos else None)
    st.session_state.show_all_videos = False
    st.session_state.loaded_note_key = None
    st.rerun()


def open_oneshot_player(oneshot: dict) -> None:
    end_active_timer()
    st.session_state.selected_playlist = None
    st.session_state.selected_video = None
    st.session_state.selected_oneshot = oneshot
    st.session_state.loaded_note_key = None
    st.rerun()


def close_player() -> None:
    end_active_timer()
    st.session_state.selected_playlist = None
    st.session_state.selected_video = None
    st.session_state.selected_oneshot = None
    st.session_state.show_all_videos = False
    st.session_state.loaded_note_key = None
    st.rerun()
