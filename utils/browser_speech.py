from pathlib import Path

import streamlit.components.v1 as components

COMPONENT_DIR = Path(__file__).resolve().parent.parent / "components" / "plant_speech"
_speech_input = components.declare_component(
    "plant_doctor_speech_input",
    path=str(COMPONENT_DIR),
)


def browser_speech_input(language: str = "en-US", key: str = "plant_speech_input"):
    return _speech_input(language=language, key=key, default=None)
