import streamlit as st

from utils.disease_info import grouped_plants
from utils.ui import app_navigation, footer, inject_styles, text

st.set_page_config(page_title="LeafCare AI | Plant Health", page_icon="🌿", layout="wide")
inject_styles("botanical")
app_navigation()

left, right = st.columns([1.02, 0.98], gap="large")
with left:
    st.markdown(f'<div class="eyebrow">{text("Intelligent Plant Health · Smarter Farming")}</div>', unsafe_allow_html=True)
    st.title(text("Healthy Plants Start with AI."))
    st.markdown(
        f'<p class="muted" style="font-size:1.1rem;max-width:600px;">{text("Turn a simple leaf image into a thoughtful starting point for plant care. LeafCare AI uses your trained CNN to identify supported plant conditions with transparent model confidence.")}</p>',
        unsafe_allow_html=True,
    )
    cta, secondary = st.columns([1, 1], gap="small")
    with cta:
        if st.button(
            text("Detect Disease  →"),
            type="primary",
            use_container_width=True,
        ):
            st.switch_page("pages/1_Disease_Detection.py")
    with secondary:
        if st.button(text("Explore Disease Library"), use_container_width=True):
            st.switch_page("pages/2_Disease_Library.py")
    st.markdown(
        f'<div class="home-trust-row"><span class="pill">{text("38 supported classes")}</span> <span class="pill">{text("CNN-powered")}</span> <span class="pill">{text("Session-aware history")}</span></div>',
        unsafe_allow_html=True,
    )
with right:
    st.markdown('<div class="hero-image"></div>', unsafe_allow_html=True)

st.divider()
st.markdown(f'<div class="eyebrow">{text("A calmer way to inspect plant health")}</div>', unsafe_allow_html=True)
st.subheader(text("From a photo to a practical next step."))
feature_cols = st.columns(3, gap="medium")
features = [
    ("01", "Image-based detection", "Upload a leaf photo and receive the real CNN classification from the project model."),
    ("02", "Clear interpretation", "See the predicted condition, affected plant, and model confidence without hidden claims."),
    ("03", "Better plant education", "Browse supported classes and practical, general care guidance in one place."),
]
for col, (number, title, body) in zip(feature_cols, features):
    with col:
        with st.container(border=True):
            st.markdown(f'<div class="step-number">{number}</div>', unsafe_allow_html=True)
            st.markdown(f"### {text(title)}")
            st.markdown(f'<p class="muted">{text(body)}</p>', unsafe_allow_html=True)

st.divider()
steps_html = []
for number, title, body in [
    ("01", "Upload image", "Choose a clear JPG, JPEG, or PNG leaf image."),
    ("02", "AI analysis", "The preserved 224 × 224 CNN preprocessing pipeline runs inference."),
    ("03", "View results", "Review the class, plant, confidence, and optional care guidance."),
]:
    steps_html.append(
        f'<div style="display:flex;gap:1rem;border-bottom:1px solid rgba(255,255,255,.22);padding:1rem 0;"><div style="color:#fff;font-weight:700;">{number}</div><div><b style="color:#fff;font-weight:700;">{text(title)}</b><div style="color:#fff;font-weight:700;font-size:.9rem;margin-top:.25rem;">{text(body)}</div></div></div>'
    )
st.markdown(
    f'<div class="dark-card"><div class="eyebrow" style="color:#fff!important;">{text("How it works")}</div><h2 style="color:#fff!important;">{text("Three steps.")}<br>{text("One clearer decision.")}</h2>{"".join(steps_html)}</div>',
    unsafe_allow_html=True,
)

st.divider()
st.markdown(f'<div class="eyebrow">{text("Supported by the current model")}</div>', unsafe_allow_html=True)
st.subheader(text("The plants in your model"))
plant_cols = st.columns(4)
plants = grouped_plants()
for col, plant in zip(plant_cols, sorted(plants)):
    with col:
        with st.container(border=True):
            st.markdown(f"**{plant}**")
            st.caption(f'{len(plants[plant])} {text("supported classes")}')
st.caption(text("No unsupported crops, performance claims, or synthetic categories are displayed."))
footer()

