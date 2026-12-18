from io import BytesIO
from uuid import uuid4

import streamlit as st
from PIL import Image, UnidentifiedImageError

from utils.browser_speech import browser_speech_input
from utils.plant_copilot import (
    SUGGESTED_QUESTIONS,
    get_copilot_response,
    transcribe_voice_message,
)
from utils.ui import app_navigation, footer, inject_styles, page_header
from utils.voice_assistant import render_speech_controls

st.set_page_config(
    page_title="Plant Disease Copilot | LeafCare AI",
    page_icon="🌱",
    layout="wide",
)
inject_styles("dark-leaves")
app_navigation()

st.markdown(
    """
    <style>
      .copilot-tip {
        border-left: 4px solid #1b8a5a;
        background: #edf5ef;
        padding: .9rem 1.1rem;
        border-radius: 0 14px 14px 0;
        color: #315244;
        line-height: 1.6;
      }
      section[data-testid="stMain"] [data-testid="stForm"] {
        border: 1px solid #e2e9e3;
        border-radius: 18px;
        background: #fff;
        padding: 1rem;
        box-shadow: 0 8px 24px rgba(18, 55, 42, .04);
      }
      section[data-testid="stMain"] [data-testid="stChatMessage"] {
        border: 1px solid #e2e9e3;
        border-radius: 18px;
        background: #fff;
        padding: 1rem 1.15rem;
        margin-bottom: .8rem;
      }
      section[data-testid="stMain"] [data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] {
        line-height: 1.7;
      }
      @media (max-width: 700px) {
        section[data-testid="stMain"] [data-testid="stForm"] {
          padding: .75rem;
          border-radius: 15px;
        }
        section[data-testid="stMain"] [data-testid="stChatMessage"] {
          padding: .8rem;
        }
      }
    </style>
    """,
    unsafe_allow_html=True,
)

page_header(
    "Plant care, made conversational",
    "Plant Disease Copilot",
    "Your intelligent agricultural companion – Ask, Discover, Diagnose, and Protect.",
)

if "copilot_messages" not in st.session_state:
    st.session_state.copilot_messages = []
if "copilot_input_version" not in st.session_state:
    st.session_state.copilot_input_version = 0
if "copilot_draft" not in st.session_state:
    st.session_state.copilot_draft = ""
if "copilot_tts_text" not in st.session_state:
    st.session_state.copilot_tts_text = ""
if "copilot_tts_autoplay" not in st.session_state:
    st.session_state.copilot_tts_autoplay = False


def _submit_message(
    message_text: str,
    image_bytes: bytes | None = None,
    mime_type: str | None = None,
    autoplay: bool = False,
) -> None:
    clean_text = message_text.strip()
    if not clean_text and not image_bytes:
        st.warning("Enter a question or attach a plant image first.")
        return
    if image_bytes and not clean_text:
        clean_text = "Please assess this plant image and explain the visible symptoms."

    user_message = {
        "id": str(uuid4()),
        "role": "user",
        "text": clean_text,
        "image_bytes": image_bytes,
        "mime_type": mime_type,
    }
    request_messages = [*st.session_state.copilot_messages, user_message]
    try:
        with st.spinner("Plant Doctor AI is thinking..."):
            answer = get_copilot_response(
                request_messages,
                language=st.session_state.get("language", "en"),
            )
    except Exception as exc:
        st.error(f"Could not get a Copilot response: {exc}")
        return

    assistant_message = {
        "id": str(uuid4()),
        "role": "assistant",
        "text": answer,
        "image_bytes": None,
        "mime_type": None,
    }
    st.session_state.copilot_messages.extend([user_message, assistant_message])
    st.session_state.copilot_input_version += 1
    st.session_state.copilot_draft = ""
    st.session_state.copilot_tts_text = answer
    st.session_state.copilot_tts_autoplay = autoplay
    st.rerun()


with st.container(border=True):
    voice_mode_col, mute_col, clear_col = st.columns([1.25, 1, 0.8], gap="medium")
    with voice_mode_col:
        voice_mode = st.toggle(
            "Start Voice Assistant",
            key="copilot_voice_mode",
            help="Record questions and have Gemini answer aloud. Continue recording for a voice conversation.",
        )
    with mute_col:
        muted = st.toggle("Mute spoken replies", key="copilot_voice_muted")
    with clear_col:
        if st.button("Clear chat", use_container_width=True):
            st.session_state.copilot_messages = []
            st.session_state.copilot_input_version += 1
            st.session_state.copilot_draft = ""
            st.session_state.copilot_tts_text = ""
            st.session_state.copilot_tts_autoplay = False
            st.rerun()

if voice_mode:
    st.markdown(
        '<div class="copilot-tip">Voice mode is on. Record a message, then send it for transcription and a spoken answer. Use the playback controls to pause, resume, or stop speech.</div>',
        unsafe_allow_html=True,
    )

if not st.session_state.copilot_messages:
    st.markdown("#### Suggested questions")
    for row_start in range(0, len(SUGGESTED_QUESTIONS), 2):
        columns = st.columns(2)
        for column, question in zip(
            columns, SUGGESTED_QUESTIONS[row_start : row_start + 2]
        ):
            with column:
                with st.container(border=True):
                    if st.button(
                        question,
                        key=f"suggestion_{row_start}_{question[:12]}",
                        use_container_width=True,
                    ):
                        _submit_message(question, autoplay=voice_mode and not muted)

st.markdown("---")

for message in st.session_state.copilot_messages:
    role = message["role"]
    with st.chat_message(role, avatar="🌿" if role == "assistant" else "🧑‍🌾"):
        if message.get("image_bytes"):
            try:
                st.image(
                    Image.open(BytesIO(message["image_bytes"])),
                    caption="Image shared for visual assessment",
                    use_container_width=True,
                )
            except (UnidentifiedImageError, OSError):
                st.caption("The attached image could not be displayed.")
        st.markdown(message["text"])
        if role == "assistant":
            st.caption(
                "AI-generated educational guidance. Visual assessments are tentative; confirm serious issues with a local agricultural expert."
            )
            if st.button(
                "🔊 Read this answer aloud",
                key=f"copilot_speak_{message['id']}",
            ):
                st.session_state.copilot_tts_text = message["text"]
                st.session_state.copilot_tts_autoplay = True

audio_key = f"copilot_audio_{st.session_state.copilot_input_version}"
version = st.session_state.copilot_input_version
draft_key = f"copilot_draft_{version}"
if draft_key not in st.session_state:
    st.session_state[draft_key] = st.session_state.get("copilot_draft", "")

speech_result = browser_speech_input(
    language=(
        "ta-IN"
        if st.session_state.get("language", "en") == "ta"
        else "en-US"
    ),
    key=f"copilot_speech_{version}",
)

if isinstance(speech_result, dict):
    event_id = speech_result.get("event_id")
    if (
        speech_result.get("transcript")
        and event_id
        and event_id != st.session_state.get("copilot_last_speech_event")
    ):
        transcript = speech_result["transcript"].strip()
        st.session_state.copilot_last_speech_event = event_id
        st.session_state[draft_key] = transcript
        st.session_state.copilot_draft = transcript
        if voice_mode:
            _submit_message(transcript, autoplay=not muted)

if not isinstance(speech_result, dict) or not speech_result.get("supported", True):
    st.info(
        "Native speech recognition is unavailable in this browser. You can record a message for Gemini transcription, or type instead."
    )
    audio = st.audio_input(
        "🎙️ Record a question",
        key=audio_key,
        help="Allow microphone access. Gemini will transcribe the recording.",
    )
else:
    audio = None

if audio is not None:
    voice_action_label = (
        "Transcribe and send" if voice_mode else "Transcribe to editable text"
    )
    if st.button(voice_action_label, key=f"transcribe_{audio_key}"):
        try:
            with st.spinner("Transcribing your recording..."):
                transcript = transcribe_voice_message(
                    audio.getvalue(),
                    audio.type or "audio/wav",
                    language=st.session_state.get("language", "en"),
                )
            if voice_mode:
                _submit_message(transcript, autoplay=not muted)
            else:
                st.session_state.copilot_draft = transcript
                st.session_state[draft_key] = transcript
                st.rerun()
        except Exception as exc:
            st.error(f"Could not transcribe the recording: {exc}")

with st.form(f"copilot_composer_{version}", clear_on_submit=False):
    prompt = st.text_area(
        "Your message",
        key=draft_key,
        placeholder="Ask about symptoms, prevention, soil, irrigation, or share a plant photo...",
        height=90,
        label_visibility="collapsed",
    )
    uploaded_image = st.file_uploader(
        "Attach a plant image (optional)",
        type=["jpg", "jpeg", "png", "webp"],
        help="Attach a clear JPG, PNG, or WEBP leaf image smaller than 15 MB.",
        key=f"copilot_image_{version}",
    )
    send = st.form_submit_button(
        "Send to Plant Doctor  →",
        type="primary",
        use_container_width=True,
    )

if send:
    image_bytes = None
    mime_type = None
    if uploaded_image is not None:
        image_bytes = uploaded_image.getvalue()
        mime_type = uploaded_image.type or "image/jpeg"
        if len(image_bytes) > 15 * 1024 * 1024:
            st.error("Please attach an image smaller than 15 MB.")
            st.stop()
        else:
            try:
                with Image.open(BytesIO(image_bytes)) as validated_image:
                    validated_image.verify()
            except (UnidentifiedImageError, OSError):
                st.error("That upload is not a valid image. Please choose another file.")
                image_bytes = None
                mime_type = None
                st.stop()
    _submit_message(
        prompt,
        image_bytes=image_bytes,
        mime_type=mime_type,
        autoplay=voice_mode and not muted,
    )

with st.container(border=True):
    st.markdown("#### Speech playback")
    st.caption(
        "Use the controls to read the latest assistant answer aloud. Speech quality and language availability depend on your browser."
    )
    render_speech_controls(
        st.session_state.copilot_tts_text,
        autoplay=st.session_state.copilot_tts_autoplay,
        muted=muted,
        language=st.session_state.get("language", "en"),
    )
if st.session_state.copilot_tts_autoplay:
    st.session_state.copilot_tts_autoplay = False

st.markdown("---")
st.caption(
    "Plant Doctor AI provides educational information, not a confirmed field diagnosis. Follow locally approved pesticide labels and consult an agricultural expert for serious or uncertain cases."
)
footer()
