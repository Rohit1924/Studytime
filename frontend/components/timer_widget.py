"""Calm, minimal live Study Timer widget (single source of truth for heartbeats)."""

import time

import streamlit as st

from api_client import (
    APIError,
    clear_stats_cache,
    pause_study_session,
    resume_study_session,
    send_heartbeat,
    start_study_session,
)
from state import end_active_timer, format_clock


def ensure_timer_started(
    target_key: str,
    playlist_id: int | None = None,
    video_id: int | None = None,
    one_shot_id: int | None = None,
) -> None:
    """Start a backend study session for the active video if not already running."""
    if (
        st.session_state.study_session_id is not None
        and st.session_state.study_target_key == target_key
    ):
        return

    if st.session_state.study_session_finished:
        if st.session_state.study_target_key == target_key:
            return
        end_active_timer()
    elif st.session_state.study_session_id is not None:
        end_active_timer()

    try:
        data = start_study_session(
            playlist_id=playlist_id,
            video_id=video_id,
            one_shot_id=one_shot_id,
        )
        st.session_state.study_session_id = data.get("session_id")
        st.session_state.study_target_key = target_key
        st.session_state.study_timer_paused = False
        st.session_state.study_session_finished = False
        st.session_state.study_session_seconds = int(data.get("seconds", 0))
        st.session_state.last_study_heartbeat = time.time()
    except APIError:
        st.session_state.study_session_id = None


def render_live_timer(key_suffix: str) -> None:
    """Render a calm, readable study timer card with Pause, Resume, and Finish."""

    @st.fragment(run_every="1s")
    def _timer_fragment():
        session_id = st.session_state.study_session_id
        paused = st.session_state.study_timer_paused
        finished = st.session_state.study_session_finished
        running = session_id is not None and not paused
        base_seconds = int(st.session_state.study_session_seconds or 0)

        if running:
            elapsed = max(0, int(time.time() - st.session_state.last_study_heartbeat))
            display_seconds = base_seconds + elapsed
            if elapsed >= 30:
                try:
                    hb = send_heartbeat(session_id, playing=True)
                    if hb.get("success"):
                        st.session_state.study_session_seconds = int(
                            hb.get("seconds", display_seconds)
                        )
                        st.session_state.last_study_heartbeat = time.time()
                        display_seconds = st.session_state.study_session_seconds
                        clear_stats_cache()
                except APIError:
                    pass
        else:
            display_seconds = base_seconds

        card_cls = "timer-calm timer-calm-paused" if paused else "timer-calm"
        status_text = (
            "● PAUSED"
            if paused
            else ("● FOCUS SESSION" if running else "SESSION SAVED")
        )
        hint_text = (
            "Timer frozen — resume when ready"
            if paused
            else (
                "Auto-saves every 30 seconds"
                if running
                else ("Session saved for this video" if finished else "Click Resume or open a video")
            )
        )

        st.markdown(
            f'<div class="{card_cls}">'
            f'<div class="timer-calm-label">{status_text}</div>'
            f'<div class="timer-calm-clock">{format_clock(display_seconds)}</div>'
            f'<div class="timer-calm-hint">{hint_text}</div>'
            f"</div>",
            unsafe_allow_html=True,
        )

        if session_id is None:
            return

        b1, b2 = st.columns(2, gap="small")
        with b1:
            if paused:
                if st.button("Resume", key=f"timer_resume_{key_suffix}", type="primary", use_container_width=True):
                    try:
                        data = resume_study_session(session_id)
                        st.session_state.study_session_seconds = int(data.get("seconds", base_seconds))
                        st.session_state.last_study_heartbeat = time.time()
                        st.session_state.study_timer_paused = False
                        st.rerun()
                    except APIError as exc:
                        st.error(exc.message)
            else:
                if st.button("Pause", key=f"timer_pause_{key_suffix}", use_container_width=True):
                    try:
                        data = pause_study_session(session_id)
                        st.session_state.study_session_seconds = int(data.get("seconds", display_seconds))
                        st.session_state.last_study_heartbeat = time.time()
                        st.session_state.study_timer_paused = True
                        clear_stats_cache()
                        st.rerun()
                    except APIError as exc:
                        st.error(exc.message)
        with b2:
            if st.button("Finish Session", key=f"timer_stop_{key_suffix}", use_container_width=True):
                end_active_timer(mark_finished=True)
                st.toast("Study session saved!")
                st.rerun()

    _timer_fragment()
