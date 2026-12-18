from collections import defaultdict

import streamlit as st

from src.class_names import CLASS_NAMES
from utils.model import format_class_name


def _is_healthy(disease: str) -> bool:
    return "healthy" in disease.lower()


def _category(disease: str) -> str:
    if _is_healthy(disease):
        return "Healthy"
    lower = disease.lower()
    if "virus" in lower or "mosaic" in lower or "curl" in lower:
        return "Viral"
    if "mite" in lower:
        return "Pest"
    if any(word in lower for word in ("rust", "mildew", "scab", "rot", "blight", "spot", "esca")):
        return "Fungal / leaf disease"
    return "Bacterial / other"


def get_library_entries() -> list[dict]:
    entries = []
    for class_name in CLASS_NAMES:
        plant, disease = format_class_name(class_name)
        healthy = _is_healthy(disease)
        tamil = st.session_state.get("language", "en") == "ta"
        entries.append(
            {
                "class_name": class_name,
                "plant": plant,
                "disease": disease,
                "category": _category(disease),
                "healthy": healthy,
                "symptoms": (
                    "இந்த வகைப்படுத்தியால் நோய் அறிகுறி கண்டறியப்படவில்லை."
                    if tamil and healthy else
                    "தெளிவான இலை நிறமாற்றம், புள்ளிகள் அல்லது திசு மாற்றங்கள் இந்த வகுப்புடன் தொடர்புடையதாக இருக்கலாம்."
                    if tamil else
                    "No disease pattern detected by this classifier."
                    if healthy else
                    "Visible leaf discoloration, lesions, spots, or tissue changes may be associated with this class."
                ),
                "prevention": (
                    "சுத்தமான கருவிகளைப் பயன்படுத்தி, இலைகள் நீண்ட நேரம் ஈரமாக இருப்பதைத் தவிர்த்து, காற்றோட்டத்தை மேம்படுத்தி, புதிய வளர்ச்சியை தொடர்ந்து கவனிக்கவும்."
                    if tamil and not healthy else
                    "சமநிலையான நீர்ப்பாசனம், பொருத்தமான வெளிச்சம் மற்றும் வழக்கமான ஆய்வை பராமரிக்கவும்."
                    if tamil else
                    "Use clean tools, avoid prolonged leaf wetness, improve airflow, and monitor new growth regularly."
                    if not healthy else
                    "Maintain balanced watering, suitable light, and regular inspection."
                ),
                "care": (
                    "சிகிச்சைக்கு முன் உள்ளூர் நிபுணரிடம் நோயறிதலை உறுதிப்படுத்தவும். கடுமையாக பாதிக்கப்பட்ட பகுதிகளை பாதுகாப்பாக அகற்றி, உள்ளூர் வேளாண் வழிகாட்டுதலைப் பின்பற்றவும்."
                    if tamil and not healthy else
                    "தொடர்ச்சியான பராமரிப்பை மேற்கொண்டு, புதிய தாவரங்களை ஆய்வு செய்யும் வரை தனிமைப்படுத்தவும்."
                    if tamil else
                    "Confirm the diagnosis locally before applying treatment. Remove severely affected material safely and follow local agricultural guidance."
                    if not healthy else
                    "Continue consistent plant care and isolate new plants until they have been inspected."
                ),
            }
        )
    return entries


def grouped_plants() -> dict[str, list[dict]]:
    grouped = defaultdict(list)
    for entry in get_library_entries():
        grouped[entry["plant"]].append(entry)
    return dict(grouped)
