from pathlib import Path

import numpy as np
import streamlit as st
from PIL import Image
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing import image

from src.class_names import CLASS_NAMES

ROOT = Path(__file__).resolve().parent.parent
MODEL_PATH = ROOT / "models" / "best_plant_disease_model.keras"
INPUT_SIZE = (224, 224)


@st.cache_resource
def load_cnn_model():
    if not MODEL_PATH.exists():
        raise FileNotFoundError(f"CNN model not found at {MODEL_PATH}")
    return load_model(MODEL_PATH)


def format_class_name(class_name: str) -> tuple[str, str]:
    plant, _, disease = class_name.partition("___")
    plant_name = plant.replace("_", " ").replace(",", ", ")
    disease_name = disease.replace("_", " ").replace("  ", " ").strip()
    return plant_name, disease_name.title()


def predict_image(uploaded_image: Image.Image) -> dict:
    """Run the same resize/array/batch preprocessing used by the original app."""
    if uploaded_image.mode not in ("RGB", "RGBA"):
        uploaded_image = uploaded_image.convert("RGB")

    resized = uploaded_image.resize(INPUT_SIZE)
    image_array = image.img_to_array(resized)
    batch = np.expand_dims(image_array, axis=0)
    probabilities = load_cnn_model().predict(batch, verbose=0)[0]
    predicted_index = int(np.argmax(probabilities))
    predicted_class = CLASS_NAMES[predicted_index]
    plant_name, disease_name = format_class_name(predicted_class)

    top_indices = np.argsort(probabilities)[-5:][::-1]
    return {
        "class_name": predicted_class,
        "plant": plant_name,
        "disease": disease_name,
        "confidence": float(probabilities[predicted_index]),
        "top_predictions": [
            {
                "class_name": CLASS_NAMES[int(index)],
                "label": format_class_name(CLASS_NAMES[int(index)])[1],
                "confidence": float(probabilities[int(index)]),
            }
            for index in top_indices
        ],
    }


def is_healthy(class_name: str) -> bool:
    return "healthy" in class_name.lower()
