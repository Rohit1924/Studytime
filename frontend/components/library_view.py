"""Polished Study Library view with vibrant course cards and clear action labels."""

import streamlit as st

from api_client import (
    APIError,
    clear_library_cache,
    get_oneshots,
    get_playlist_videos,
    get_playlists,
    remove_playlist,
    search_saved_videos,
)
from components.cards import (
    render_attribution_line,
    render_confirm_delete_button,
    render_pills,
)
from state import (
    open_oneshot_player,
    open_playlist_player,
    safe_text,
    thumbnail_for_video,
)


def _render_kpi(label: str, value: str | int, foot: str, accent: str) -> None:
    st.markdown(
        f'<div class="kpi-card {accent}">'
        f'<div class="kpi-label">{safe_text(label)}</div>'
        f'<div class="kpi-value">{safe_text(str(value))}</div>'
        f'<div class="kpi-foot">{safe_text(foot)}</div>'
        f"</div>",
        unsafe_allow_html=True,
    )


def _render_playlists_grid(playlists: list[dict]) -> None:
    if not playlists:
        st.markdown(
            '<div class="empty-state">'
            '<div class="empty-state-title">Your library is empty</div>'
            '<div class="empty-state-sub">Open <strong>Discover Courses</strong> above to search and save educational playlists.</div>'
            "</div>",
            unsafe_allow_html=True,
        )
        return

    visible = playlists if st.session_state.show_all_saved_playlists else playlists[:6]
    for row_start in range(0, len(visible), 3):
        cols = st.columns(3, gap="medium")
        for col, pl in zip(cols, visible[row_start : row_start + 3]):
            with col:
                pid = pl["id"]
                name = pl.get("name", "Untitled Course")
                total = int(pl.get("video_count", 0) or 0)
                watched = int(pl.get("watched_count", 0) or 0)
                progress = max(0.0, min(float(pl.get("progress", 0.0) or 0.0), 1.0))
                pct = round(progress * 100)
                thumb = thumbnail_for_video(pl.get("thumbnail_video_id"))

                if watched == 0:
                    cta_label = "Start Course"
                elif watched >= total and total > 0:
                    cta_label = "Review Course"
                else:
                    cta_label = "Continue Learning"

                with st.container(border=True):
                    if thumb:
                        st.image(thumb, use_container_width=True)
                    st.markdown(f'<div class="card-title">{safe_text(name)}</div>', unsafe_allow_html=True)
                    st.markdown(
                        f'<div class="card-meta">{total} Lectures • {watched} Completed • <strong>{pct}%</strong></div>',
                        unsafe_allow_html=True,
                    )
                    st.progress(progress)

                    if st.button(cta_label, key=f"lib_open_pl_{pid}", type="primary", use_container_width=True):
                        try:
                            videos = get_playlist_videos(pid)
                            next_unwatched = next((v for v in videos if v.get("watched", 0) == 0), None)
                            open_playlist_player(pid, name, videos, start_video=next_unwatched)
                        except APIError as exc:
                            st.error(exc.message)

                    def _remove_selected_playlist(selected_id: int = pid) -> None:
                        try:
                            remove_playlist(selected_id)
                            clear_library_cache()
                            st.rerun()
                        except APIError as exc:
                            st.error(exc.message)

                    render_confirm_delete_button(
                        f"playlist_{pid}",
                        _remove_selected_playlist,
                        label="Remove Playlist",
                    )

    if len(playlists) > 6:
        st.write("")
        if st.session_state.show_all_saved_playlists:
            if st.button("▲ Show Fewer Courses", key="lib_less_pl", use_container_width=True):
                st.session_state.show_all_saved_playlists = False
                st.rerun()
        else:
            if st.button(
                f"▼ View All Saved Courses ({len(playlists) - 6} more)",
                key="lib_more_pl",
                use_container_width=True,
            ):
                st.session_state.show_all_saved_playlists = True
                st.rerun()


def _render_oneshots_grid(oneshots: list[dict]) -> None:
    if not oneshots:
        st.markdown(
            '<div class="empty-state">'
            '<div class="empty-state-title">No One-Shot Lectures Saved Yet</div>'
            '<div class="empty-state-sub">Switch to <strong>Discover Courses → One-Shot Videos</strong> to save focused 20+ minute revision lectures.</div>'
            "</div>",
            unsafe_allow_html=True,
        )
        return

    for row_start in range(0, len(oneshots), 3):
        cols = st.columns(3, gap="medium")
        for col, item in zip(cols, oneshots[row_start : row_start + 3]):
            with col:
                oid = item["id"]
                title = item.get("title", "One-Shot Lecture")
                thumb = item.get("thumbnail") or thumbnail_for_video(item.get("video_id"))

                with st.container(border=True):
                    if thumb:
                        st.image(thumb, use_container_width=True)
                    st.markdown(f'<div class="card-title">{safe_text(title)}</div>', unsafe_allow_html=True)
                    pills = [("ONE-SHOT", "pill-indigo")]
                    if item.get("duration_label"):
                        pills.append((item["duration_label"], "pill-amber"))
                    if int(item.get("watched", 0) or 0) == 1:
                        pills.append(("Done", "pill-green"))
                    render_pills(pills)
                    render_attribution_line(item.get("channel_title", ""))

                    if st.button("Watch Lecture", key=f"lib_open_os_{oid}", type="primary", use_container_width=True):
                        open_oneshot_player(item)


def _render_quick_search(playlists: list[dict]) -> None:
    query = st.text_input(
        "Quick search inside your saved videos",
        placeholder="Search saved lectures...",
        label_visibility="collapsed",
        key="library_quick_search",
    )
    if not query.strip():
        return

    try:
        matches = search_saved_videos(query.strip())
    except APIError as exc:
        st.error(exc.message)
        return

    st.markdown(f"#### Saved Lecture Matches ({len(matches)})")
    if not matches:
        st.caption("No saved lectures match that keyword.")
    else:
        playlist_names = {p["id"]: p["name"] for p in playlists}
        for v in matches[:15]:
            with st.container(border=True):
                c1, c2 = st.columns([4, 1])
                with c1:
                    badge = "✓ " if v.get("watched") == 1 else ""
                    st.markdown(f"**{badge}{safe_text(v['title'])}**")
                    st.caption(f"Course: {playlist_names.get(v['playlist_id'], 'Saved Course')}")
                with c2:
                    if st.button("Watch", key=f"qs_play_{v['id']}", type="primary", use_container_width=True):
                        vids = get_playlist_videos(v["playlist_id"])
                        open_playlist_player(
                            v["playlist_id"],
                            playlist_names.get(v["playlist_id"], "Study Course"),
                            vids,
                            start_video=v,
                        )
    st.divider()


def render_library_view() -> None:
    st.markdown('<div class="section-heading">Study Library</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-sub">'
        "Saved courses, one-shot lectures, and learning progress in this browser."
        "</div>",
        unsafe_allow_html=True,
    )

    try:
        playlists = get_playlists()
        oneshots = get_oneshots()
    except APIError as exc:
        st.error(exc.message)
        return

    total_videos = sum(int(p.get("video_count", 0) or 0) for p in playlists)
    watched_videos = sum(int(p.get("watched_count", 0) or 0) for p in playlists)
    overall_pct = round((watched_videos / total_videos) * 100) if total_videos else 0

    k1, k2, k3, k4 = st.columns(4, gap="medium")
    with k1:
        _render_kpi("Saved Courses", len(playlists), "Playlists in library", "kpi-indigo")
    with k2:
        _render_kpi("Total Lectures", total_videos, "Ready to watch", "kpi-sky")
    with k3:
        _render_kpi("Completed", watched_videos, f"{overall_pct}% overall progress", "kpi-emerald")
    with k4:
        _render_kpi("One-Shot Videos", len(oneshots), "Long-form revision", "kpi-violet")

    st.write("")
    _render_quick_search(playlists)

    st.markdown('<div class="section-heading" style="font-size:1.18rem;">Saved Study Courses</div>', unsafe_allow_html=True)
    st.write("")
    _render_playlists_grid(playlists)

    st.write("")
    st.divider()
    st.markdown('<div class="section-heading" style="font-size:1.18rem;">Saved One-Shot Lectures</div>', unsafe_allow_html=True)
    st.write("")
    _render_oneshots_grid(oneshots)
