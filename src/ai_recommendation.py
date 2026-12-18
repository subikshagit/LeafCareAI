import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai

PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash").strip()


def _get_client():
    if not GEMINI_API_KEY:
        raise RuntimeError(
            "GEMINI_API_KEY is not configured. Add a Google Gemini API key "
            "to the project .env file to enable Gemini features."
        )
    return genai.Client(api_key=GEMINI_API_KEY)


def _language_instruction(language):
    if language == "ta":
        return (
            "Write the entire response in Tamil (தமிழ்). Translate every heading, "
            "sentence, warning, and recommendation into Tamil. Keep only necessary "
            "technical names, plant names, and chemical names in their standard form."
        )
    return "Write the response in clear, concise English."


def get_treatment_recommendation(disease_name, language="en"):
    prompt = f"""
The predicted plant disease is: {disease_name}.

Provide:
1. Disease Description
2. Symptoms
3. Causes
4. Organic Treatment
5. Chemical Treatment
6. Prevention Tips

Keep the response well-structured and practical.

{_language_instruction(language)}
"""

    response = _get_client().models.generate_content(
        model=GEMINI_MODEL,
        contents=prompt,
    )

    if not response.text:
        raise RuntimeError("Gemini returned an empty recommendation.")

    return response.text


def verify_prediction_with_image(image, predicted_disease, confidence, language="en"):
    prompt = f"""
Analyze the attached plant leaf image independently.

The CNN predicted: {predicted_disease}
CNN confidence: {confidence:.2%}

Determine the most likely plant and disease from the visible symptoms. Explain
whether the CNN prediction is correct. If it is wrong, clearly state the
corrected disease name. If the leaf appears healthy, say so explicitly.
Then provide concise symptoms, causes, treatment, and prevention advice for
your final diagnosis. Do not blindly agree with the CNN prediction.

{_language_instruction(language)}
"""

    response = _get_client().models.generate_content(
        model=GEMINI_MODEL,
        contents=[prompt, image],
    )

    if not response.text:
        raise RuntimeError("Gemini returned an empty image verification.")

    return response.text
