import io

import streamlit as st
from PIL import Image

from utils.history import clear_history, get_history
from utils.ui import app_navigation, footer, inject_styles, page_header, text

st.set_page_config(page_title="Analysis History | LeafCare AI", page_icon="◷", layout="wide")
inject_styles("sunlit-leaves")
app_navigation()
page_header("Your session", "Analysis history.", "Review results from this browser session. History is held in Streamlit session state and is not permanently stored.")

history = get_history()
if history:
    average_confidence = sum(item["confidence"] for item in history) / len(history)
    summary_cols = st.columns(3, gap="medium")
    with summary_cols[0]:
        st.metric(text("Session analyses"), len(history))
    with summary_cols[1]:
        st.metric(
            text("Classes observed"),
            len({item["class_name"] for item in history}),
        )
    with summary_cols[2]:
        st.metric(text("Mean confidence"), f"{average_confidence:.2%}")

    st.divider()
    if st.button(text("Clear session history")):
        st.session_state["confirm_clear_history"] = True
    if st.session_state.get("confirm_clear_history"):
        with st.container(border=True):
            st.warning(text("This will remove all analyses from the current session."))
            confirm_col, cancel_col = st.columns(2, gap="small")
            with confirm_col:
                if st.button(text("Confirm clear"), type="primary", use_container_width=True):
                    clear_history()
                    st.session_state["confirm_clear_history"] = False
                    st.rerun()
            with cancel_col:
                if st.button(text("Keep history"), use_container_width=True):
                    st.session_state["confirm_clear_history"] = False
                    st.rerun()

    for item in history:
        with st.container(border=True):
            image_col, detail_col = st.columns([0.24, 0.76], gap="large")
            with image_col:
                st.image(
                    Image.open(io.BytesIO(item["image_bytes"])),
                    use_container_width=True,
                )
            with detail_col:
                st.caption(f'{item["timestamp"]} · {item["filename"]}')
                st.markdown(f"### {item['disease']}")
                st.markdown(
                    f"**{item['plant']}** · {text('model confidence')} "
                    f"**{item['confidence']:.2%}**"
                )
                with st.expander(text("View top model outputs")):
                    for prediction in item["top_predictions"]:
                        st.progress(
                            prediction["confidence"],
                            text=f'{prediction["label"]} · {prediction["confidence"]:.2%}',
                        )
else:
    with st.container(border=True):
        st.markdown(f"## {text('No analyses yet')}")
        st.markdown(
            f'<p class="muted">{text("Your completed analyses will appear here during this session.")}</p>',
            unsafe_allow_html=True,
        )
footer()
