import streamlit as st

from utils.disease_info import get_library_entries
from utils.ui import app_navigation, footer, inject_styles, page_header, text

st.set_page_config(page_title="Disease Library | LeafCare AI", page_icon="📚", layout="wide")
inject_styles("botanical")
app_navigation()
page_header("Reference center", "The disease library.", "Browse the exact classes supported by the trained CNN. Educational notes are general guidance, not model predictions.")

entries = get_library_entries()
plants = ["All plants"] + sorted({entry["plant"] for entry in entries})
categories = ["All categories"] + sorted({entry["category"] for entry in entries})
with st.container(border=True):
    search_col, plant_col, category_col = st.columns([1.5, 1, 1], gap="medium")
    with search_col:
        query = st.text_input(
            text("Search disease or plant"),
            placeholder=text("Try tomato, rust, healthy…"),
        )
    with plant_col:
        plant_filter = st.selectbox(
            text("Plant"),
            [text(value) if value == "All plants" else value for value in plants],
        )
    with category_col:
        category_filter = st.selectbox(
            text("Category"),
            [text(value) for value in categories],
        )

filtered = [
    entry for entry in entries
    if (not query or query.lower() in f"{entry['plant']} {entry['disease']}".lower())
    and (plant_filter == text("All plants") or entry["plant"] == plant_filter)
    and (category_filter == text("All categories") or entry["category"] == next((value for value in categories if text(value) == category_filter), category_filter))
]
st.markdown(
    f'<div class="eyebrow">{len(filtered)} {text("of")} {len(entries)} {text("supported classes")}</div>',
    unsafe_allow_html=True,
)
for start in range(0, len(filtered), 3):
    cols = st.columns(3, gap="medium")
    for col, entry in zip(cols, filtered[start:start + 3]):
        with col:
            badge = text("Healthy") if entry["healthy"] else text(entry["category"])
            with st.container(border=True):
                st.markdown(f'<span class="pill">{badge}</span>', unsafe_allow_html=True)
                st.markdown(f"### {entry['disease']}")
                st.caption(entry["plant"])
                st.markdown(f"**{text('Common signs')}**")
                st.write(entry["symptoms"])
                with st.expander(text("General care")):
                    st.write(entry["care"])
                    st.markdown(f"**{text('Prevention')}**")
                    st.write(entry["prevention"])
if not filtered:
    st.warning(text("No supported classes match those filters."))
footer()
