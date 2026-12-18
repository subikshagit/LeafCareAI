# LeafCare AI — Plant Disease Detection

LeafCare AI is a Streamlit application for exploring plant health from leaf
images. Its main workflow runs a bundled TensorFlow/Keras convolutional neural
network (CNN), displays the model's highest-scoring supported class, and
provides optional educational guidance through Google Gemini.

The project also includes a disease reference library, session-only analysis
history, current-session model insights, and a conversational plant-care
assistant. The interface supports English and Tamil.

> **Important:** A model prediction is not a confirmed field diagnosis. Similar
> symptoms can have different causes, and a confidence score is not a measure of
> real-world accuracy. Confirm important treatment decisions with a qualified
> agricultural expert.

## Contents

- [Features](#features)
- [How a prediction works](#how-a-prediction-works)
- [Pages in the application](#pages-in-the-application)
- [Supported model classes](#supported-model-classes)
- [Project structure](#project-structure)
- [Requirements](#requirements)
- [Install and run](#install-and-run)
- [Optional Gemini features](#optional-gemini-features)
- [Tests](#tests)
- [Privacy and limitations](#privacy-and-limitations)
- [Deployment notes](#deployment-notes)
- [Troubleshooting](#troubleshooting)

## Features

- Classifies uploaded leaf images into one of the model's 38 supported classes.
- Shows the predicted plant and condition, the model confidence score, and the
  five highest-scoring outputs.
- Provides a searchable, filterable library generated from the same class list
  used by the model.
- Keeps analysis results and their uploaded images in Streamlit session state
  so they can be reviewed during the current session.
- Summarizes current-session predictions in the Model Insights page.
- Offers optional Gemini-generated care guidance and a separate image-based
  second opinion.
- Includes Plant Disease Copilot for plant-care questions, optional image
  questions, voice input, transcription fallback, and spoken replies.
- Provides shared responsive styling, leaf backgrounds, and English/Tamil UI
  copy.

Gemini features require an API key. The CNN, disease library, history, and
insights do not.

## How a prediction works

1. On **Disease Detection**, upload a JPG, JPEG, or PNG leaf image.
2. The app opens and converts the image to RGB when needed.
3. The app resizes the image to **224 × 224 pixels**, converts it to a
   TensorFlow/Keras image array, and adds a batch dimension.
4. The cached Keras model at
   [`models/best_plant_disease_model.keras`](models/best_plant_disease_model.keras)
   returns scores for the model's 38 output classes.
5. The class with the highest score is mapped to a plant and condition using
   [`src/class_names.py`](src/class_names.py). The app displays that result,
   its score, and the five highest-scoring classes.
6. The result and uploaded image are added to the current Streamlit session's
   history.
7. For non-healthy predictions, the user can optionally request Gemini care
   guidance or ask Gemini to inspect the image independently. These actions are
   user-triggered and do not replace or alter the CNN result.

The Python inference code performs resizing and array conversion; it does not
apply an additional image normalization step. Keep the class list in
[`src/class_names.py`](src/class_names.py) in the same order as the model's
output labels.

## Pages in the application

The primary application is the multipage app launched from `Home.py`.

| Page | What it does |
| --- | --- |
| **Home** | Introduces the app and links to detection and the disease library. |
| **Disease Detection** | Accepts a leaf image, runs the CNN, shows the result, and offers optional Gemini actions. |
| **Plant Disease Copilot** | Supports plant-care chat, image questions, browser speech recognition, audio transcription fallback, and speech playback. Gemini is required for its AI answers and transcription. |
| **Disease Library** | Searches and filters the model's supported classes and displays general educational notes. |
| **Analysis History** | Reviews results from the current Streamlit session, including the image and top model outputs; the user can clear the history. |
| **Model Insights** | Summarizes predictions from the current session. It does not report validation accuracy as live performance. |
| **About / Help** | Explains supported classes, image guidance, FAQs, and model limitations. |

The Disease Library's care and prevention notes are general educational
information, not diagnoses or model predictions.

## Supported model classes

The model has 38 fixed output classes across these plants:

- Apple
- Blueberry
- Cherry (including sour)
- Corn (maize)
- Grape
- Orange
- Peach
- Bell pepper
- Potato
- Raspberry
- Soybean
- Squash
- Strawberry
- Tomato

The exact class names and output order are maintained in
[`src/class_names.py`](src/class_names.py). They are also viewable in the
application's **About / Help** page.

## Project structure

```text
.
├── Home.py                         # Entry point for the multipage Streamlit app
├── pages/                          # Detection, library, history, insights, help, Copilot
├── utils/
│   ├── model.py                    # Cached CNN loading, preprocessing, predictions
│   ├── disease_info.py             # Library entries derived from model classes
│   ├── history.py                  # Session-only analysis history
│   ├── ai_services.py              # Optional Gemini recommendations and verification
│   ├── plant_copilot.py            # Copilot conversation and audio transcription
│   ├── browser_speech.py           # Browser speech-input component
│   ├── voice_assistant.py          # Spoken Copilot responses
│   └── ui.py                       # Shared navigation, translations, and styling
├── components/
│   └── plant_speech/               # Browser speech-recognition component
├── src/
│   ├── class_names.py              # Source of truth for the 38 model classes
│   └── ai_recommendation.py        # Gemini helpers used by the legacy app
├── models/
│   └── best_plant_disease_model.keras
├── assets/
│   └── backgrounds/                # Leaf background images used by the UI
├── notebooks/
│   └── Plant_Disease_Detection.ipynb
├── outputs/                        # Project screenshots and generated visuals
├── tests/
│   └── test_plant_copilot.py
├── app/
│   └── app.py                      # Retained, separate single-page app
├── requirements.txt
├── runtime.txt
├── .env.example                    # Safe template for optional Gemini settings
└── README.md
```

`Home.py` and the scripts in `pages/` make up the primary application. The
separate `app/app.py` is an older single-page implementation and is not the
entry point for the multipage experience.

The training notebook is included, but the inference app uses the bundled
`.keras` model and does not need a dataset directory at runtime.

## Requirements

- Python **3.11** (the deployment runtime is specified in `runtime.txt`).
- The model file at `models/best_plant_disease_model.keras`.
- Internet access and a Gemini API key only for Gemini-powered features.

Dependencies are listed in [`requirements.txt`](requirements.txt), including
Streamlit, TensorFlow, NumPy, Pillow, `google-genai`, and `python-dotenv`.

## Install and run

Run these commands from the project root (the folder containing `Home.py`).

### Windows PowerShell

```powershell
py -3.11 -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
streamlit run Home.py
```

If the Python launcher is unavailable, create the environment with
`python -m venv venv` instead. After Streamlit starts, open the local URL printed
in the terminal (usually `http://localhost:8501`).

### macOS or Linux

```bash
python3.11 -m venv venv
source venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
streamlit run Home.py
```

To run the retained single-page implementation instead:

```bash
streamlit run app/app.py
```

## Optional Gemini features

CNN predictions work without Gemini. Configure Gemini only if you want
AI-generated care guidance, image verification, Copilot answers, or audio
transcription.

1. Copy `.env.example` to `.env` if you do not already have a `.env` file.
2. Add your Google AI Studio API key:

   ```env
   GEMINI_API_KEY=your_google_gemini_api_key
   GEMINI_MODEL=gemini-2.5-flash
   ```

3. Restart Streamlit after changing the environment file.

`GEMINI_MODEL` is optional; the application defaults to `gemini-2.5-flash`.
For Streamlit hosting, configure the same values through the app's secrets
settings instead of committing a `.env` file. Never commit API keys.

## Tests

Run the unit tests from the project root with the project environment active:

```bash
python -m unittest discover -s tests -v
```

For a manual UI check, run the app and try an image upload, the library filters,
history clearing, and—if configured—the Gemini actions and Copilot voice
features.

## Privacy and limitations

- Analysis history, chat state, and uploaded images held by history are kept in
  Streamlit session state; they are not saved to a project database.
- CNN inference runs through the local model file. When a Gemini feature is
  explicitly used, the relevant text, image, or audio is sent to Google's
  Gemini API for that request.
- The model only supports the classes listed in `src/class_names.py`. It cannot
  reliably identify unsupported plants or conditions.
- A high model score does not establish diagnostic accuracy. The repository
  does not include a machine-readable evaluation report, so the app does not
  present validation metrics as current performance.
- Copilot image assessments and care advice are educational and may be
  uncertain. Follow local agricultural guidance, especially before using
  pesticides or other chemicals.

## Deployment notes

For Streamlit Community Cloud or another Streamlit host, use `Home.py` as the
main file and ensure the deployed environment includes
`models/best_plant_disease_model.keras`. Add Gemini credentials through the
host's secrets manager only if those optional features are needed.

The model file is about 128 MiB. If the Git host limits large files, store the
model with Git LFS or another permitted artifact host and make it available at
the expected model path during deployment.

## Troubleshooting

| Problem | What to check |
| --- | --- |
| `CNN model not found` | Confirm `models/best_plant_disease_model.keras` exists and start Streamlit from the project root. |
| Import or dependency errors | Activate the Python 3.11 virtual environment and run `python -m pip install -r requirements.txt`. |
| Gemini reports it is not configured | Add `GEMINI_API_KEY` to `.env` or Streamlit secrets, then restart the app. |
| Port 8501 is already in use | Run `streamlit run Home.py --server.port 8502` and open the URL Streamlit prints. |
| Browser speech recognition is unavailable | Use the Copilot's audio recording/transcription fallback or type a message. Audio transcription requires Gemini configuration. |

