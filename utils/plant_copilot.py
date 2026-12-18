from google.genai import types

from utils.ai_services import get_gemini_client, get_gemini_model_name
from utils.copilot_prompts import PLANT_DOCTOR_SYSTEM_PROMPT, SUGGESTED_QUESTIONS


def _require_gemini_client():
    client = get_gemini_client()
    if client is None:
        raise RuntimeError(
            "Gemini is not configured. Add GEMINI_API_KEY to the project .env "
            "file or Streamlit secrets to use Plant Disease Copilot."
        )
    return client


def build_conversation_contents(messages: list[dict]) -> list[types.Content]:
    contents = []
    for message in messages:
        role = "model" if message["role"] == "assistant" else "user"
        parts = [types.Part.from_text(text=message.get("text", ""))]
        image_bytes = message.get("image_bytes")
        if image_bytes:
            parts.append(
                types.Part.from_bytes(
                    data=image_bytes,
                    mime_type=message.get("mime_type") or "image/jpeg",
                )
            )
        contents.append(types.Content(role=role, parts=parts))
    return contents


def get_copilot_response(
    messages: list[dict], language: str = "en"
) -> str:
    client = _require_gemini_client()
    language_instruction = (
        "Respond in clear, practical Tamil."
        if language == "ta"
        else "Respond in clear, practical English."
    )
    response = client.models.generate_content(
        model=get_gemini_model_name(),
        contents=build_conversation_contents(messages),
        config=types.GenerateContentConfig(
            system_instruction=(
                f"{PLANT_DOCTOR_SYSTEM_PROMPT}\n{language_instruction}"
            ),
            temperature=0.35,
        ),
    )
    if not response.text:
        raise RuntimeError("Gemini returned an empty Copilot response.")
    return response.text


def transcribe_voice_message(
    audio_bytes: bytes, mime_type: str, language: str = "en"
) -> str:
    client = _require_gemini_client()
    language_hint = "Tamil" if language == "ta" else "English"
    response = client.models.generate_content(
        model=get_gemini_model_name(),
        contents=[
            f"Transcribe the speech in this audio exactly. The expected language is "
            f"{language_hint}. Return only the recognized words, without commentary.",
            types.Part.from_bytes(data=audio_bytes, mime_type=mime_type),
        ],
    )
    transcript = (response.text or "").strip()
    if not transcript:
        raise RuntimeError("Gemini could not recognize speech in that recording.")
    return transcript


__all__ = [
    "PLANT_DOCTOR_SYSTEM_PROMPT",
    "SUGGESTED_QUESTIONS",
    "build_conversation_contents",
    "get_copilot_response",
    "transcribe_voice_message",
]
