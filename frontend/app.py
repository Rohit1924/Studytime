"""StudyTime — focused learning, study sessions, and progress."""

import uuid

import streamlit as st
import streamlit.components.v1 as components

from api_client import APIError, record_visit
from components.dashboard_view import render_dashboard_view
from components.discover_view import render_discover_view
from components.library_view import render_library_view
from components.player_view import render_player_view
from state import end_active_timer, init_state
from styles import inject_styles

st.set_page_config(
    page_title="StudyTime — Focused Learning",
    page_icon="🎓",
    layout="wide",
)

init_state()
inject_styles()

owner_key = ""
try:
    owner_key = st.context.cookies.get("studytime_browser_owner") or ""
except Exception:
    owner_key = ""
if not owner_key:
    owner_key = uuid.uuid4().hex
components.html(
    f"<script>document.cookie='studytime_browser_owner={owner_key}; Path=/; Max-Age=31536000; SameSite=Lax'; localStorage.setItem('studytime_browser_owner', '{owner_key}')</script>",
    height=0,
)
st.session_state.browser_owner_key = owner_key

# Anonymous daily visit tracking once per browser session.
if not st.session_state.visit_logged:
    try:
        record_visit(st.session_state.visitor_id)
        st.session_state.visit_logged = True
    except APIError:
        pass

# Product identity and shared-demo status.
st.markdown(
    """
    <div class="brand-header">
        <div class="brand-left">
            <div class="brand-logo">ST</div>
            <div>
                <div class="brand-name">StudyTime</div>
                <div class="brand-tagline">Focused learning, measured progress.</div>
            </div>
        </div>
        <div class="brand-badge">PRIVATE STUDENT LIBRARY</div>
    </div>
    """,
    unsafe_allow_html=True,
)


# Dedicated full-width Player view when watching a course or one-shot
if st.session_state.selected_playlist is not None or st.session_state.selected_oneshot is not None:
    render_player_view()
    st.stop()

# Public navigation
nav_cols = st.columns(3, gap="small")
pages = [
    ("My Library", "My Library"),
    ("Discover", "Discover Courses"),
    ("Study Time & Stats", "Study Analytics"),
]

for col, (page_key, label) in zip(nav_cols[:3], pages):
    with col:
        btn_type = "primary" if st.session_state.active_page == page_key else "secondary"
        if st.button(label, key=f"nav_{page_key}", type=btn_type, use_container_width=True):
            if st.session_state.study_session_id:
                end_active_timer()
            st.session_state.active_page = page_key
            st.rerun()

st.write("")

if st.session_state.active_page == "Discover":
    render_discover_view()
elif st.session_state.active_page == "Study Time & Stats":
    render_dashboard_view()
else:
    render_library_view()
