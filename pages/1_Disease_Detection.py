import hashlib

import streamlit as st
from PIL import Image, UnidentifiedImageError

from utils.ai_services import get_treatment_recommendation, verify_prediction_with_image
from utils.history import add_analysis
from utils.model import is_healthy, predict_image
from utils.ui import app_navigation, footer, inject_styles, page_header, text

st.set_page_config(page_title="Disease Detection | LeafCare AI", page_icon="🔬", layout="wide")
inject_styles("sunlit-leaves")
app_navigation()
ai_language = st.session_state.get("language", "en")

st.markdown(
    """
    <style>
    section[data-testid="stMain"] h1 {
        font-size: clamp(2rem, 4vw, 3.2rem) !important;
        line-height: 1.1 !important;
        letter-spacing: -.04em !important;
    }
    .st-key-detection-upload-panel,
    .st-key-detection-checklist,
    .st-key-detection-preview-panel,
    .st-key-detection-analysis-panel,
    .st-key-detection-result-panel,
    .st-key-detection-confidence-panel,
    .st-key-detection-care-panel,
    .st-key-detection-verify-panel {
        background: #fff;
        border: 1px solid #dce8df;
        border-radius: 20px;
        padding: 1.25rem 1.35rem;
        box-shadow: 0 10px 28px rgba(18, 55, 42, .045);
    }
    .st-key-detection-checklist {
        background: #f0f6f1;
    }
    .st-key-detection-result-panel {
        border-top: 3px solid #1b8a5a;
    }
    section[data-testid="stMain"] [data-testid="stFileUploaderDropzone"] {
        background: #f0f6f1 !important;
        border: 1px dashed #a8c6b0 !important;
    }
    section[data-testid="stMain"] [data-testid="stFileUploaderDropzoneInstructions"],
    section[data-testid="stMain"] [data-testid="stFileUploaderDropzoneInstructions"] * {
        color: #315244 !important;
        opacity: 1 !important;
    }
    .detection-status {
        display: inline-flex;
        align-items: center;
        border-radius: 999px;
        padding: .38rem .72rem;
        background: #fff3df;
        color: #805312;
        font-size: .78rem;
        font-weight: 700;
        letter-spacing: .01em;
    }
    .detection-status.is-healthy {
        background: #e9f4ed;
        color: #15583b;
    }
    @media (max-width: 700px) {
        .st-key-detection-upload-panel,
        .st-key-detection-checklist,
        .st-key-detection-preview-panel,
        .st-key-detection-analysis-panel,
        .st-key-detection-result-panel,
        .st-key-detection-confidence-panel,
        .st-key-detection-care-panel,
        .st-key-detection-verify-panel {
            padding: 1rem;
            border-radius: 16px;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

page_header(
    "Primary workflow",
    "Inspect a leaf with confidence.",
    "Upload one clear image. The application preserves the project's original CNN input size, preprocessing, class mapping, and output interpretation.",
)

upload_col, guide_col = st.columns([1.2, 0.8], gap="large")
with upload_col:
    with st.container(key="detection-upload-panel"):
        st.markdown(f'<div class="eyebrow">{text("Upload image")}</div>', unsafe_allow_html=True)
        uploaded_file = st.file_uploader(
            text("Drop a JPG, JPEG, or PNG image here"),
            type=["jpg", "jpeg", "png"],
        )
        st.caption(text("Choose a clear JPG, JPEG, or PNG leaf image."))

with guide_col:
    with st.container(key="detection-checklist"):
        st.markdown(f'<div class="eyebrow">{text("Image checklist")}</div>', unsafe_allow_html=True)
        st.markdown(f"### {text('Make the result useful')}")
        st.markdown(
            f'<p class="muted">{text("Use one leaf, good natural light, a steady camera, and a simple background. The classifier is not a replacement for an agronomist.")}</p>',
            unsafe_allow_html=True,
        )

if uploaded_file:
    try:
        image = Image.open(uploaded_file).convert("RGB")
        image.load()
    except (UnidentifiedImageError, OSError):
        st.error(text("This file could not be read as a valid image. Please choose a JPG, JPEG, or PNG file."))
        st.stop()

    upload_key = hashlib.sha256(uploaded_file.getvalue()).hexdigest()
    if st.session_state.get("last_upload_key") != upload_key:
        try:
            with st.spinner(text("Running CNN inference…")):
                st.session_state["latest_result"] = predict_image(image)
            add_analysis(
                st.session_state["latest_result"],
                uploaded_file.getvalue(),
                uploaded_file.name,
            )
            st.session_state["last_upload_key"] = upload_key
        except Exception as exc:
            st.error(f'{text("The model could not complete this prediction: ")}{exc}')
            st.stop()

    result = st.session_state.get("latest_result")
    if result is not None:
        healthy = is_healthy(result["class_name"])
        st.markdown("---")
        st.markdown(f'<div class="eyebrow">{text("Analysis complete")}</div>', unsafe_allow_html=True)

        preview_col, result_col = st.columns([1.05, 0.95], gap="large")
        with preview_col:
            with st.container(key="detection-preview-panel"):
                st.markdown(f'<div class="eyebrow">{text("Preview")}</div>', unsafe_allow_html=True)
                st.image(image, use_container_width=True)
                st.caption(uploaded_file.name)

        with result_col:
            with st.container(key="detection-analysis-panel"):
                st.markdown(f'<div class="eyebrow">{text("Automatic analysis")}</div>', unsafe_allow_html=True)
                st.markdown(f"### {text('Your result is ready')}")
                st.markdown(
                    f'<p class="muted">{text("The model will compare the image with all 38 supported classes.")}</p>',
                    unsafe_allow_html=True,
                )

            st.write("")
            with st.container(key="detection-result-panel"):
                status = text("Healthy pattern detected") if healthy else text("Potential disease detected")
                status_class = "is-healthy" if healthy else ""
                st.markdown(
                    f'<span class="detection-status {status_class}">{status}</span>',
                    unsafe_allow_html=True,
                )
                st.markdown(f"## {result['disease']}")
                st.markdown(f"**{text('Affected plant · ')}{result['plant']}**")
                st.caption(text("This is the class with the highest model output for this image."))

            st.write("")
            with st.container(key="detection-confidence-panel"):
                st.metric(text("Model confidence"), f"{result['confidence']:.2%}")
                st.progress(result["confidence"], text=text("Confidence score"))
                st.caption(text("Confidence is the CNN output score, not a guarantee of field diagnosis."))

        if not healthy:
            st.markdown("")
            care_col, verify_col = st.columns(2, gap="large")
            with care_col:
                with st.container(key="detection-care-panel"):
                    st.markdown(f'<div class="eyebrow">{text("Optional AI guidance")}</div>', unsafe_allow_html=True)
                    st.markdown(f"### {text('Care recommendation')}")
                    if st.button(text("Generate care guidance"), use_container_width=True):
                        try:
                            with st.spinner(text("Preparing educational care guidance…")):
                                st.markdown(
                                    get_treatment_recommendation(
                                        result["disease"], language=ai_language
                                    )
                                )
                        except Exception as exc:
                            st.warning(f'{text("Care guidance is unavailable: ")}{exc}')

            with verify_col:
                with st.container(key="detection-verify-panel"):
                    st.markdown(f'<div class="eyebrow">{text("Optional second opinion")}</div>', unsafe_allow_html=True)
                    st.markdown(f"### {text('Verify with image AI')}")
                    st.markdown(
                        f'<p class="muted">{text("Uses Gemini only when configured and does not replace the CNN result.")}</p>',
                        unsafe_allow_html=True,
                    )
                    if st.button(text("Verify prediction"), use_container_width=True):
                        try:
                            with st.spinner(text("Reviewing image independently…")):
                                st.markdown(
                                    verify_prediction_with_image(
                                        image,
                                        result["disease"],
                                        result["confidence"],
                                        language=ai_language,
                                    )
                                )
                        except Exception as exc:
                            st.warning(f'{text("Image verification is unavailable: ")}{exc}')
else:
    st.info(text("Upload an image above to preview it and start a real CNN analysis."))

footer()
