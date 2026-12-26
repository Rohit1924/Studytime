"""Clean integrated side Study Notepad widget with DB save and .txt download."""

import streamlit as st

from api_client import APIError, get_note, save_note


def _safe_filename(title: str) -> str:
    cleaned = "".join(ch if ch.isalnum() or ch in " -_" else "_" for ch in (title or ""))
    return cleaned[:40].strip() or "study_notes"


def render_side_notepad(target_type: str, target_id: int, title: str) -> None:
    """Render clean side notepad right beneath the calm Study Timer."""
    note_key = f"{target_type}:{target_id}"
    widget_key = f"notepad_text_{target_type}_{target_id}"

    if st.session_state.loaded_note_key != note_key:
        try:
            note_data = get_note(target_type, target_id)
            st.session_state[widget_key] = note_data.get("content", "")
            st.session_state.note_updated_at = note_data.get("updated_at")
        except APIError:
            st.session_state[widget_key] = ""
            st.session_state.note_updated_at = None
        st.session_state.loaded_note_key = note_key

    with st.container(border=True):
        st.markdown("##### 📝 Study Notepad")
        st.caption("Jot down formulas, timestamps, or doubts while watching.")

        content = st.text_area(
            "Study Notes",
            key=widget_key,
            height=330,
            placeholder=(
                "• Key concept or formula\n"
                "• Timestamp (e.g., 14:20 — important)\n"
                "• Questions to revise later..."
            ),
            label_visibility="collapsed",
        )

        word_count = len((content or "").split())
        c1, c2 = st.columns(2, gap="small")
        with c1:
            if st.button("💾 Save Notes", key=f"save_note_{note_key}", type="primary", use_container_width=True):
                try:
                    saved = save_note(target_type, target_id, content)
                    st.session_state.note_updated_at = saved.get("updated_at")
                    st.toast("Notes saved in the public demo.")
                except APIError as exc:
                    st.error(exc.message)
        with c2:
            st.download_button(
                "⬇ Export .txt",
                data=content or "",
                file_name=f"{_safe_filename(title)}.txt",
                mime="text/plain",
                key=f"dl_note_{note_key}",
                use_container_width=True,
            )

        footer = f"{word_count} words"
        if st.session_state.note_updated_at:
            ts = st.session_state.note_updated_at[:19].replace("T", " ")
            footer += f" • Saved {ts}"
        st.caption(footer)
