import streamlit as st

from src.class_names import CLASS_NAMES
from utils.ui import app_navigation, footer, inject_styles, page_header, text

st.set_page_config(page_title="About | LeafCare AI", page_icon="?", layout="wide")
inject_styles("botanical")
app_navigation()
page_header("Project guide", "Built to make inspection clearer.", "LeafCare AI connects a trained image classifier with a calm, understandable interface for plant health exploration.")

about_col, limits_col = st.columns(2, gap="large")
with about_col:
    with st.container(border=True):
        st.markdown(f'<div class="eyebrow">{text("Purpose")}</div>', unsafe_allow_html=True)
        st.markdown(f"### {text('What the platform does')}")
        st.markdown(
            f'<p class="muted">{text("The CNN receives a leaf image, resizes it to 224 × 224 pixels, converts it to an array, adds a batch dimension, and returns probabilities across the 38 classes used during training.")}</p>',
            unsafe_allow_html=True,
        )
        st.markdown(f"### {text('How to capture a useful image')}")
        st.markdown(
            "\n".join(
                [
                    f"- {text('Photograph one leaf in natural, even light.')}",
                    f"- {text('Keep the leaf sharp and fill most of the frame.')}",
                    f"- {text('Avoid glare, heavy shadows, and clutter.')}",
                    f"- {text('Use a representative symptom rather than an extreme close-up.')}",
                ]
            )
        )
with limits_col:
    with st.container(border=True):
        st.markdown(f'<div class="eyebrow">{text("Responsible use")}</div>', unsafe_allow_html=True)
        st.markdown(f"### {text('Know the limits')}")
        st.markdown(
            f'<p class="muted">{text("A high confidence score is not proof of a field diagnosis. Similar symptoms can have different causes, and image quality or unseen conditions can affect results. Confirm important decisions with a qualified agronomist or local extension service.")}</p>',
            unsafe_allow_html=True,
        )
        st.markdown(f"### {text('Supported classes')}")
        st.markdown(
            f'<p class="muted">{text("The model currently contains 38 classes. The library page is generated directly from the project class mapping.")}</p>',
            unsafe_allow_html=True,
        )

st.divider()
st.subheader(text("Frequently asked questions"))
faq = [
    (
        "Does history persist after I close the app?",
        "No. The initial implementation stores history in Streamlit session state only.",
    ),
    (
        "Does the app need Gemini to predict?",
        "No. CNN prediction works without Gemini. Gemini is optional for verification and care guidance.",
    ),
    (
        "Can I use a phone photo?",
        "Yes, when the image is clear, well lit, and contains a representative leaf.",
    ),
    (
        "Does the model support every plant?",
        "No. It only supports the 38 classes shown in the Disease Library.",
    ),
]
faq_cols = st.columns(2, gap="medium")
for index, (question, answer) in enumerate(faq):
    with faq_cols[index % 2]:
        with st.expander(text(question)):
            st.write(text(answer))

st.divider()
with st.expander(text("Supported class mapping")):
    st.code("\n".join(CLASS_NAMES), language="text")
footer()
