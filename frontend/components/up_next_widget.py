"""Clean YouTube/Udemy-style lecture list positioned directly beneath the video."""

import streamlit as st

from state import open_playlist_player, safe_text, thumbnail_for_video


def render_up_next(
    playlist_id: int,
    playlist_name: str,
    videos: list[dict],
    current_id: int,
    visible_limit: int = 10,
) -> None:
    shown = videos if st.session_state.show_all_videos else videos[:visible_limit]

    for idx, video in enumerate(shown, start=1):
        is_current = video.get("id") == current_id
        is_done = int(video.get("watched", 0) or 0) == 1
        title_clean = safe_text(video.get("title", "Lecture"))

        if is_current:
            st.markdown(
                f'<div class="lecture-active">'
                f'<span class="lecture-num">▶ {idx:02d}</span> '
                f'<span class="lecture-title-text"><strong>{title_clean}</strong></span>'
                f' &nbsp;<span class="pill pill-indigo">NOW PLAYING</span>'
                + (' <span class="pill pill-green">Completed</span>' if is_done else "")
                + "</div>",
                unsafe_allow_html=True,
            )
            st.write("")
            continue

        with st.container(border=True):
            c_thumb, c_info, c_btn = st.columns([0.85, 3.6, 0.9], gap="small")
            with c_thumb:
                thumb = thumbnail_for_video(video.get("video_id"))
                if thumb:
                    st.image(thumb, use_container_width=True)
            with c_info:
                status_html = '<span class="pill pill-green">✓ Done</span>' if is_done else ""
                st.markdown(
                    f'<span class="lecture-num">{idx:02d}</span> '
                    f'<span class="lecture-title-text">{title_clean}</span> {status_html}',
                    unsafe_allow_html=True,
                )
            with c_btn:
                if st.button("▶ Play", key=f"upnext_play_{video['id']}", use_container_width=True):
                    open_playlist_player(playlist_id, playlist_name, videos, start_video=video)

    if len(videos) > visible_limit:
        if st.session_state.show_all_videos:
            if st.button("▲ Collapse Lecture List", key=f"upnext_less_{playlist_id}", use_container_width=True):
                st.session_state.show_all_videos = False
                st.rerun()
        else:
            remaining = len(videos) - visible_limit
            if st.button(
                f"▼ Show All {len(videos)} Lectures ({remaining} more)",
                key=f"upnext_more_{playlist_id}",
                use_container_width=True,
            ):
                st.session_state.show_all_videos = True
                st.rerun()
