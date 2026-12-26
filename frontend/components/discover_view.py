"""Educational discovery view (reuses shared cards.py helpers)."""

import streamlit as st

from api_client import (
    APIError,
    add_playlist,
    clear_library_cache,
    clear_stats_cache,
    discover_oneshots,
    discover_playlists,
    get_playlist_videos,
    save_oneshot,
)
from components.cards import render_attribution_line, render_cache_badge, render_pills
from config import CATEGORY_OPTIONS
from state import open_oneshot_player, open_playlist_player, safe_text


def _render_add_playlist_expander() -> None:
    with st.expander("➕ Add a YouTube Playlist by URL", expanded=False):
        with st.form("manual_add_playlist_form", clear_on_submit=True):
            col1, col2 = st.columns([1.2, 2])
            with col1:
                playlist_name = st.text_input("Playlist Name", placeholder="e.g., DSA Complete Course")
            with col2:
                playlist_url = st.text_input(
                    "YouTube Playlist URL",
                    placeholder="https://www.youtube.com/playlist?list=...",
                )
            submitted = st.form_submit_button("💾 Save Playlist")

        if submitted:
            if not playlist_name.strip() or not playlist_url.strip():
                st.warning("Please enter both a playlist name and a valid YouTube URL.")
                return
            try:
                data = add_playlist(playlist_name.strip(), playlist_url.strip())
                clear_library_cache()
                if data.get("already_exists"):
                    st.info(data.get("message", "Playlist already exists."))
                else:
                    st.success(
                        f"{data.get('message', 'Playlist added')} "
                        f"({data.get('videos_added', 0)} playable videos saved)."
                    )
                    st.rerun()
            except APIError as exc:
                st.error(exc.message)


def _render_result_cards(items: list[dict], mode: str) -> None:
    is_playlist = mode == "Playlists"
    if not items:
        hint = (
            "'Python course', 'JEE Physics', or 'DSA tutorial'"
            if is_playlist
            else "'Python', 'Physics class 12', 'Calculus', or 'DBMS'"
        )
        st.info(f"No educational results matched the filter. Try topics like {hint}.")
        return

    heading = (
        f"🎓 {len(items)} educational playlists found"
        if is_playlist
        else f"🎯 {len(items)} educational one-shot videos found (20+ min)"
    )
    st.markdown(f"#### {heading}")

    for item in items:
        with st.container(border=True):
            col1, col2 = st.columns([1, 3.2], gap="medium")
            with col1:
                if item.get("thumbnail"):
                    st.image(item["thumbnail"], use_container_width=True)
            with col2:
                title = item.get("title", "Untitled")
                url = item.get("url", "")
                st.markdown(f"**{safe_text(title)}**")
                if not is_playlist:
                    pills = [("ONE-SHOT", "pill-indigo")]
                    if item.get("duration_label"):
                        pills.append((f"⏱ {item['duration_label']}", "pill-green"))
                    render_pills(pills)
                render_attribution_line(item.get("channel_title", ""), url)

                desc = (item.get("description") or "").strip()
                if desc:
                    st.caption(desc[:220] + ("..." if len(desc) > 220 else ""))

                if is_playlist:
                    pid = item.get("playlist_id")
                    if pid and st.button("💾 Save & Open Playlist", key=f"disc_pl_{pid}"):
                        try:
                            saved = add_playlist(
                                title, url or f"https://www.youtube.com/playlist?list={pid}"
                            )
                            clear_library_cache()
                            saved_id = saved.get("playlist_id")
                            if saved_id:
                                videos = get_playlist_videos(saved_id)
                                open_playlist_player(saved_id, title, videos)
                        except APIError as exc:
                            st.error(exc.message)
                else:
                    vid = item.get("video_id")
                    if vid and st.button("💾 Save & Watch One-Shot", key=f"disc_os_{vid}"):
                        try:
                            saved = save_oneshot(item)
                            clear_library_cache()
                            if saved.get("oneshot"):
                                open_oneshot_player(saved["oneshot"])
                        except APIError as exc:
                            st.error(exc.message)


def render_discover_view() -> None:
    st.markdown('<div class="section-heading">🔍 Explore Study Content</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-sub">'
        "Find educational playlists and long-form one-shot lectures by topic or subject. "
        "No account needed."
        "</div>",
        unsafe_allow_html=True,
    )
    st.caption("Try a subject, course, or exam: Python, DSA, JEE Physics, NEET Biology, or UPSC.")

    _render_add_playlist_expander()

    mode = st.radio(
        "Content type",
        options=["Playlists", "One-Shot Videos"],
        index=0 if st.session_state.discover_mode == "Playlists" else 1,
        horizontal=True,
        key="discover_mode_radio",
    )
    st.session_state.discover_mode = mode

    with st.form("discover_search_form"):
        col_q, col_cat, col_btn = st.columns([2.4, 1.4, 0.9])
        with col_q:
            query = st.text_input(
                "Study topic",
                value=st.session_state.discover_last_query,
                placeholder="e.g., Python or JEE Physics",
            )
        with col_cat:
            cat_label = st.selectbox(
                "Subject",
                options=list(CATEGORY_OPTIONS.keys()),
            )
        with col_btn:
            submitted = st.form_submit_button("🔍 Search", use_container_width=True)

    if submitted:
        if not query.strip():
            st.warning("Please enter a study topic first.")
        else:
            api_category = CATEGORY_OPTIONS.get(cat_label, "All")
            clean_query = query.strip()
            st.session_state.discover_last_query = clean_query
            st.session_state.discover_playlists_results = []
            st.session_state.discover_oneshots_results = []
            st.session_state.discover_last_cached = None
            st.session_state.discover_results_context = None
            with st.spinner("Finding educational study content..."):
                try:
                    if mode == "Playlists":
                        data = discover_playlists(clean_query, category=api_category)
                        st.session_state.discover_playlists_results = data.get("playlists", [])
                    else:
                        data = discover_oneshots(clean_query, category=api_category)
                        st.session_state.discover_oneshots_results = data.get("videos", [])
                    st.session_state.discover_last_cached = bool(data.get("cached", False))
                    st.session_state.discover_results_context = {
                        "query": clean_query,
                        "category": api_category,
                        "mode": mode,
                    }
                    clear_stats_cache()
                except APIError as exc:
                    st.error(exc.message)

    current_context = {
        "query": query.strip(),
        "category": CATEGORY_OPTIONS.get(cat_label, "All"),
        "mode": mode,
    }
    results_match_current_search = (
        st.session_state.discover_results_context == current_context
    )
    render_cache_badge(
        st.session_state.discover_last_cached if results_match_current_search else None
    )
    st.write("")

    results = []
    if results_match_current_search:
        results = (
            st.session_state.discover_playlists_results
            if mode == "Playlists"
            else st.session_state.discover_oneshots_results
        )
    if results_match_current_search:
        _render_result_cards(results, mode)
