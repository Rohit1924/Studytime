"""Clean, calm Study Time & Project Analytics dashboard."""

import altair as alt
import pandas as pd
import streamlit as st

from api_client import (
    APIError,
    get_analytics_summary,
    get_playlists,
    get_study_stats,
)
from state import format_study_time, safe_text


def _kpi(label: str, value: str, foot: str, accent: str) -> None:
    st.markdown(
        f'<div class="kpi-card {accent}">'
        f'<div class="kpi-label">{safe_text(label)}</div>'
        f'<div class="kpi-value">{safe_text(value)}</div>'
        f'<div class="kpi-foot">{safe_text(foot)}</div>'
        f"</div>",
        unsafe_allow_html=True,
    )


def render_dashboard_view() -> None:
    st.markdown('<div class="section-heading">📊 Study Analytics</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-sub">'
        "Study activity recorded in this public demo."
        "</div>",
        unsafe_allow_html=True,
    )

    try:
        stats = get_study_stats()
    except APIError as exc:
        st.error(exc.message)
        return

    k1, k2, k3, k4 = st.columns(4, gap="medium")
    with k1:
        _kpi("Today", format_study_time(stats.get("today_seconds", 0)), "Focused study time", "kpi-emerald")
    with k2:
        _kpi("Yesterday", format_study_time(stats.get("yesterday_seconds", 0)), "Previous day total", "kpi-sky")
    with k3:
        _kpi("This Week", format_study_time(stats.get("week_seconds", 0)), "Mon → Today", "kpi-indigo")
    with k4:
        _kpi("This Month", format_study_time(stats.get("month_seconds", 0)), "Current calendar month", "kpi-violet")

    st.write("")
    daily = stats.get("daily", [])
    if daily:
        with st.container(border=True):
            tz_name = stats.get("timezone", "UTC")
            st.markdown(f"##### Weekly Study Activity (Hours) &nbsp;•&nbsp; `{tz_name}`")
            df = pd.DataFrame(
                [
                    {
                        "Day": item.get("day", ""),
                        "Date": item.get("date", ""),
                        "Hours": round(float(item.get("seconds", 0)) / 3600, 2),
                    }
                    for item in daily
                ]
            )
            max_hours = float(df["Hours"].max()) if not df.empty else 0.0
            y_domain = [0, max(1.0, max_hours * 1.25)]
            chart = (
                alt.Chart(df)
                .mark_bar(cornerRadiusTopLeft=8, cornerRadiusTopRight=8, color="#4f46e5", size=38)
                .encode(
                    x=alt.X("Day:N", sort=list(df["Day"]), axis=alt.Axis(labelAngle=0, title=None)),
                    y=alt.Y("Hours:Q", scale=alt.Scale(domain=y_domain), axis=alt.Axis(title="Hours", gridColor="#e2e8f0")),
                    tooltip=["Date:N", "Day:N", "Hours:Q"],
                )
                .properties(height=250)
                .configure_view(strokeWidth=0)
            )
            st.altair_chart(chart, use_container_width=True)

    st.write("")
    col_prog, col_usage = st.columns([1.2, 1.0], gap="large")

    with col_prog:
        with st.container(border=True):
            st.markdown("##### 📚 Course Completion Progress")
            try:
                playlists = get_playlists()
            except APIError:
                playlists = []

            if not playlists:
                st.caption("No saved courses yet.")
            else:
                for pl in playlists:
                    total = int(pl.get("video_count", 0) or 0)
                    watched = int(pl.get("watched_count", 0) or 0)
                    progress = max(0.0, min(float(pl.get("progress", 0.0) or 0.0), 1.0))
                    st.markdown(
                        f"**{safe_text(pl.get('name', 'Course'))}** "
                        f"<span style='color:#64748b;font-size:0.84rem;'>— {watched}/{total} ({round(progress * 100)}%)</span>",
                        unsafe_allow_html=True,
                    )
                    st.progress(progress)

    with col_usage:
        with st.container(border=True):
            st.markdown("##### 🌐 Platform Usage & API Quota Savings")
            st.caption(
                "Anonymous estimates, not exact people or page views. "
                "Search cache follows YouTube ToS (≤30 days)."
            )
            try:
                analytics = get_analytics_summary()
            except APIError:
                st.caption("Usage stats are temporarily unavailable.")
                return

            u1, u2, u3 = st.columns(3, gap="small")
            with u1:
                _kpi("Today Sessions", str(analytics.get("today_visitors", 0)), "Anonymous session IDs", "kpi-sky")
            with u2:
                _kpi("Monthly Sessions", str(analytics.get("monthly_visitors", 0)), "Anonymous session IDs", "kpi-indigo")
            with u3:
                _kpi(
                    "90-Day Sessions",
                    str(analytics.get("total_visitors", 0)),
                    "Anonymous session IDs",
                    "kpi-violet",
                )
            st.write("")
            u4, u5 = st.columns(2, gap="small")
            with u4:
                _kpi("90-Day Searches", str(analytics.get("total_searches", 0)), "Educational queries", "kpi-violet")
            with u5:
                _kpi(
                    "API Calls Saved (90d)",
                    str(analytics.get("api_calls_saved", 0)),
                    f"{analytics.get('cache_hit_rate', 0.0)}% cache hit",
                    "kpi-emerald",
                )

            top_queries = analytics.get("top_queries", [])
            if top_queries:
                st.write("")
                st.markdown("**Most Searched Topics**")
                for row in top_queries:
                    st.caption(f"• {row['query']} ({row['count']} searches)")
