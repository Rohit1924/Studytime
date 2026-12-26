"""Reusable UI building blocks shared across Discover and Library views."""

from collections.abc import Callable

import streamlit as st

from state import safe_text


def render_pills(items: list[tuple[str, str]]) -> None:
    """Render compact colored pill badges: [(label, color_class), ...]."""
    if not items:
        return
    html = "".join(
        f'<span class="pill {color}">{safe_text(label)}</span>'
        for label, color in items
    )
    st.markdown(html, unsafe_allow_html=True)


def render_attribution_line(channel: str, youtube_url: str = "", link_label: str = "Open on YouTube ↗") -> None:
    """Render channel attribution with optional direct YouTube link (ToS compliance)."""
    link_html = (
        f' &nbsp;•&nbsp; <a href="{safe_text(youtube_url)}" target="_blank">{safe_text(link_label)}</a>'
        if youtube_url
        else ""
    )
    st.markdown(
        f'<div class="card-meta">👤 {safe_text(channel or "Unknown channel")}{link_html}</div>',
        unsafe_allow_html=True,
    )


def render_cache_badge(cached_flag: bool | None) -> None:
    """Show whether the last search came from server cache or live YouTube API."""
    if cached_flag is True:
        render_pills([
            ("⚡ Instant server cache — API quota saved", "pill-green"),
            ("Educational filter active", "pill-indigo"),
        ])
    elif cached_flag is False:
        render_pills([
            ("🌐 Fresh from YouTube (cached for future searches)", "pill-amber"),
            ("Educational filter active", "pill-indigo"),
        ])


def render_confirm_delete_button(
    item_key: str,
    on_confirm: Callable[[], None],
    label: str = "🗑️ Remove",
) -> None:
    """Reusable two-step delete button (prevents accidental deletions)."""
    confirm_key = f"confirm_del_{item_key}"
    if not st.session_state.get(confirm_key, False):
        if st.button(label, key=f"del_btn_{item_key}", use_container_width=True):
            st.session_state[confirm_key] = True
            st.rerun()
        return

    c1, c2 = st.columns(2)
    with c1:
        if st.button("Confirm", key=f"del_yes_{item_key}", use_container_width=True):
            st.session_state[confirm_key] = False
            on_confirm()
    with c2:
        if st.button("Cancel", key=f"del_no_{item_key}", use_container_width=True):
            st.session_state[confirm_key] = False
            st.rerun()
