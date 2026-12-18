from collections import Counter

import streamlit as st

from utils.history import get_history
from utils.ui import app_navigation, footer, inject_styles, page_header, text

st.set_page_config(page_title="Model Insights | LeafCare AI", page_icon="◒", layout="wide")
inject_styles("dark-leaves")
app_navigation()
page_header("Transparent analytics", "Model insights.", "This view reports only current-session prediction activity. It does not present validation accuracy as live performance.")

history = get_history()
count_col, classes_col, confidence_col = st.columns(3)
with count_col:
    with st.container(border=True):
        st.markdown(f'<div class="eyebrow">{text("Session analyses")}</div>', unsafe_allow_html=True)
        st.metric(text("Current Streamlit session"), len(history))
with classes_col:
    with st.container(border=True):
        st.markdown(f'<div class="eyebrow">{text("Classes observed")}</div>', unsafe_allow_html=True)
        st.metric(
            text("Unique CNN outputs"),
            len({item["class_name"] for item in history}),
        )
with confidence_col:
    average = sum(item["confidence"] for item in history) / len(history) if history else 0
    with st.container(border=True):
        st.markdown(f'<div class="eyebrow">{text("Mean confidence")}</div>', unsafe_allow_html=True)
        st.metric(
            text("Prediction output average"),
            f"{average:.2%}" if history else "—",
        )

st.divider()
left, right = st.columns([1.1, 0.9], gap="large")
with left:
    with st.container(border=True):
        st.markdown(f'<div class="eyebrow">{text("Prediction distribution")}</div>', unsafe_allow_html=True)
        st.markdown(f"### {text('Classes returned this session')}")
        distribution = Counter(item["disease"] for item in history)
        if distribution:
            st.bar_chart(distribution)
        else:
            st.info(text("Run an analysis to populate this chart."))
with right:
    with st.container(border=True):
        st.markdown(f'<div class="eyebrow">{text("Model contract")}</div>', unsafe_allow_html=True)
        st.markdown(f"### {text('What is verified')}")
        st.markdown(
            "\n".join(
                [
                    text("Architecture: CNN / Keras"),
                    text("Input: 224 × 224 image"),
                    text("Output: 38 class probabilities"),
                    text("Preprocessing: resize, convert to array, add batch dimension"),
                    text("Source: best_plant_disease_model.keras"),
                ]
            )
        )
    st.info(text("Validation metrics are not repeated here because this repository does not include a machine-readable evaluation report."))
footer()
