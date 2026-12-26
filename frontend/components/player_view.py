"""Full-width YouTube-style distraction-free player orchestrator."""

import streamlit as st

from api_client import (
    APIError,
    clear_library_cache,
    get_playlist_videos,
    set_oneshot_watched,
    set_video_watched,
)
from components.notepad_widget import render_side_notepad
from components.timer_widget import ensure_timer_started, render_live_timer
from components.up_next_widget import render_up_next
from state import close_player, open_playlist_player, safe_text


def _render_topbar(title: str, meta_html: str) -> None:
    col_back, col_info = st.columns([1.15, 5.85], gap="small")
    with col_back:
        if st.button("← Back to Library", key="player_back_btn", use_container_width=True):
            close_player()
    with col_info:
        st.markdown(
            f'<div class="player-topbar">'
            f'<div><div class="player-course-name">{safe_text(title)}</div>'
            f'<div class="player-course-meta">{meta_html}</div></div>'
            f"</div>",
            unsafe_allow_html=True,
        )
    st.write("")


def _toggle_watched(
    is_watched: bool,
    key: str,
    on_update,
    done_label: str = "✓ Completed (Undo)",
    todo_label: str = "✓ Mark Completed",
) -> None:
    btn_label = done_label if is_watched else todo_label
    btn_type = "secondary" if is_watched else "primary"
    next_val = 0 if is_watched else 1
    if st.button(btn_label, key=f"watch_toggle_{key}", type=btn_type, use_container_width=True):
        try:
            on_update(next_val)
            clear_library_cache()
            st.rerun()
        except APIError as exc:
            st.error(exc.message)


def _render_oneshot_player(item: dict) -> None:
    oid = item["id"]
    title = item.get("title", "One-Shot Lecture")
    url = item.get("url", f"https://www.youtube.com/watch?v={item.get('video_id', '')}")
    channel = item.get("channel_title", "YouTube")
    duration = item.get("duration_label", "")
    is_watched = int(item.get("watched", 0) or 0) == 1

    meta = f"One-Shot Lecture • {safe_text(channel)}"
    if duration:
        meta += f" • ⏱ {safe_text(duration)}"
    meta += f' • <a href="{safe_text(url)}" target="_blank">Open on YouTube ↗</a>'
    _render_topbar(f"🎯 {title}", meta)

    ensure_timer_started(target_key=f"one_shot:{oid}", one_shot_id=oid)

    video_col, side_col = st.columns([1.9, 1.0], gap="large")
    with video_col:
        st.video(url)
        st.markdown(f'<div class="player-video-title">{safe_text(title)}</div>', unsafe_allow_html=True)

        a1, a2 = st.columns([1.4, 2.6])
        with a1:
            def _update_os(val: int) -> None:
                set_oneshot_watched(oid, val)
                item["watched"] = val
                st.session_state.selected_oneshot = item

            _toggle_watched(is_watched, f"os_{oid}", _update_os)
        with a2:
            if is_watched:
                st.markdown('<span class="pill pill-green" style="margin-top:8px;">Completed ✓</span>', unsafe_allow_html=True)

        desc = (item.get("description") or "").strip()
        if desc:
            with st.expander("About this lecture", expanded=False):
                st.write(desc)

    with side_col:
        render_live_timer(f"os_{oid}")
        render_side_notepad("one_shot", oid, title)


def _render_playlist_player(playlist_id: int, playlist_name: str) -> None:
    try:
        videos = get_playlist_videos(playlist_id)
    except APIError as exc:
        st.error(exc.message)
        return

    if not videos:
        st.info("This course has no playable lectures yet.")
        return

    selected_id = st.session_state.selected_video.get("id") if st.session_state.selected_video else None
    current_idx = next((i for i, v in enumerate(videos) if v.get("id") == selected_id), 0)
    current = videos[current_idx]
    st.session_state.selected_video = current

    vid_row_id = current["id"]
    vid_title = current["title"]
    vid_url = current["url"]
    is_watched = int(current.get("watched", 0) or 0) == 1
    watched_count = sum(1 for v in videos if v.get("watched") == 1)
    pct = round((watched_count / len(videos)) * 100) if videos else 0

    _render_topbar(
        playlist_name,
        f'Lecture {current_idx + 1} of {len(videos)} • {watched_count} completed ({pct}%) • '
        f'<a href="{safe_text(vid_url)}" target="_blank">Watch on YouTube ↗</a>',
    )

    ensure_timer_started(
        target_key=f"playlist_video:{vid_row_id}",
        playlist_id=playlist_id,
        video_id=vid_row_id,
    )

    # Full-width balanced 2-column YouTube/Udemy layout
    video_col, side_col = st.columns([1.9, 1.0], gap="large")

    with video_col:
        st.video(vid_url)
        st.markdown(f'<div class="player-video-title">{safe_text(vid_title)}</div>', unsafe_allow_html=True)

        # Clean 1-row lecture control bar
        btn_watch, btn_prev, btn_next = st.columns([1.6, 1.0, 1.15], gap="small")
        with btn_watch:
            def _update_pv(val: int) -> None:
                set_video_watched(vid_row_id, val)
                current["watched"] = val
                st.session_state.selected_video = current

            _toggle_watched(is_watched, f"pv_{vid_row_id}", _update_pv)
        with btn_prev:
            has_prev = current_idx > 0
            if st.button("← Previous", key=f"prev_btn_{vid_row_id}", disabled=not has_prev, use_container_width=True):
                open_playlist_player(playlist_id, playlist_name, videos, start_video=videos[current_idx - 1])
        with btn_next:
            has_next = current_idx + 1 < len(videos)
            if st.button("Next Lecture →", key=f"next_btn_{vid_row_id}", disabled=not has_next, use_container_width=True):
                open_playlist_player(playlist_id, playlist_name, videos, start_video=videos[current_idx + 1])

        st.write("")
        # Playlist directly beneath the video (clean YouTube / Udemy tabs!)
        tab_list, tab_overview = st.tabs([
            f"📋 Course Lectures ({len(videos)})",
            "📈 Progress Overview",
        ])
        with tab_list:
            render_up_next(playlist_id, playlist_name, videos, vid_row_id)
        with tab_overview:
            st.progress(max(0.0, min(watched_count / len(videos), 1.0)))
            o1, o2, o3 = st.columns(3)
            o1.metric("Total Lectures", len(videos))
            o2.metric("Completed", watched_count)
            o3.metric("Remaining", len(videos) - watched_count)
            next_unwatched = next((v for v in videos if v.get("watched", 0) == 0), None)
            if next_unwatched and next_unwatched["id"] != vid_row_id:
                if st.button("▶ Jump to Next Unwatched Lecture", type="primary", key=f"jump_unw_{playlist_id}"):
                    open_playlist_player(playlist_id, playlist_name, videos, start_video=next_unwatched)

    with side_col:
        render_live_timer(f"pv_{vid_row_id}")
        render_side_notepad("playlist_video", vid_row_id, vid_title)


def render_player_view() -> None:
    if st.session_state.selected_oneshot is not None:
        _render_oneshot_player(st.session_state.selected_oneshot)
    else:
        _render_playlist_player(
            st.session_state.selected_playlist,
            st.session_state.selected_playlist_name,
        )
