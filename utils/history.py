from datetime import datetime

import streamlit as st


def get_history() -> list[dict]:
    return st.session_state.setdefault("analysis_history", [])


def add_analysis(result: dict, image_bytes: bytes, filename: str) -> None:
    get_history().insert(
        0,
        {
            **result,
            "filename": filename,
            "image_bytes": image_bytes,
            "timestamp": datetime.now().astimezone().strftime("%d %b %Y, %H:%M"),
        },
    )


def clear_history() -> None:
    st.session_state["analysis_history"] = []
