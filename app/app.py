import streamlit as st

import numpy as np
from PIL import Image
from tensorflow.keras.preprocessing import image
from tensorflow.keras.models import load_model


import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.ai_recommendation import (
    get_treatment_recommendation,
    verify_prediction_with_image,
)

from src.class_names import CLASS_NAMES

LANGUAGE_OPTIONS = {
    "en": "English",
    "hi": "हिन्दी",
    "es": "Español",
    "fr": "Français",
}

TRANSLATIONS = {
    "en": {
        "site_title": "LeafLens | Plant Health AI",
        "language_label": "Language",
        "language_note": "Select your preferred language",
        "sidebar_brand": "Plant health intelligence",
        "sidebar_title": "Know your leaves.",
        "sidebar_intro": "A visual assistant for identifying common plant diseases and choosing the next best care step.",
        "sidebar_model": "MODEL",
        "sidebar_coverage": "COVERAGE",
        "sidebar_input": "INPUT",
        "sidebar_validation": "VALIDATION",
        "sidebar_footer": "Built with care by",
        "hero_eyebrow": "AI-powered plant care",
        "hero_title": "A clearer view of\nplant health.",
        "hero_text": "Upload a photo of a leaf and let our vision model identify potential diseases, explain its confidence, and guide you toward the right care.",
        "upload_title": "Start with a leaf photo",
        "upload_hint": "Use a clear, well-lit image with one leaf in focus.",
        "guidance_title": "For best results",
        "guidance_head": "Make the diagnosis sharper.",
        "guidance_body": "Avoid shadows, blurry shots, and busy backgrounds. Capture the front of the leaf as closely as possible.",
        "guidance_tag": "JPG, JPEG or PNG · Max clarity",
        "file_label": "Drop an image here or browse files",
        "preview_title": "Your image",
        "analysis_title": "Ready to analyze?",
        "analysis_body": "Our model will compare your image against 38 plant health conditions.",
        "button_analyze": "Analyze leaf image",
        "analysis_complete": "Analysis complete",
        "status_healthy": "Healthy leaf detected",
        "status_disease": "Potential disease detected",
        "condition_subtext": "The visual pattern most closely matches this condition.",
        "healthy_message": "Your plant appears healthy. Keep monitoring new growth.",
        "disease_message": "A potential issue was detected. Review the care guidance below.",
        "confidence_label": "Model confidence",
        "confidence_subtext": "How strongly the model supports this result.",
        "high_confidence": "High confidence prediction",
        "medium_confidence": "Moderate confidence — review the image quality.",
        "low_confidence": "Low confidence — a clearer image may help.",
        "verification_title": "Independent image verification",
        "verification_text": "CNN confidence is below 95%, so Gemini is checking the image independently before giving treatment advice.",
        "gemini_loading": "Gemini is analyzing the leaf image...",
        "recommendations_title": "Recommended next steps",
        "recommendations_loading": "Generating AI recommendation....",
        "loading_analysis": "Analyzing leaf image...",
        "progress_label": "Confidence score",
        "failed_verification": "Failed to verify the prediction with Gemini.\n\n{error}",
        "failed_recommendation": "Failed to generate AI recommendation.\n\n{error}",
        "footer_text": "LeafLens AI · TensorFlow + Keras + Streamlit · Built by Code Blooded",
    },
}


def get_translation(key):
    current_language = st.session_state.get("language", "en")
    return TRANSLATIONS.get(current_language, TRANSLATIONS["en"]).get(key, TRANSLATIONS["en"].get(key, key))


# -------------------------------
# Page Configuration
# -------------------------------

if "language" not in st.session_state:
    st.session_state.language = "en"

st.set_page_config(
    page_title="LeafLens | Plant Health AI",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@700;800&display=swap');

    :root {
        --forest: #12372a;
        --green: #1b8a5a;
        --mint: #dce8df;
        --ink: #202923;
        --muted: #78847b;
        --line: #e2e9e3;
        --surface: #ffffff;
    }

    .stApp {
        background: #f8faf6;
        color: var(--ink);
        font-family: 'DM Sans', sans-serif;
    }
    [data-testid="stHeader"] { background: transparent; }
    [data-testid="stSidebar"] {
        background: var(--forest);
        border-right: 0;
    }
    [data-testid="stSidebar"] * { color: #eef9f2; }
    [data-testid="stSidebar"] .stMarkdown p { color: #b7d2c3; }
    [data-testid="stSidebar"] hr { border-color: rgba(255,255,255,.15); }
    .block-container { max-width: 1280px; padding: 2.25rem clamp(1.25rem, 3vw, 3rem) 3rem; }
    h1, h2, h3 { font-family: 'Manrope', sans-serif; color: var(--ink); letter-spacing: -0.04em; }
    h1 { font-size: clamp(2.15rem, 4.5vw, 3.8rem) !important; line-height: 1.08 !important; }
    h2 { font-size: 1.75rem !important; }
    h3 { font-size: 1.2rem !important; letter-spacing: -0.02em; }

    .brand-mark {
        display: flex; align-items: center; gap: .7rem; margin-bottom: 2.5rem;
        font-family: 'Manrope', sans-serif; font-weight: 800; font-size: 1.15rem;
        letter-spacing: -.03em;
    }
    .brand-icon {
        display: grid; place-items: center; width: 2.4rem; height: 2.4rem;
        border-radius: .8rem; background: #c7eed8; color: var(--forest); font-size: 1.25rem;
    }
    .eyebrow {
        color: var(--green); font-size: .78rem; font-weight: 700;
        letter-spacing: .16em; text-transform: uppercase; margin-bottom: .75rem;
    }
    .hero-copy { max-width: 700px; color: var(--muted); font-size: 1.1rem; line-height: 1.7; }
    .surface {
        background: var(--surface); border: 1px solid var(--line);
        border-radius: 1.2rem; padding: 1.4rem; box-shadow: 0 10px 28px rgba(18, 55, 42, .05);
    }
    [data-testid="stVerticalBlockBorderWrapper"] {
        background: var(--surface);
        border-color: var(--line) !important;
        border-radius: 1.2rem;
        box-shadow: 0 8px 24px rgba(18, 55, 42, .04);
    }
    [data-testid="stImage"] img { border-radius: .9rem; }
    .upload-title { font-family: 'Manrope', sans-serif; font-size: 1.35rem; font-weight: 800; }
    .upload-hint { color: var(--muted); margin: .35rem 0 1rem; }
    [data-testid="stFileUploader"] { padding: .25rem; }
    [data-testid="stFileUploaderDropzone"] {
        border: 1px dashed #a8c6b0 !important;
        border-radius: 1rem;
        background: #f0f6f1 !important;
    }
    [data-testid="stFileUploader"] section { border: 0; background: transparent; }
    [data-testid="stFileUploader"] section > div,
    [data-testid="stFileUploader"] small,
    [data-testid="stFileUploader"] span {
        color: #49665a !important;
    }
    [data-testid="stFileUploader"] button {
        background: var(--forest) !important; color: #ffffff !important;
        border: 0 !important; border-radius: .65rem !important;
        font-weight: 700 !important; opacity: 1 !important;
    }
    [data-testid="stFileUploader"] button span {
        color: #ffffff !important;
    }
    [data-testid="stAlertContainer"] {
        color: #244237 !important;
    }
    [data-testid="stAlertContainer"] [data-testid="stMarkdownContainer"],
    [data-testid="stAlertContainer"] [data-testid="stMarkdownContainer"] p {
        color: #244237 !important;
        opacity: 1 !important;
    }
    [data-testid="stAlertContainer"] svg {
        opacity: 1 !important;
    }
    .stButton > button {
        background: var(--forest) !important; color: white !important;
        border: 1px solid var(--forest) !important; border-radius: .8rem;
        min-height: 2.8rem; font-weight: 700; transition: transform .16s, box-shadow .16s;
        box-shadow: 0 6px 16px rgba(18,55,42,.12);
    }
    .stButton > button:hover { background: #1b6e4a !important; color: white !important; transform: translateY(-1px); }
    .stButton > button:focus-visible { outline: 3px solid #8cc9a5 !important; outline-offset: 2px; }
    .result-card {
        background: var(--forest); color: white; border-radius: 1.2rem; padding: 1.6rem;
        min-height: 190px; box-shadow: 0 16px 34px rgba(18,55,42,.14);
    }
    .result-card .label { color: #9bd1b2; text-transform: uppercase; font-size: .72rem; font-weight: 700; letter-spacing: .14em; }
    .result-card .value { font-family: 'Manrope', sans-serif; font-size: 1.8rem; font-weight: 800; margin-top: .7rem; }
    .result-card .subtext { color: #cae7d5; margin-top: .9rem; }
    .confidence-value { font-family: 'Manrope', sans-serif; color: var(--green); font-size: 2.1rem; font-weight: 800; }
    .section-label { color: var(--muted); font-size: .78rem; font-weight: 700; letter-spacing: .12em; text-transform: uppercase; }
    .footer { color: #8a9d92; text-align: center; font-size: .82rem; padding: 2rem 0 .5rem; }
    @media (max-width: 700px) {
        .block-container { padding: 1.5rem 1rem 2.5rem; }
        h1 { font-size: clamp(2rem, 8vw, 2.7rem) !important; }
    }
</style>
""", unsafe_allow_html=True)

# -------------------------------
# Load Trained CNN Model
# -------------------------------


MODEL_PATH = ROOT / "models" / "best_plant_disease_model.keras"

@st.cache_resource
def load_cnn_model():
    return load_model(MODEL_PATH)

cnn_model = load_cnn_model()

# -------------------------------
# Sidebar
# -------------------------------

if "language" not in st.session_state:
    st.session_state.language = "en"

selected_language = st.sidebar.selectbox(
    get_translation("language_label"),
    options=list(LANGUAGE_OPTIONS.keys()),
    index=list(LANGUAGE_OPTIONS.keys()).index(st.session_state.language),
    format_func=lambda code: LANGUAGE_OPTIONS[code],
    help=get_translation("language_note"),
)
st.session_state.language = selected_language

st.sidebar.markdown(f"""
<div class="brand-mark"><span class="brand-icon">✦</span> LeafLens AI</div>
<div style="color:#9bd1b2;font-size:.75rem;font-weight:700;letter-spacing:.14em;text-transform:uppercase;">{get_translation('sidebar_brand')}</div>
<h2 style="color:white;margin-top:.55rem;">{get_translation('sidebar_title')}</h2>
<p style="color:#b7d2c3;line-height:1.6;">{get_translation('sidebar_intro')}</p>
""", unsafe_allow_html=True)

st.sidebar.divider()

st.sidebar.markdown(f"""
<div style="font-size:.82rem;line-height:2;color:#b7d2c3;">
<b style="color:white;">{get_translation('sidebar_model')}</b><br>Convolutional Neural Network<br>
<b style="color:white;">{get_translation('sidebar_coverage')}</b><br>38 plant conditions<br>
<b style="color:white;">{get_translation('sidebar_input')}</b><br>224 × 224 px leaf images<br>
<b style="color:white;">{get_translation('sidebar_validation')}</b><br>93.06% accuracy
</div>
""", unsafe_allow_html=True)
st.sidebar.markdown(f"<br><div style='color:#9bd1b2;font-size:.8rem;'>{get_translation('sidebar_footer')} <b style='color:white;'>Code Blooded</b></div>", unsafe_allow_html=True)

# -------------------------------
# Load Class Names
# -------------------------------


class_names = CLASS_NAMES

LANGUAGE_OPTIONS = {
    "en": "English",
    "hi": "हिन्दी",
    "es": "Español",
    "fr": "Français",
}

TRANSLATIONS = {
    "en": {
        "site_title": "LeafLens | Plant Health AI",
        "sidebar_brand": "Plant health intelligence",
        "sidebar_title": "Know your leaves.",
        "sidebar_intro": "A visual assistant for identifying common plant diseases and choosing the next best care step.",
        "sidebar_model": "MODEL",
        "sidebar_coverage": "COVERAGE",
        "sidebar_input": "INPUT",
        "sidebar_validation": "VALIDATION",
        "sidebar_footer": "Built with care by",
        "hero_eyebrow": "AI-powered plant care",
        "hero_title": "A clearer view of\nplant health.",
        "hero_text": "Upload a photo of a leaf and let our vision model identify potential diseases, explain its confidence, and guide you toward the right care.",
        "upload_title": "Start with a leaf photo",
        "upload_hint": "Use a clear, well-lit image with one leaf in focus.",
        "guidance_title": "For best results",
        "guidance_head": "Make the diagnosis sharper.",
        "guidance_body": "Avoid shadows, blurry shots, and busy backgrounds. Capture the front of the leaf as closely as possible.",
        "guidance_tag": "JPG, JPEG or PNG · Max clarity",
        "file_label": "Drop an image here or browse files",
        "preview_title": "Your image",
        "analysis_title": "Ready to analyze?",
        "analysis_body": "Our model will compare your image against 38 plant health conditions.",
        "button_analyze": "Analyze leaf image",
        "analysis_complete": "Analysis complete",
        "status_healthy": "Healthy leaf detected",
        "status_disease": "Potential disease detected",
        "condition_subtext": "The visual pattern most closely matches this condition.",
        "healthy_message": "Your plant appears healthy. Keep monitoring new growth.",
        "disease_message": "A potential issue was detected. Review the care guidance below.",
        "confidence_label": "Model confidence",
        "confidence_subtext": "How strongly the model supports this result.",
        "high_confidence": "High confidence prediction",
        "medium_confidence": "Moderate confidence — review the image quality.",
        "low_confidence": "Low confidence — a clearer image may help.",
        "verification_title": "Independent image verification",
        "verification_text": "CNN confidence is below 95%, so Gemini is checking the image independently before giving treatment advice.",
        "gemini_loading": "Gemini is analyzing the leaf image...",
        "recommendations_title": "Recommended next steps",
        "recommendations_loading": "Generating AI recommendation....",
        "loading_analysis": "Analyzing leaf image...",
        "progress_label": "Confidence score",
        "failed_verification": "Failed to verify the prediction with Gemini.\n\n{error}",
        "failed_recommendation": "Failed to generate AI recommendation.\n\n{error}",
        "footer_text": "LeafLens AI · TensorFlow + Keras + Streamlit · Built by Code Blooded",
        "language_label": "Language",
        "language_note": "Select your preferred language",
        "badge_success": "Healthy plant",
        "badge_warning": "Needs attention",
    },
    "hi": {
        "site_title": "LeafLens | पौधों की स्वास्थ्य एआई",
        "sidebar_brand": "पौधों की स्वास्थ्य बुद्धिमत्ता",
        "sidebar_title": "अपने पत्तों को पहचानें.",
        "sidebar_intro": "आम पौधों की बीमारियों की पहचान करने और सही देखभाल का चुनाव करने के लिए एक दृश्य सहायक।",
        "sidebar_model": "मॉडल",
        "sidebar_coverage": "कवर",
        "sidebar_input": "इनपुट",
        "sidebar_validation": "मान्यकरण",
        "sidebar_footer": "के साथ बनाया गया",
        "hero_eyebrow": "एआई-आधारित पौधों की देखभाल",
        "hero_title": "पौधों के स्वास्थ्य की\nस्पष्ट तस्वीर.",
        "hero_text": "पत्ती की फोटो अपलोड करें और हमारा दृश्य मॉडल बीमारी का पता लगाए, उसकी विश्वसनीयता बताए और सही देखभाल का सुझाव दे।",
        "upload_title": "पत्ती की फोटो से शुरू करें",
        "upload_hint": "एक स्पष्ट, अच्छी रोशनी वाली फोटो चुनें जिसमें एक पत्ती केंद्र में हो।",
        "guidance_title": "सर्वोत्तम परिणाम के लिए",
        "guidance_head": "निदान को और साफ़ बनाएं।",
        "guidance_body": "छाया, धुंधली फोटो और व्यस्त पृष्ठभूमि से बचें। पत्ती के सामने का भाग यथासंभव नज़दीक से लें।",
        "guidance_tag": "JPG, JPEG या PNG · अधिकतम स्पष्टता",
        "file_label": "फोटो यहाँ ड्रॉप करें या ब्राउज़ करें",
        "preview_title": "आपकी फोटो",
        "analysis_title": "विश्लेषण के लिए तैयार?",
        "analysis_body": "हमारा मॉडल आपकी फोटो की तुलना 38 पौधों की स्वास्थ्य स्थितियों से करेगा।",
        "button_analyze": "पत्ती का विश्लेषण करें",
        "analysis_complete": "विश्लेषण पूर्ण",
        "status_healthy": "स्वस्थ पत्ती",
        "status_disease": "संभावित रोग",
        "condition_subtext": "दृश्य पैटर्न सबसे अधिक इस स्थिति से मेल खाता है।",
        "healthy_message": "आपके पौधे को स्वस्थ दिख रहा है। नए विकास पर नज़र रखें।",
        "disease_message": "संभावित समस्या का पता चला है। नीचे दी गई देखभाल मार्गदर्शिका पढ़ें।",
        "confidence_label": "मॉडल भरोसा",
        "confidence_subtext": "मॉडल इस परिणाम को कितनी मजबूती से मान रहा है।",
        "high_confidence": "उच्च भरोसे वाला पूर्वानुमान",
        "medium_confidence": "मध्यम भरोसा — छवि की गुणवत्ता की समीक्षा करें।",
        "low_confidence": "कम भरोसा — साफ़ फोटो बेहतर परिणाम दे सकती है।",
        "verification_title": "स्वतंत्र छवि सत्यापन",
        "verification_text": "मॉडल का भरोसा 95% से कम है, इसलिए Gemini छवि का स्वतंत्र रूप से सत्यापन कर रहा है।",
        "gemini_loading": "Gemini पत्ती की छवि का विश्लेषण कर रहा है...",
        "recommendations_title": "सिफ़ारिशें",
        "recommendations_loading": "एआई सिफ़ारिश बनाई जा रही है....",
        "loading_analysis": "पत्ती की छवि का विश्लेषण किया जा रहा है...",
        "progress_label": "विश्वास स्तर",
        "failed_verification": "Gemini के साथ भविष्यवाणी का सत्यापन करने में विफलता।\n\n{error}",
        "failed_recommendation": "एआई सिफ़ारिश बनाने में विफलता।\n\n{error}",
        "footer_text": "LeafLens AI · TensorFlow + Keras + Streamlit · Code Blooded द्वारा निर्मित",
        "language_label": "भाषा",
        "language_note": "अपनी पसंदीदा भाषा चुनें",
        "badge_success": "स्वस्थ पौधा",
        "badge_warning": "ध्यान देने की ज़रूरत",
    },
    "es": {
        "site_title": "LeafLens | IA de salud de plantas",
        "sidebar_brand": "Inteligencia para la salud de las plantas",
        "sidebar_title": "Conoce tus hojas.",
        "sidebar_intro": "Un asistente visual para identificar enfermedades comunes y decidir el mejor cuidado.",
        "sidebar_model": "MODELO",
        "sidebar_coverage": "COBERTURA",
        "sidebar_input": "ENTRADA",
        "sidebar_validation": "VALIDACIÓN",
        "sidebar_footer": "Creado con cuidado por",
        "hero_eyebrow": "Cuidado de plantas con IA",
        "hero_title": "Una vista más clara de\nla salud de la planta.",
        "hero_text": "Sube una foto de una hoja y deja que nuestro modelo identifique enfermedades, explique su confianza y oriente el cuidado adecuado.",
        "upload_title": "Comienza con una foto de hoja",
        "upload_hint": "Usa una imagen clara y bien iluminada con una hoja enfocada.",
        "guidance_title": "Para mejores resultados",
        "guidance_head": "Haz que el diagnóstico sea más preciso.",
        "guidance_body": "Evita sombras, fotos borrosas y fondos complejos. Captura la parte frontal de la hoja lo más cerca posible.",
        "guidance_tag": "JPG, JPEG o PNG · Máxima claridad",
        "file_label": "Arrastra una imagen aquí o explora archivos",
        "preview_title": "Tu imagen",
        "analysis_title": "¿Listo para analizar?",
        "analysis_body": "Nuestro modelo comparará tu imagen con 38 condiciones de salud vegetal.",
        "button_analyze": "Analizar la hoja",
        "analysis_complete": "Análisis completo",
        "status_healthy": "Hoja saludable",
        "status_disease": "Enfermedad posible",
        "condition_subtext": "El patrón visual coincide más estrechamente con esta condición.",
        "healthy_message": "Tu planta parece saludable. Sigue monitoreando su crecimiento.",
        "disease_message": "Se detectó un problema potencial. Revisa la guía de cuidado.",
        "confidence_label": "Confianza del modelo",
        "confidence_subtext": "Qué tan fuerte es el apoyo del modelo a este resultado.",
        "high_confidence": "Predicción de alta confianza",
        "medium_confidence": "Confianza moderada — revisa la calidad de la imagen.",
        "low_confidence": "Confianza baja — una imagen más clara puede ayudar.",
        "verification_title": "Verificación independiente de la imagen",
        "verification_text": "La confianza del modelo está por debajo de 95%, así que Gemini está revisando la imagen de forma independiente antes de dar recomendaciones.",
        "gemini_loading": "Gemini está analizando la imagen de la hoja...",
        "recommendations_title": "Siguientes pasos recomendados",
        "recommendations_loading": "Generando recomendación de IA....",
        "loading_analysis": "Analizando la imagen de la hoja...",
        "progress_label": "Puntuación de confianza",
        "failed_verification": "No se pudo verificar la predicción con Gemini.\n\n{error}",
        "failed_recommendation": "No se pudo generar la recomendación de IA.\n\n{error}",
        "footer_text": "LeafLens AI · TensorFlow + Keras + Streamlit · Creado por Code Blooded",
        "language_label": "Idioma",
        "language_note": "Selecciona tu idioma preferido",
        "badge_success": "Planta saludable",
        "badge_warning": "Necesita atención",
    },
    "fr": {
        "site_title": "LeafLens | IA de santé des plantes",
        "sidebar_brand": "Intelligence pour la santé des plantes",
        "sidebar_title": "Connaissez vos feuilles.",
        "sidebar_intro": "Un assistant visuel pour identifier les maladies courantes et choisir les meilleurs soins.",
        "sidebar_model": "MODÈLE",
        "sidebar_coverage": "COUVERTURE",
        "sidebar_input": "ENTRÉE",
        "sidebar_validation": "VALIDATION",
        "sidebar_footer": "Créé avec soin par",
        "hero_eyebrow": "Soins des plantes pilotés par IA",
        "hero_title": "Une vision plus claire de\nla santé de la plante.",
        "hero_text": "Téléchargez une photo d’une feuille et laissez notre modèle identifier les maladies, expliquer sa confiance et guider le bon soin.",
        "upload_title": "Commencez avec une photo de feuille",
        "upload_hint": "Utilisez une image claire et bien éclairée avec une feuille nette au centre.",
        "guidance_title": "Pour de meilleurs résultats",
        "guidance_head": "Améliorez le diagnostic.",
        "guidance_body": "Évitez les ombres, les photos floues et les arrière-plans chargés. Prenez la face avant de la feuille aussi près que possible.",
        "guidance_tag": "JPG, JPEG ou PNG · Clarté maximale",
        "file_label": "Déposez une image ici ou parcourez les fichiers",
        "preview_title": "Votre image",
        "analysis_title": "Prêt à analyser ?",
        "analysis_body": "Notre modèle comparera votre image à 38 conditions de santé végétale.",
        "button_analyze": "Analyser la feuille",
        "analysis_complete": "Analyse terminée",
        "status_healthy": "Feuille saine",
        "status_disease": "Maladie possible",
        "condition_subtext": "Le motif visuel correspond le plus à cette condition.",
        "healthy_message": "Votre plante semble saine. Continuez à surveiller sa croissance.",
        "disease_message": "Un problème potentiel a été détecté. Consultez le guide d’entretien ci-dessous.",
        "confidence_label": "Confiance du modèle",
        "confidence_subtext": "À quel point le modèle soutient ce résultat.",
        "high_confidence": "Prédiction très fiable",
        "medium_confidence": "Confiance modérée — vérifiez la qualité de l’image.",
        "low_confidence": "Faible confiance — une image plus nette peut aider.",
        "verification_title": "Vérification indépendante de l’image",
        "verification_text": "La confiance du modèle est inférieure à 95 %, donc Gemini vérifie l’image indépendamment avant de donner des conseils de traitement.",
        "gemini_loading": "Gemini analyse l’image de la feuille...",
        "recommendations_title": "Prochaines étapes recommandées",
        "recommendations_loading": "Génération de la recommandation IA....",
        "loading_analysis": "Analyse de la feuille en cours...",
        "progress_label": "Niveau de confiance",
        "failed_verification": "Échec de la vérification de la prédiction avec Gemini.\n\n{error}",
        "failed_recommendation": "Échec de la génération de la recommandation IA.\n\n{error}",
        "footer_text": "LeafLens AI · TensorFlow + Keras + Streamlit · Créé par Code Blooded",
        "language_label": "Langue",
        "language_note": "Sélectionnez votre langue préférée",
        "badge_success": "Plante saine",
        "badge_warning": "Nécessite une attention",
    },
}


def get_translation(key):
    current_language = st.session_state.get("language", "en")
    return TRANSLATIONS.get(current_language, TRANSLATIONS["en"]).get(key, TRANSLATIONS["en"].get(key, key))

# -------------------------------
# Prediction Function
# -------------------------------

def predict_disease(img):

    # Resize Image
    img = img.resize((224, 224))

    # Convert to Array
    img_array = image.img_to_array(img)


    # Add Batch Dimension
    img_array = np.expand_dims(img_array, axis=0)

    # Prediction
    prediction = cnn_model.predict(img_array, verbose=0)

    predicted_index = int(np.argmax(prediction))

    predicted_class = class_names[predicted_index]
    confidence = float(np.max(prediction))
    display_name = (
    predicted_class
    .replace("___", " - ")
    .replace("_", " ")
    .title()
)


    return predicted_class, display_name, confidence

# -------------------------------
# Main Title
# -------------------------------

st.markdown(f'<div class="eyebrow">{get_translation("hero_eyebrow")}</div>', unsafe_allow_html=True)
st.title(get_translation("hero_title"))
st.markdown(f'<p class="hero-copy">{get_translation("hero_text")}</p>', unsafe_allow_html=True)
st.write("")

# -------------------------------
# File Upload
# -------------------------------

upload_col, guidance_col = st.columns([1.35, .65], gap="large")
with upload_col:
    with st.container(border=True):
        st.markdown(f'<div class="upload-title">{get_translation("upload_title")}</div>', unsafe_allow_html=True)
        st.markdown(f'<p class="upload-hint">{get_translation("upload_hint")}</p>', unsafe_allow_html=True)
        uploaded_file = st.file_uploader(
            get_translation("file_label"),
            type=["jpg", "jpeg", "png"],
            label_visibility="collapsed",
        )
with guidance_col:
    with st.container(border=True):
        st.markdown(f'<div class="section-label">{get_translation("guidance_title")}</div>', unsafe_allow_html=True)
        st.markdown(f"### {get_translation('guidance_head')}")
        st.markdown(f'<p class="upload-hint">{get_translation("guidance_body")}</p>', unsafe_allow_html=True)
        st.caption(f'✓ {get_translation("guidance_tag")}')

if uploaded_file is not None:

    img = Image.open(uploaded_file).convert("RGB")
    st.write("")
    preview_col, action_col = st.columns([1, 1], gap="large")
    with preview_col:
        with st.container(border=True):
            st.markdown(f'<div class="section-label">{get_translation("preview_title")}</div>', unsafe_allow_html=True)
            st.image(img, use_container_width=True)
    with action_col:
        with st.container(border=True):
            st.markdown(f'<div class="upload-title">{get_translation("analysis_title")}</div>', unsafe_allow_html=True)
            st.markdown(f'<p class="upload-hint">{get_translation("analysis_body")}</p>', unsafe_allow_html=True)
            predict_clicked = st.button(
                get_translation("button_analyze"),
                type="primary",
                use_container_width=True,
            )

    if predict_clicked:
        with st.spinner(get_translation("loading_analysis")):
            predicted_class, display_name, confidence = predict_disease(img)

        st.write("")
        st.markdown(f'<div class="section-label">{get_translation("analysis_complete")}</div>', unsafe_allow_html=True)
        result_col, confidence_col = st.columns([1.25, .75], gap="large")
        with result_col:
            with st.container(border=True):
                status = get_translation("status_healthy") if "healthy" in predicted_class.lower() else get_translation("status_disease")
                st.markdown(f'<div class="result-card"><div class="label">{status}</div><div class="value">{display_name}</div><div class="subtext">{get_translation("condition_subtext")}</div></div>', unsafe_allow_html=True)
        if "healthy" in predicted_class.lower():
            st.success(get_translation("healthy_message"))
        else:
            st.warning(get_translation("disease_message"))
        with confidence_col:
            with st.container(border=True):
                st.markdown(f'<div class="section-label">{get_translation("confidence_label")}</div>', unsafe_allow_html=True)
                st.metric(get_translation("confidence_label"), f"{confidence:.2%}")
                st.caption(get_translation("confidence_subtext"))
                st.progress(confidence, text=get_translation("progress_label"))
        if confidence >= 0.95:
            st.success(get_translation("high_confidence"))
        elif confidence >= 0.80:
            st.info(get_translation("medium_confidence"))
        else:
            st.warning(get_translation("low_confidence"))

        if confidence < 0.95:
            st.divider()
            with st.container(border=True):
                st.subheader(get_translation("verification_title"))
                st.info(get_translation("verification_text"))

                with st.spinner(get_translation("gemini_loading")):
                    try:
                        verification = verify_prediction_with_image(
                            img,
                            display_name,
                            confidence,
                            st.session_state.get("language", "en"),
                        )
                        st.markdown(verification)
                    except Exception as e:
                        st.error(get_translation("failed_verification").format(error=e))

        elif "healthy" not in predicted_class.lower():
            st.divider()

            with st.container(border=True):
                st.subheader(get_translation("recommendations_title"))

                with st.spinner(get_translation("recommendations_loading")):
                    try:
                        recommendation = get_treatment_recommendation(
                            display_name,
                            st.session_state.get("language", "en"),
                        )
                        st.markdown(recommendation)
                    except Exception as e:
                        st.error(get_translation("failed_recommendation").format(error=e))


            st.divider()

        st.markdown(f'<div class="footer">{get_translation("footer_text")}</div>', unsafe_allow_html=True)