"""StudyTime visual system and shared Streamlit styling."""

import streamlit as st

CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=IBM+Plex+Mono:wght@500;600;700&display=swap');

:root {
    --st-primary: #23745f;
    --st-primary-hover: #185b4a;
    --st-violet: #c76c4d;
    --st-sky: #3e7887;
    --st-emerald: #287c64;
    --st-amber: #b57d36;
    --st-rose: #b75043;
    --st-ink: #202a26;
    --st-ink-soft: #42514b;
    --st-muted: #68766f;
    --st-line: #d9e2dd;
    --st-surface: #ffffff;
    --st-bg: #f2f6f3;
    --st-shadow: 0 8px 24px rgba(27, 55, 45, 0.07);
    --st-radius: 8px;
    --st-font: 'DM Sans', sans-serif;
    --st-mono: 'IBM Plex Mono', monospace;
}

html, body, [class*="css"] {
    font-family: var(--st-font);
}

.stApp {
    background-color: var(--st-bg);
    background-image:
        linear-gradient(rgba(35, 116, 95, 0.025) 1px, transparent 1px),
        linear-gradient(90deg, rgba(35, 116, 95, 0.025) 1px, transparent 1px);
    background-size: 32px 32px;
    color: var(--st-ink);
}

.main .block-container {
    max-width: 1280px;
    padding: 1.25rem 1.5rem 3rem;
}

/* Clear modern top brand header */
.brand-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 16px;
    padding: 18px 24px;
    border-radius: var(--st-radius);
    border-bottom: 3px solid #c76c4d;
    background: linear-gradient(110deg, #202a26 0%, #254e40 100%);
    color: #ffffff;
    box-shadow: var(--st-shadow);
    margin-bottom: 10px;
}

.brand-left {
    display: flex;
    align-items: center;
    gap: 14px;
}

.brand-logo {
    width: 42px;
    height: 42px;
    border-radius: 7px;
    background: rgba(255, 255, 255, 0.1);
    border: 1px solid rgba(255, 255, 255, 0.2);
    display: flex;
    align-items: center;
    justify-content: center;
    font-family: var(--st-mono);
    font-size: 0.86rem;
    font-weight: 700;
    flex-shrink: 0;
}

.brand-name {
    font-size: 1.45rem;
    font-weight: 800;
    letter-spacing: 0;
    line-height: 1.1;
    color: #ffffff;
    margin: 0;
}

.brand-tagline {
    font-size: 0.84rem;
    color: rgba(235, 243, 238, 0.84);
    margin: 3px 0 0 0;
    font-weight: 400;
}

.brand-badge {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 7px 10px;
    border-radius: 6px;
    background: rgba(255, 255, 255, 0.08);
    border: 1px solid rgba(255, 255, 255, 0.18);
    color: #ffffff;
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.08em;
    white-space: nowrap;
}

/* Headings */
.section-heading {
    font-size: 1.4rem;
    font-weight: 800;
    color: var(--st-ink);
    margin: 8px 0 2px 0;
    letter-spacing: 0;
}

.section-sub {
    color: var(--st-muted);
    font-size: 0.92rem;
    margin-bottom: 14px;
    line-height: 1.5;
}

/* Bordered cards */
div[data-testid="stVerticalBlockBorderWrapper"] {
    border: 1px solid var(--st-line);
    border-radius: var(--st-radius);
    background: var(--st-surface);
    box-shadow: 0 2px 8px rgba(27, 55, 45, 0.035);
    transition: border-color 0.18s ease, box-shadow 0.18s ease;
}

div[data-testid="stVerticalBlockBorderWrapper"]:hover {
    border-color: rgba(35, 116, 95, 0.34);
    box-shadow: 0 7px 18px rgba(27, 55, 45, 0.07);
}

/* Course card typography */
.card-title {
    font-weight: 700;
    font-size: 0.98rem;
    line-height: 1.4;
    color: var(--st-ink);
    margin-top: 10px;
    min-height: 44px;
    display: -webkit-box;
    -webkit-line-clamp: 2;
    -webkit-box-orient: vertical;
    overflow: hidden;
}

.card-meta {
    color: var(--st-muted);
    font-size: 0.82rem;
    font-weight: 500;
    margin: 6px 0 8px 0;
    line-height: 1.4;
}

.card-meta a {
    color: var(--st-primary-hover);
    text-decoration: none;
    font-weight: 600;
}

.card-meta a:hover {
    text-decoration: underline;
}

/* Pills */
.pill {
    display: inline-flex;
    align-items: center;
    gap: 4px;
    padding: 3px 10px;
    border-radius: 999px;
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.2px;
    margin-right: 6px;
    margin-bottom: 4px;
}

.pill-indigo {
    background: #e7f2ed;
    color: #205e4c;
    border: 1px solid #c9e2d6;
}

.pill-green {
    background: #e8f3ec;
    color: #28664e;
    border: 1px solid #c9e2d2;
}

.pill-amber {
    background: #f8f0df;
    color: #8a5b1d;
    border: 1px solid #ead8b4;
}

.pill-sky {
    background: #e8f1f3;
    color: #315f6b;
    border: 1px solid #c9dfe3;
}

/* KPI stat cards */
.kpi-card {
    background: rgba(255, 255, 255, 0.72);
    border: 1px solid var(--st-line);
    border-radius: var(--st-radius);
    padding: 14px 16px;
    box-shadow: 0 2px 8px rgba(27, 55, 45, 0.035);
    min-height: 102px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
}

.kpi-indigo { border-top: 3px solid #23745f; }
.kpi-violet { border-top: 3px solid #c76c4d; }
.kpi-emerald { border-top: 3px solid #287c64; }
.kpi-sky { border-top: 3px solid #3e7887; }
.kpi-amber { border-top: 3px solid #b57d36; }

.kpi-label {
    font-size: 0.78rem;
    font-weight: 600;
    color: var(--st-muted);
    text-transform: uppercase;
    letter-spacing: 0.06em;
}

.kpi-value {
    font-size: 1.65rem;
    font-weight: 800;
    color: var(--st-ink);
    letter-spacing: 0;
    margin-top: 4px;
    line-height: 1.15;
}

.kpi-foot {
    font-size: 0.76rem;
    color: var(--st-muted);
    margin-top: 4px;
    font-weight: 500;
}

/* Full-width player header bar */
.player-topbar {
    padding: 12px 18px;
    border-radius: var(--st-radius);
    background: #ffffff;
    border: 1px solid var(--st-line);
    border-left: 3px solid var(--st-primary);
    box-shadow: 0 2px 8px rgba(27, 55, 45, 0.035);
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    flex-wrap: wrap;
}

.player-course-name {
    font-size: 1.05rem;
    font-weight: 750;
    color: var(--st-ink);
}

.player-course-meta {
    font-size: 0.82rem;
    color: var(--st-muted);
    margin-top: 2px;
}

.player-course-meta a {
    color: var(--st-primary);
    font-weight: 600;
    text-decoration: none;
}

.player-video-title {
    font-size: 1.32rem;
    font-weight: 800;
    color: var(--st-ink);
    line-height: 1.35;
    letter-spacing: 0;
    margin: 14px 0 8px 0;
}

/* Calm, readable Study Timer card (no harsh flashy box) */
.timer-calm {
    background: linear-gradient(180deg, #ffffff 0%, #edf5f0 100%);
    border: 1px solid #c9ded3;
    border-top: 3px solid var(--st-primary);
    border-radius: var(--st-radius);
    padding: 14px 16px;
    text-align: center;
    margin-bottom: 10px;
}

.timer-calm-paused {
    background: linear-gradient(180deg, #ffffff 0%, #f8f0df 100%);
    border: 1px solid #ead8b4;
    border-top: 3px solid var(--st-amber);
}

.timer-calm-label {
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.08em;
    color: var(--st-primary-hover);
    text-transform: uppercase;
}

.timer-calm-paused .timer-calm-label {
    color: #8a5b1d;
}

.timer-calm-clock {
    font-size: 1.95rem;
    font-family: var(--st-mono);
    font-weight: 700;
    color: var(--st-ink);
    font-variant-numeric: tabular-nums;
    letter-spacing: 0;
    margin: 4px 0 2px 0;
    line-height: 1.1;
}

.timer-calm-hint {
    font-size: 0.74rem;
    color: var(--st-muted);
}

/* Active lecture row in playlist */
.lecture-active {
    padding: 10px 12px;
    border-radius: var(--st-radius);
    background: #e8f2ed;
    border: 1px solid #c9e2d6;
    border-left: 3px solid var(--st-primary);
}

.lecture-num {
    display: inline-block;
    min-width: 24px;
    font-size: 0.78rem;
    font-weight: 700;
    color: var(--st-primary);
}

.lecture-title-text {
    font-size: 0.92rem;
    font-weight: 600;
    color: var(--st-ink);
    line-height: 1.35;
}

/* Progress bar gradient */
div[data-testid="stProgress"] > div > div > div {
    background: linear-gradient(90deg, #23745f 0%, #3e7887 100%) !important;
    border-radius: 999px;
}

div[data-testid="stProgress"] > div > div {
    border-radius: 999px;
    background: #e2e8f0;
}

/* Buttons */
.stButton > button {
    border-radius: 7px;
    font-weight: 600;
    font-size: 0.88rem;
    border: 1px solid #cbd5e1;
    background: #ffffff;
    color: var(--st-ink-soft);
    transition: background-color 0.15s ease, border-color 0.15s ease, color 0.15s ease, box-shadow 0.15s ease;
    white-space: normal;
    min-height: 42px;
}

.stButton > button p {
    white-space: normal !important;
    overflow-wrap: anywhere;
    text-overflow: clip;
}

.stButton > button:hover {
    border-color: var(--st-primary);
    color: var(--st-primary-hover);
    background: #edf5f0;
}

.stButton > button[kind="primary"],
div[data-testid="stFormSubmitButton"] > button[kind="primary"],
div[data-testid="stFormSubmitButton"] > button[kind="primaryFormSubmit"] {
    background: var(--st-primary) !important;
    color: #ffffff !important;
    border: none !important;
    box-shadow: 0 3px 9px rgba(35, 116, 95, 0.18);
}

.stButton > button[kind="primary"]:hover,
div[data-testid="stFormSubmitButton"] > button[kind="primary"]:hover,
div[data-testid="stFormSubmitButton"] > button[kind="primaryFormSubmit"]:hover {
    background: var(--st-primary-hover) !important;
    color: #ffffff !important;
}

/* Clean Tabs (override Streamlit default red underline) */
div[data-baseweb="tab-list"] {
    gap: 4px;
    border-bottom: 1px solid var(--st-line);
}

div[data-baseweb="tab-highlight"] {
    background-color: var(--st-primary) !important;
    height: 2px !important;
    border-radius: 2px !important;
}

button[data-baseweb="tab"] {
    font-weight: 600 !important;
    font-size: 0.9rem !important;
    color: var(--st-muted) !important;
    padding: 8px 14px !important;
}

button[data-baseweb="tab"][aria-selected="true"] {
    color: var(--st-primary-hover) !important;
    border-bottom-color: var(--st-primary) !important;
}

/* Clean rounded thumbnails */
img {
    border-radius: 6px;
}

/* Notepad textarea */
textarea {
    border-radius: 7px !important;
    border: 1px solid var(--st-line) !important;
    background: #ffffff !important;
    color: var(--st-ink) !important;
    font-size: 0.92rem !important;
    line-height: 1.6 !important;
}

textarea:focus {
    border-color: var(--st-primary) !important;
    box-shadow: 0 0 0 3px rgba(35, 116, 95, 0.14) !important;
}

/* Inputs */
div[data-baseweb="input"] > div,
div[data-baseweb="select"] > div {
    border-radius: 7px !important;
    border-color: var(--st-line) !important;
    background: #ffffff !important;
}

/* Empty state card */
.empty-state {
    background: #ffffff;
    border: 1px dashed #a9beb2;
    border-radius: var(--st-radius);
    padding: 26px 24px;
    text-align: center;
}

.empty-state-title {
    font-size: 1.05rem;
    font-weight: 700;
    color: var(--st-ink);
    margin-bottom: 4px;
}

.empty-state-sub {
    font-size: 0.88rem;
    color: var(--st-muted);
}

@media (max-width: 720px) {
    .brand-header {
        flex-direction: column;
        align-items: flex-start;
        padding: 16px 18px;
    }
    .brand-name { font-size: 1.35rem; }
}

@media (max-width: 720px) {
    .main .block-container {
        padding: 0.85rem 1rem 2rem;
    }
    div[data-testid="stHorizontalBlock"] {
        flex-wrap: wrap !important;
        gap: 0.75rem !important;
    }
    div[data-testid="column"] {
        min-width: calc(50% - 0.4rem) !important;
    }
    .brand-header {
        align-items: flex-start;
        gap: 12px;
    }
    .brand-badge {
        white-space: normal;
        text-align: center;
    }
    .player-topbar {
        align-items: flex-start;
    }
}

@media (max-width: 480px) {
    .main .block-container {
        padding: 0.65rem 0.75rem 1.5rem;
    }
    .brand-header {
        flex-direction: row;
        padding: 14px;
    }
    .brand-left {
        gap: 9px;
    }
    .brand-logo {
        width: 36px;
        height: 36px;
    }
    .brand-name {
        font-size: 1.18rem;
    }
    .brand-tagline {
        font-size: 0.76rem;
    }
    .brand-badge {
        padding: 6px;
        font-size: 0.61rem;
    }
    div[data-testid="column"] {
        min-width: 100% !important;
    }
    .stButton > button {
        min-height: 44px;
    }
    .section-heading {
        font-size: 1.2rem;
    }
}
</style>
"""


def inject_styles() -> None:
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)
