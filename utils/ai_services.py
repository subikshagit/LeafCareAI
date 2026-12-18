import os
from pathlib import Path

from dotenv import load_dotenv
import streamlit as st
from streamlit.errors import StreamlitSecretNotFoundError

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")


def _get_secret(name: str) -> str:
    try:
        return str(st.secrets.get(name, "")).strip()
    except StreamlitSecretNotFoundError:
        return ""


def get_gemini_client():
    api_key = os.getenv("GEMINI_API_KEY", "").strip() or _get_secret(
        "GEMINI_API_KEY"
    )
    if not api_key:
        return None
    from google import genai

    return genai.Client(api_key=api_key)


def get_gemini_model_name() -> str:
    return (
        os.getenv("GEMINI_MODEL", "").strip()
        or _get_secret("GEMINI_MODEL")
        or "gemini-2.5-flash"
    )


def _language_instruction(language: str) -> str:
    if language == "ta":
        return (
            "Write the entire response in Tamil (தமிழ்). Translate every heading, "
            "sentence, warning, and recommendation into Tamil. Keep only necessary "
            "technical names, plant names, and chemical names in their standard form."
        )
    return "Write the response in clear, concise English."


def get_treatment_recommendation(disease_name: str, language: str = "en") -> str:
    client = get_gemini_client()
    if client is None:
        raise RuntimeError("Gemini is not configured. Add GEMINI_API_KEY to .env for AI care guidance.")
    response = client.models.generate_content(
        model=get_gemini_model_name(),
        contents=f"""The predicted plant disease is: {disease_name}.
Provide a concise, practical response with sections for disease description,
symptoms, likely causes, organic treatment, chemical treatment, and prevention.
State that the advice is educational and should be confirmed locally before
using chemicals.

{_language_instruction(language)}""",
    )
    if not response.text:
        raise RuntimeError("Gemini returned an empty recommendation.")
    return response.text


def verify_prediction_with_image(
    image, predicted_disease: str, confidence: float, language: str = "en"
) -> str:
    client = get_gemini_client()
    if client is None:
        raise RuntimeError("Gemini is not configured. Add GEMINI_API_KEY to .env for image verification.")
    response = client.models.generate_content(
        model=get_gemini_model_name(),
        contents=[
            f"""Analyze this plant leaf image independently.
The CNN predicted {predicted_disease} with {confidence:.2%} confidence.
Explain whether that prediction appears consistent with visible symptoms,
then provide concise educational symptoms, causes, treatment, and prevention
guidance. Do not blindly agree with the CNN.

{_language_instruction(language)}""",
            image,
        ],
    )
    if not response.text:
        raise RuntimeError("Gemini returned an empty image verification.")
    return response.text
