"""Clean, designer-grade UI styles for StudyTube."""

import streamlit as st

CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

:root {
    --st-primary: #4f46e5;
    --st-primary-hover: #4338ca;
    --st-violet: #7c3aed;
    --st-sky: #0284c7;
    --st-emerald: #059669;
    --st-amber: #d97706;
    --st-rose: #e11d48;
    --st-ink: #0f172a;
    --st-ink-soft: #334155;
    --st-muted: #64748b;
    --st-line: #e2e8f0;
    --st-surface: #ffffff;
    --st-bg: #f6f8fc;
}

html, body, [class*="css"] {
    font-family: 'Inter', ui-sans-serif, system-ui, -apple-system, sans-serif;
}

.stApp {
    background:
        radial-gradient(circle at 0% 0%, rgba(79, 70, 229, 0.08), transparent 28%),
        radial-gradient(circle at 100% 0%, rgba(14, 165, 233, 0.07), transparent 26%),
        radial-gradient(circle at 50% 100%, rgba(124, 58, 237, 0.05), transparent 32%),
        var(--st-bg);
    color: var(--st-ink);
}

.main .block-container {
    max-width: 1440px;
    padding-top: 1.1rem;
    padding-bottom: 3rem;
}

/* Clear modern top brand header */
.brand-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 16px;
    padding: 18px 26px;
    border-radius: 20px;
    background: linear-gradient(125deg, #1e1b4b 0%, #3730a3 52%, #4f46e5 100%);
    color: #ffffff;
    box-shadow: 0 12px 28px rgba(49, 46, 129, 0.16);
    margin-bottom: 14px;
}

.brand-left {
    display: flex;
    align-items: center;
    gap: 14px;
}

.brand-logo {
    width: 46px;
    height: 46px;
    border-radius: 14px;
    background: rgba(255, 255, 255, 0.16);
    border: 1px solid rgba(255, 255, 255, 0.25);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 1.45rem;
    flex-shrink: 0;
}

.brand-name {
    font-size: 1.55rem;
    font-weight: 800;
    letter-spacing: -0.5px;
    line-height: 1.1;
    color: #ffffff;
    margin: 0;
}

.brand-tagline {
    font-size: 0.88rem;
    color: rgba(224, 231, 255, 0.92);
    margin: 3px 0 0 0;
    font-weight: 400;
}

.brand-badge {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 7px 13px;
    border-radius: 999px;
    background: rgba(255, 255, 255, 0.14);
    border: 1px solid rgba(255, 255, 255, 0.22);
    color: #ffffff;
    font-size: 0.8rem;
    font-weight: 600;
    white-space: nowrap;
}

/* Headings */
.section-heading {
    font-size: 1.4rem;
    font-weight: 800;
    color: var(--st-ink);
    margin: 8px 0 2px 0;
    letter-spacing: -0.35px;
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
    border-radius: 16px;
    background: var(--st-surface);
    box-shadow: 0 2px 10px rgba(15, 23, 42, 0.035);
    transition: border-color 0.18s ease, box-shadow 0.18s ease, transform 0.18s ease;
}

div[data-testid="stVerticalBlockBorderWrapper"]:hover {
    border-color: rgba(79, 70, 229, 0.30);
    box-shadow: 0 10px 24px rgba(15, 23, 42, 0.065);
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
    color: var(--st-primary);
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
    background: #eef2ff;
    color: #4338ca;
    border: 1px solid #c7d2fe;
}

.pill-green {
    background: #ecfdf5;
    color: #047857;
    border: 1px solid #a7f3d0;
}

.pill-amber {
    background: #fffbeb;
    color: #b45309;
    border: 1px solid #fde68a;
}

.pill-sky {
    background: #f0f9ff;
    color: #0369a1;
    border: 1px solid #bae6fd;
}

/* KPI stat cards */
.kpi-card {
    background: #ffffff;
    border: 1px solid var(--st-line);
    border-radius: 16px;
    padding: 16px 18px;
    box-shadow: 0 2px 10px rgba(15, 23, 42, 0.03);
    min-height: 108px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
}

.kpi-indigo { border-top: 4px solid #4f46e5; }
.kpi-violet { border-top: 4px solid #7c3aed; }
.kpi-emerald { border-top: 4px solid #10b981; }
.kpi-sky { border-top: 4px solid #0ea5e9; }
.kpi-amber { border-top: 4px solid #f59e0b; }

.kpi-label {
    font-size: 0.78rem;
    font-weight: 600;
    color: var(--st-muted);
    text-transform: uppercase;
    letter-spacing: 0.4px;
}

.kpi-value {
    font-size: 1.65rem;
    font-weight: 800;
    color: var(--st-ink);
    letter-spacing: -0.5px;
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
    border-radius: 14px;
    background: #ffffff;
    border: 1px solid var(--st-line);
    border-left: 4px solid var(--st-primary);
    box-shadow: 0 2px 8px rgba(15, 23, 42, 0.03);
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
    letter-spacing: -0.3px;
    margin: 14px 0 8px 0;
}

/* Calm, readable Study Timer card (no harsh flashy box) */
.timer-calm {
    background: linear-gradient(180deg, #ffffff 0%, #f5f7ff 100%);
    border: 1px solid #c7d2fe;
    border-top: 4px solid #4f46e5;
    border-radius: 16px;
    padding: 14px 16px;
    text-align: center;
    margin-bottom: 10px;
}

.timer-calm-paused {
    background: linear-gradient(180deg, #ffffff 0%, #fffbeb 100%);
    border: 1px solid #fde68a;
    border-top: 4px solid #f59e0b;
}

.timer-calm-label {
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.6px;
    color: #4338ca;
    text-transform: uppercase;
}

.timer-calm-paused .timer-calm-label {
    color: #b45309;
}

.timer-calm-clock {
    font-size: 1.95rem;
    font-weight: 800;
    color: var(--st-ink);
    font-variant-numeric: tabular-nums;
    letter-spacing: -0.5px;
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
    border-radius: 12px;
    background: #eef2ff;
    border: 1px solid #a5b4fc;
    border-left: 4px solid #4f46e5;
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
    background: linear-gradient(90deg, #4f46e5 0%, #7c3aed 100%) !important;
    border-radius: 999px;
}

div[data-testid="stProgress"] > div > div {
    border-radius: 999px;
    background: #e2e8f0;
}

/* Buttons */
.stButton > button {
    border-radius: 10px;
    font-weight: 600;
    font-size: 0.88rem;
    border: 1px solid #cbd5e1;
    background: #ffffff;
    color: var(--st-ink-soft);
    transition: all 0.15s ease;
    white-space: nowrap;
    min-height: 40px;
}

.stButton > button:hover {
    border-color: #6366f1;
    color: #3730a3;
    background: #f5f7ff;
}

.stButton > button[kind="primary"],
div[data-testid="stFormSubmitButton"] > button[kind="primary"],
div[data-testid="stFormSubmitButton"] > button[kind="primaryFormSubmit"] {
    background: linear-gradient(135deg, #4f46e5 0%, #6d28d9 100%) !important;
    color: #ffffff !important;
    border: none !important;
    box-shadow: 0 5px 14px rgba(79, 70, 229, 0.22);
}

.stButton > button[kind="primary"]:hover,
div[data-testid="stFormSubmitButton"] > button[kind="primary"]:hover,
div[data-testid="stFormSubmitButton"] > button[kind="primaryFormSubmit"]:hover {
    background: linear-gradient(135deg, #4338ca 0%, #5b21b6 100%) !important;
    color: #ffffff !important;
}

/* Clean Tabs (override Streamlit default red underline) */
div[data-baseweb="tab-list"] {
    gap: 8px;
    border-bottom: 1px solid var(--st-line);
}

div[data-baseweb="tab-highlight"] {
    background-color: #4f46e5 !important;
    height: 3px !important;
    border-radius: 999px !important;
}

button[data-baseweb="tab"] {
    font-weight: 600 !important;
    font-size: 0.9rem !important;
    color: var(--st-muted) !important;
    padding: 8px 14px !important;
}

button[data-baseweb="tab"][aria-selected="true"] {
    color: var(--st-primary) !important;
    border-bottom-color: var(--st-primary) !important;
}

/* Clean rounded thumbnails */
img {
    border-radius: 10px;
}

/* Notepad textarea */
textarea {
    border-radius: 12px !important;
    border: 1px solid #cbd5e1 !important;
    background: #fcfdff !important;
    color: var(--st-ink) !important;
    font-size: 0.92rem !important;
    line-height: 1.6 !important;
}

textarea:focus {
    border-color: #6366f1 !important;
    box-shadow: 0 0 0 3px rgba(99, 102, 241, 0.12) !important;
}

/* Inputs */
div[data-baseweb="input"] > div,
div[data-baseweb="select"] > div {
    border-radius: 10px !important;
    border-color: #cbd5e1 !important;
    background: #ffffff !important;
}

/* Empty state card */
.empty-state {
    background: linear-gradient(135deg, #f8fafc 0%, #eef2ff 100%);
    border: 1px dashed #a5b4fc;
    border-radius: 16px;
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

@media (max-width: 900px) {
    .brand-header {
        flex-direction: column;
        align-items: flex-start;
        padding: 16px 18px;
    }
    .brand-name { font-size: 1.35rem; }
}
</style>
"""


def inject_styles() -> None:
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)
