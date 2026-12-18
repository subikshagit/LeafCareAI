from base64 import b64encode
from pathlib import Path

import streamlit as st

LANGUAGES = {
    "English": "en",
    "தமிழ்": "ta",
}

TAMIL = {
    "Intelligent Plant Health · Smarter Farming": "புத்திசாலி தாவர ஆரோக்கியம் · சிறந்த விவசாயம்",
    "Home": "முகப்பு",
    "Disease Detection": "நோய் கண்டறிதல்",
    "Disease Library": "நோய் நூலகம்",
    "Analysis History": "பகுப்பாய்வு வரலாறு",
    "Model Insights": "மாதிரி நுண்ணறிவு",
    "About / Help": "தகவல் / உதவி",
    "CNN inference · 38 supported classes": "CNN கணிப்பு · 38 ஆதரிக்கப்படும் வகைகள்",
    "Primary workflow": "முக்கிய செயல்முறை",
    "Reference center": "குறிப்பு மையம்",
    "Your session": "உங்கள் அமர்வு",
    "Transparent analytics": "தெளிவான பகுப்பாய்வு",
    "Project guide": "திட்ட வழிகாட்டி",
    "Inspect a leaf with confidence.": "நம்பிக்கையுடன் ஒரு இலையை ஆய்வு செய்யுங்கள்.",
    "The disease library.": "நோய் நூலகம்.",
    "Analysis history.": "பகுப்பாய்வு வரலாறு.",
    "Model insights.": "மாதிரி நுண்ணறிவு.",
    "Built to make inspection clearer.": "ஆய்வை எளிதாக்க உருவாக்கப்பட்டது.",
    "A calmer way to inspect plant health": "தாவர ஆரோக்கியத்தை அமைதியாக ஆய்வு செய்யும் வழி",
    "Image-based detection": "பட அடிப்படையிலான கண்டறிதல்",
    "Upload a leaf photo and receive the real CNN classification from the project model.": "இலைப் படத்தைப் பதிவேற்றி, திட்டத்தின் உண்மையான CNN வகைப்படுத்தலைப் பெறுங்கள்.",
    "Clear interpretation": "தெளிவான விளக்கம்",
    "See the predicted condition, affected plant, and model confidence without hidden claims.": "மறைக்கப்பட்ட கூற்றுகள் இல்லாமல் கணிக்கப்பட்ட நிலை, தாவரம் மற்றும் மாதிரி நம்பிக்கையைப் பாருங்கள்.",
    "Better plant education": "சிறந்த தாவரக் கல்வி",
    "Browse supported classes and practical, general care guidance in one place.": "ஆதரிக்கப்படும் வகுப்புகள் மற்றும் நடைமுறை பராமரிப்பு வழிகாட்டுதல்களை ஒரே இடத்தில் பாருங்கள்.",
    "How it works": "இது எப்படி செயல்படுகிறது",
    "Three steps.": "மூன்று படிகள்.",
    "One clearer decision.": "ஒரு தெளிவான முடிவு.",
    "Upload image": "படத்தைப் பதிவேற்றுங்கள்",
    "Choose a clear JPG, JPEG, or PNG leaf image.": "தெளிவான JPG, JPEG அல்லது PNG இலைப் படத்தைத் தேர்வு செய்யுங்கள்.",
    "AI analysis": "AI பகுப்பாய்வு",
    "The preserved 224 × 224 CNN preprocessing pipeline runs inference.": "பாதுகாக்கப்பட்ட 224 × 224 CNN முன்செயலாக்க முறையில் கணிப்பு நடைபெறும்.",
    "View results": "முடிவுகளைப் பாருங்கள்",
    "Review the class, plant, confidence, and optional care guidance.": "வகுப்பு, தாவரம், நம்பிக்கை மற்றும் விருப்ப பராமரிப்பு வழிகாட்டுதலைப் பாருங்கள்.",
    "Supported by the current model": "தற்போதைய மாதிரியால் ஆதரிக்கப்படுகிறது",
    "The plants in your model": "உங்கள் மாதிரியில் உள்ள தாவரங்கள்",
    "supported classes": "ஆதரிக்கப்படும் வகுப்புகள்",
    "No unsupported crops, performance claims, or synthetic categories are displayed.": "ஆதரிக்கப்படாத பயிர்கள், உறுதிப்படுத்தப்படாத செயல்திறன் கூற்றுகள் அல்லது கற்பனை வகைகள் காட்டப்படவில்லை.",
    "Upload one clear image. The application preserves the project's original CNN input size, preprocessing, class mapping, and output interpretation.": "ஒரு தெளிவான படத்தை பதிவேற்றுங்கள். இந்த பயன்பாடு திட்டத்தின் அசல் CNN உள்ளீட்டு அளவு, முன்செயலாக்கம், வகுப்பு வரைபடம் மற்றும் வெளியீட்டு விளக்கத்தைப் பாதுகாக்கிறது.",
    "Browse the exact classes supported by the trained CNN. Educational notes are general guidance, not model predictions.": "பயிற்சி பெற்ற CNN ஆதரிக்கும் சரியான வகுப்புகளைப் பாருங்கள். கல்விக் குறிப்புகள் பொதுவான வழிகாட்டுதல்கள்; அவை மாதிரி கணிப்புகள் அல்ல.",
    "Review results from this browser session. History is held in Streamlit session state and is not permanently stored.": "இந்த உலாவி அமர்வின் முடிவுகளைப் பாருங்கள். வரலாறு Streamlit அமர்வு நிலையில் மட்டுமே உள்ளது; நிரந்தரமாக சேமிக்கப்படாது.",
    "This view reports only current-session prediction activity. It does not present validation accuracy as live performance.": "இந்தப் பக்கம் தற்போதைய அமர்வின் கணிப்பு செயல்பாட்டை மட்டுமே காட்டுகிறது. சரிபார்ப்பு துல்லியம் நேரடி செயல்திறனாக காட்டப்படவில்லை.",
    "LeafCare AI connects a trained image classifier with a calm, understandable interface for plant health exploration.": "LeafCare AI, பயிற்சி பெற்ற பட வகைப்படுத்தியை எளிய மற்றும் புரிந்துகொள்ளக்கூடிய தாவர ஆரோக்கிய இடைமுகத்துடன் இணைக்கிறது.",
    "Healthy Plants Start with AI.": "ஆரோக்கியமான தாவரங்கள் AI மூலம் தொடங்குகின்றன.",
    "Turn a simple leaf image into a thoughtful starting point for plant care. LeafCare AI uses your trained CNN to identify supported plant conditions with transparent model confidence.": "ஒரு எளிய இலைப் படத்தை தாவர பராமரிப்புக்கான தெளிவான தொடக்கமாக மாற்றுங்கள். LeafCare AI உங்கள் பயிற்சி பெற்ற CNN மூலம் ஆதரிக்கப்படும் தாவர நிலைகளை வெளிப்படையான நம்பிக்கை மதிப்புடன் கண்டறிகிறது.",
    "Detect Disease  →": "நோயைக் கண்டறியுங்கள்  →",
    "Explore Disease Library": "நோய் நூலகத்தைப் பாருங்கள்",
    "From a photo to a practical next step.": "ஒரு புகைப்படத்திலிருந்து நடைமுறை அடுத்த படி.",
    "Inspect a leaf with confidence.": "நம்பிக்கையுடன் ஒரு இலையை ஆய்வு செய்யுங்கள்.",
    "Upload one clear image. The application preserves the project's original CNN input size, preprocessing, class mapping, and output interpretation.": "ஒரு தெளிவான படத்தை பதிவேற்றுங்கள். இந்த பயன்பாடு திட்டத்தின் அசல் CNN உள்ளீட்டு அளவு, முன்செயலாக்கம், வகுப்பு வரைபடம் மற்றும் வெளியீட்டு விளக்கத்தைப் பாதுகாக்கிறது.",
    "Drop a JPG, JPEG, or PNG image here": "JPG, JPEG அல்லது PNG படத்தை இங்கே இடுங்கள்",
    "Image checklist": "பட சரிபார்ப்பு பட்டியல்",
    "Make the result useful": "முடிவை பயனுள்ளதாக மாற்றுங்கள்",
    "Analyze Plant": "தாவரத்தைப் பகுப்பாய்வு செய்யுங்கள்",
    "Preview": "முன்னோட்டம்",
    "Ready when you are": "நீங்கள் தயாரானதும் தொடங்கலாம்",
    "Analyze this plant image": "இந்த தாவரப் படத்தைப் பகுப்பாய்வு செய்யுங்கள்",
    "The model will compare the image with all 38 supported classes.": "மாதிரி இந்தப் படத்தை ஆதரிக்கப்படும் 38 வகுப்புகளுடன் ஒப்பிடும்.",
    "Analysis complete": "பகுப்பாய்வு முடிந்தது",
    "Model confidence": "மாதிரி நம்பிக்கை",
    "Confidence score": "நம்பிக்கை மதிப்பெண்",
    "Automatic analysis": "தானியங்கி பகுப்பாய்வு",
    "Your result is ready": "உங்கள் முடிவு தயாராக உள்ளது",
    "Use one leaf, good natural light, a steady camera, and a simple background. The classifier is not a replacement for an agronomist.": "ஒரு இலையை மட்டும், நல்ல இயற்கை வெளிச்சத்தில், நிலையான கேமராவுடன், எளிய பின்னணியில் படமெடுக்கவும். இந்த வகைப்படுத்தி வேளாண் நிபுணருக்கு மாற்றாகாது.",
    "The model will compare the image with all 38 supported classes.": "மாதிரி இந்தப் படத்தை ஆதரிக்கப்படும் 38 வகுப்புகளுடன் ஒப்பிடும்.",
    "Running CNN inference…": "CNN கணிப்பு நடைபெறுகிறது…",
    "Healthy pattern detected": "ஆரோக்கியமான வடிவம் கண்டறியப்பட்டது",
    "Potential disease detected": "சாத்தியமான நோய் கண்டறியப்பட்டது",
    "Affected plant · ": "பாதிக்கப்பட்ட தாவரம் · ",
    "This is the class with the highest model output for this image.": "இந்தப் படத்திற்கு மாதிரி வழங்கிய அதிகபட்ச வெளியீட்டு வகுப்பு இதுவாகும்.",
    "Confidence is the CNN output score, not a guarantee of field diagnosis.": "நம்பிக்கை மதிப்பு CNN வெளியீட்டு மதிப்பாகும்; இது வயல் நோயறிதலுக்கான உத்தரவாதம் அல்ல.",
    "Optional AI guidance": "விருப்ப AI வழிகாட்டுதல்",
    "Care recommendation": "பராமரிப்பு பரிந்துரை",
    "Generate care guidance": "பராமரிப்பு வழிகாட்டுதலை உருவாக்குங்கள்",
    "Preparing educational care guidance…": "கல்வி சார்ந்த பராமரிப்பு வழிகாட்டுதல் தயாராகிறது…",
    "Optional second opinion": "விருப்ப இரண்டாவது கருத்து",
    "Verify with image AI": "பட AI மூலம் சரிபார்க்கவும்",
    "Uses Gemini only when configured and does not replace the CNN result.": "Gemini அமைக்கப்பட்டிருந்தால் மட்டுமே பயன்படுத்தப்படும்; CNN முடிவுக்கு மாற்றாகாது.",
    "Verify prediction": "கணிப்பைச் சரிபார்க்கவும்",
    "Reviewing image independently…": "படம் தனியாக ஆய்வு செய்யப்படுகிறது…",
    "Analyze another image": "மற்றொரு படத்தைப் பகுப்பாய்வு செய்யுங்கள்",
    "Upload an image above to preview it and start a real CNN analysis.": "முன்னோட்டம் பார்க்கவும் உண்மையான CNN பகுப்பாய்வைத் தொடங்கவும் மேலே ஒரு படத்தைப் பதிவேற்றுங்கள்.",
    "The disease library.": "நோய் நூலகம்.",
    "Search disease or plant": "நோய் அல்லது தாவரத்தைத் தேடுங்கள்",
    "Plant": "தாவரம்",
    "Category": "வகை",
    "All plants": "அனைத்து தாவரங்களும்",
    "All categories": "அனைத்து வகைகளும்",
    "Healthy": "ஆரோக்கியம்",
    "Fungal / leaf disease": "பூஞ்சை / இலை நோய்",
    "Viral": "வைரஸ் நோய்",
    "Pest": "பூச்சி",
    "Bacterial / other": "பாக்டீரியா / பிற",
    "Common signs": "பொதுவான அறிகுறிகள்",
    "General care": "பொதுவான பராமரிப்பு",
    "Prevention": "தடுப்பு",
    "No supported classes match those filters.": "இந்த வடிகட்டிகளுக்கு பொருந்தும் வகுப்புகள் இல்லை.",
    "This file could not be read as a valid image. Please choose a JPG, JPEG, or PNG file.": "இந்த கோப்பை சரியான படமாகப் படிக்க முடியவில்லை. JPG, JPEG அல்லது PNG கோப்பைத் தேர்வு செய்யுங்கள்.",
    "The model could not complete this prediction: ": "மாதிரியால் இந்தக் கணிப்பை முடிக்க முடியவில்லை: ",
    "Care guidance is unavailable: ": "பராமரிப்பு வழிகாட்டுதல் கிடைக்கவில்லை: ",
    "Image verification is unavailable: ": "பட சரிபார்ப்பு கிடைக்கவில்லை: ",
    "Use one leaf, good natural light, a steady camera, and a simple background. The classifier is not a replacement for an agronomist.": "ஒரு இலையை மட்டும், நல்ல இயற்கை வெளிச்சத்தில், நிலையான கேமராவுடன், எளிய பின்னணியில் படமெடுக்கவும். இந்த வகைப்படுத்தி வேளாண் நிபுணருக்கு மாற்றாகாது.",
    "Try tomato, rust, healthy…": "தக்காளி, துரு, ஆரோக்கியம்… முயற்சிக்கவும்",
    "Session analyses": "அமர்வு பகுப்பாய்வுகள்",
    "Current Streamlit session": "தற்போதைய Streamlit அமர்வு",
    "Classes observed": "காணப்பட்ட வகுப்புகள்",
    "Unique CNN outputs": "தனித்துவமான CNN வெளியீடுகள்",
    "Mean confidence": "சராசரி நம்பிக்கை",
    "Prediction output average": "கணிப்பு வெளியீட்டின் சராசரி",
    "Prediction distribution": "கணிப்பு விநியோகம்",
    "Classes returned this session": "இந்த அமர்வில் கிடைத்த வகுப்புகள்",
    "Run an analysis to populate this chart.": "இந்த விளக்கப்படத்தை நிரப்ப ஒரு பகுப்பாய்வை இயக்குங்கள்.",
    "Model contract": "மாதிரி ஒப்பந்தம்",
    "What is verified": "சரிபார்க்கப்பட்டது என்ன",
    "Validation metrics are not repeated here because this repository does not include a machine-readable evaluation report.": "இந்தக் களஞ்சியத்தில் இயந்திரம் படிக்கக்கூடிய மதிப்பீட்டு அறிக்கை இல்லாததால் சரிபார்ப்பு அளவீடுகள் இங்கே காட்டப்படவில்லை.",
    "Architecture: CNN / Keras": "கட்டமைப்பு: CNN / Keras",
    "Input: 224 × 224 image": "உள்ளீடு: 224 × 224 படம்",
    "Output: 38 class probabilities": "வெளியீடு: 38 வகுப்பு நிகழ்தகவுகள்",
    "Preprocessing: resize, convert to array, add batch dimension": "முன்செயலாக்கம்: அளவு மாற்றம், வரிசை மாற்றம், தொகுதி பரிமாணம் சேர்த்தல்",
    "Source: best_plant_disease_model.keras": "மூலம்: best_plant_disease_model.keras",
    "of": "இல்",
    "supported classes": "ஆதரிக்கப்படும் வகுப்புகள்",
    "model confidence": "மாதிரி நம்பிக்கை",
    "No analyses yet": "இன்னும் பகுப்பாய்வுகள் இல்லை",
    "Your completed analyses will appear here during this session.": "இந்த அமர்வில் முடிக்கப்பட்ட பகுப்பாய்வுகள் இங்கே தோன்றும்.",
    "Clear session history": "அமர்வு வரலாற்றை அழிக்கவும்",
    "Confirm clear": "அழிப்பதை உறுதிப்படுத்தவும்",
    "Keep history": "வரலாற்றை வைத்திருக்கவும்",
    "This will remove all analyses from the current session.": "இது தற்போதைய அமர்விலுள்ள அனைத்து பகுப்பாய்வுகளையும் நீக்கும்.",
    "View top model outputs": "முக்கிய மாதிரி வெளியீடுகளைப் பார்க்கவும்",
    "Purpose": "நோக்கம்",
    "What the platform does": "தளம் செய்வது என்ன",
    "How to capture a useful image": "பயனுள்ள படத்தை எடுப்பது எப்படி",
    "Responsible use": "பொறுப்பான பயன்பாடு",
    "Know the limits": "வரம்புகளை அறியுங்கள்",
    "Supported classes": "ஆதரிக்கப்படும் வகுப்புகள்",
    "Frequently asked questions": "அடிக்கடி கேட்கப்படும் கேள்விகள்",
    "Supported class mapping": "ஆதரிக்கப்படும் வகுப்பு வரைபடம்",
    "The CNN receives a leaf image, resizes it to 224 × 224 pixels, converts it to an array, adds a batch dimension, and returns probabilities across the 38 classes used during training.": "CNN ஒரு இலைப் படத்தைப் பெற்று, அதை 224 × 224 பிக்சல்களாக மாற்றி, வரிசையாக மாற்றி, தொகுதி பரிமாணத்தைச் சேர்த்து, பயிற்சியில் பயன்படுத்தப்பட்ட 38 வகுப்புகளுக்கான நிகழ்தகவுகளை வழங்குகிறது.",
    "Photograph one leaf in natural, even light.": "சமமான இயற்கை வெளிச்சத்தில் ஒரு இலையை மட்டும் புகைப்படம் எடுக்கவும்.",
    "Keep the leaf sharp and fill most of the frame.": "இலையைத் தெளிவாக வைத்து, படத்தின் பெரும்பகுதியை நிரப்பவும்.",
    "Avoid glare, heavy shadows, and clutter.": "பிரகாசமான பிரதிபலிப்பு, அதிக நிழல் மற்றும் குழப்பமான பின்னணியைத் தவிர்க்கவும்.",
    "Use a representative symptom rather than an extreme close-up.": "மிகவும் நெருக்கமான படத்திற்கு பதிலாக, அறிகுறியை தெளிவாகக் காட்டும் படத்தைப் பயன்படுத்தவும்.",
    "A high confidence score is not proof of a field diagnosis. Similar symptoms can have different causes, and image quality or unseen conditions can affect results. Confirm important decisions with a qualified agronomist or local extension service.": "அதிக நம்பிக்கை மதிப்பு வயல் நோயறிதலுக்கான சான்றல்ல. ஒரே போன்ற அறிகுறிகளுக்கு வெவ்வேறு காரணங்கள் இருக்கலாம்; படத் தரமும் தெரியாத நிலைகளும் முடிவை பாதிக்கலாம். முக்கிய முடிவுகளை தகுதியான வேளாண் நிபுணரிடம் உறுதிப்படுத்தவும்.",
    "The model currently contains 38 classes. The library page is generated directly from the project class mapping.": "இந்த மாதிரியில் தற்போது 38 வகுப்புகள் உள்ளன. நூலகப் பக்கம் திட்டத்தின் வகுப்பு வரைபடத்திலிருந்து நேரடியாக உருவாக்கப்படுகிறது.",
    "Does history persist after I close the app?": "பயன்பாட்டை மூடிய பிறகும் வரலாறு தொடருமா?",
    "No. The initial implementation stores history in Streamlit session state only.": "இல்லை. இந்த ஆரம்ப பதிப்பு வரலாற்றை Streamlit அமர்வு நிலையில் மட்டுமே சேமிக்கிறது.",
    "Does the app need Gemini to predict?": "கணிப்புக்கு இந்த பயன்பாட்டுக்கு Gemini தேவையா?",
    "No. CNN prediction works without Gemini. Gemini is optional for verification and care guidance.": "இல்லை. CNN கணிப்பு Gemini இல்லாமலும் செயல்படும். சரிபார்ப்பு மற்றும் பராமரிப்பு வழிகாட்டுதலுக்கு Gemini விருப்பமானது.",
    "Can I use a phone photo?": "தொலைபேசி புகைப்படத்தைப் பயன்படுத்தலாமா?",
    "Yes, when the image is clear, well lit, and contains a representative leaf.": "ஆம். படம் தெளிவாகவும் நல்ல வெளிச்சத்துடனும், அறிகுறியை காட்டும் இலையுடனும் இருக்க வேண்டும்.",
    "Does the model support every plant?": "இந்த மாதிரி அனைத்து தாவரங்களையும் ஆதரிக்கிறதா?",
    "No. It only supports the 38 classes shown in the Disease Library.": "இல்லை. நோய் நூலகத்தில் காட்டப்படும் 38 வகுப்புகளை மட்டுமே ஆதரிக்கிறது.",
    "38 supported classes": "38 ஆதரிக்கப்படும் வகுப்புகள்",
    "CNN-powered": "CNN மூலம் இயக்கப்படுகிறது",
    "Session-aware history": "அமர்வு வரலாறு",
    "Analysis history.": "பகுப்பாய்வு வரலாறு.",
    "Model insights.": "மாதிரி நுண்ணறிவு.",
    "The disease library.": "நோய் நூலகம்.",
    "Built to make inspection clearer.": "ஆய்வை எளிதாக்க உருவாக்கப்பட்டது.",
    "Language": "மொழி",
    "English": "ஆங்கிலம்",
    "தமிழ்": "தமிழ்",
    "Plant": "தாவரம்",
    "Category": "வகை",
    "All plants": "அனைத்து தாவரங்களும்",
    "All categories": "அனைத்து வகைகளும்",
    "Search disease or plant": "நோய் அல்லது தாவரத்தைத் தேடுங்கள்",
    "Try tomato, rust, healthy…": "தக்காளி, துரு, ஆரோக்கியம் எனத் தேடுங்கள்…",
    "of": "இல்",
    "Educational decision support, not a substitute for local agronomy.": "கல்வி சார்ந்த முடிவு உதவி மட்டுமே; உள்ளூர் வேளாண் நிபுணர் ஆலோசனைக்கு மாற்றாகாது.",
}


def text(value: str) -> str:
    """Return the shared UI copy in the selected language."""
    if st.session_state.get("language", "en") == "ta":
        return TAMIL.get(value, value)
    return value


@st.cache_data(show_spinner=False)
def _background_image_data_uri(filename: str) -> str:
    image_path = Path(__file__).resolve().parent.parent / "assets" / "backgrounds" / filename
    image_data = b64encode(image_path.read_bytes()).decode("ascii")
    return f"data:image/png;base64,{image_data}"


def inject_styles(background: str = "botanical") -> None:
    background_files = {
        "botanical": "botanical.png",
        "dark-leaves": "dark-leaves.png",
        "sunlit-leaves": "sunlit-leaves.png",
    }
    background_image = _background_image_data_uri(background_files[background])
    styles = """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&display=swap');
        :root {
            --forest: #12372a;
            --deep: #0c2a1e;
            --leaf: #1b8a5a;
            --sage: #dce8df;
            --cream: #f8faf6;
            --ink: #202923;
            --muted: #78847b;
            --line: #e2e9e3;
            --surface: #ffffff;
        }
        .stApp {
            background-color: var(--cream);
            background-image:
                linear-gradient(rgba(248, 250, 246, .74), rgba(248, 250, 246, .74)),
                url("__BACKGROUND_IMAGE__");
            background-position: center, center;
            background-size: cover, cover;
            background-attachment: fixed, fixed;
            background-repeat: no-repeat, no-repeat;
            color: var(--ink);
            font-family: 'DM Sans', Inter, system-ui, sans-serif;
        }
        [data-testid="stHeader"] { background: transparent; }
        [data-testid="stSidebar"] { display: none !important; }
        [data-testid="stSidebarNav"] { display: none !important; }
        [data-testid="stSidebarCollapsedControl"] { display: none !important; }
        .block-container {
            max-width: 1280px;
            padding: 2.25rem clamp(1.25rem, 3vw, 3rem) 3.5rem;
        }
        section[data-testid="stMain"] .stMarkdown,
        section[data-testid="stMain"] .stMarkdown p,
        section[data-testid="stMain"] .stMarkdown li,
        section[data-testid="stMain"] .stMarkdown b,
        section[data-testid="stMain"] h1,
        section[data-testid="stMain"] h2,
        section[data-testid="stMain"] h3,
        section[data-testid="stMain"] .stCaption,
        section[data-testid="stMain"] label,
        section[data-testid="stMain"] [data-testid="stWidgetLabel"] p,
        section[data-testid="stMain"] [data-testid="stWidgetLabel"] span {
            color: var(--ink);
            opacity: 1;
        }
        section[data-testid="stMain"] .stMarkdown .muted,
        section[data-testid="stMain"] .stMarkdown .small,
        section[data-testid="stMain"] .stMarkdown .footer {
            color: var(--muted);
            opacity: 1;
        }
        h1, h2, h3 {
            color: var(--ink);
            font-family: 'DM Sans', Inter, system-ui, sans-serif;
            letter-spacing: -.035em;
        }
        h1 {
            font-size: clamp(2.15rem, 4.5vw, 3.6rem) !important;
            line-height: 1.08 !important;
        }
        h2 { font-size: clamp(1.7rem, 3vw, 2.1rem) !important; }
        h3 { font-size: 1.2rem !important; }
        .eyebrow {
            color: var(--leaf);
            font-size: .72rem;
            font-weight: 700;
            letter-spacing: .14em;
            text-transform: uppercase;
        }
        .muted { color: var(--muted); line-height: 1.7; }
        .card {
            background: var(--surface);
            border: 1px solid var(--line);
            border-radius: 18px;
            padding: 1.35rem;
            box-shadow: 0 10px 28px rgba(18, 55, 42, .045);
        }
        .dark-card {
            background: var(--forest);
            color: #fff !important;
            border-radius: 22px;
            padding: clamp(1.4rem, 3vw, 2rem);
            box-shadow: 0 16px 38px rgba(18, 55, 42, .14);
        }
        section[data-testid="stMain"] .dark-card,
        section[data-testid="stMain"] .dark-card p,
        section[data-testid="stMain"] .dark-card b,
        section[data-testid="stMain"] .dark-card h2,
        section[data-testid="stMain"] .dark-card h3,
        section[data-testid="stMain"] .dark-card span { color: #fff !important; }
        .dark-card .eyebrow { color: #d8f3df !important; }
        .pill {
            display: inline-block;
            background: var(--sage);
            color: var(--forest);
            border-radius: 999px;
            padding: .38rem .72rem;
            font-size: .75rem;
            font-weight: 700;
        }
        .metric { font-size: 2rem; font-weight: 700; color: var(--forest); }
        .small { font-size: .82rem; color: var(--muted); }
        [data-testid="stMetricValue"] {
            color: var(--forest);
            font-weight: 700;
        }
        [data-testid="stMetricLabel"] { color: var(--muted); }
        section[data-testid="stMain"] [data-testid="stImage"] img {
            border-radius: 12px;
        }
        section[data-testid="stMain"] [data-testid="stVerticalBlockBorderWrapper"] {
            background: var(--surface);
            border-color: var(--line) !important;
            border-radius: 18px;
            box-shadow: 0 8px 24px rgba(18, 55, 42, .035);
        }
        .stButton > button {
            background: var(--forest) !important;
            border: 1px solid var(--forest) !important;
            color: #fff !important;
            border-radius: 12px;
            min-height: 2.8rem;
            font-weight: 700;
            transition: background .16s ease, box-shadow .16s ease, transform .16s ease;
        }
        .stButton > button *,
        .stButton > button:hover { color: #fff !important; }
        .stButton > button:hover {
            background: #1b6e4a !important;
            border-color: #1b6e4a !important;
            transform: translateY(-1px);
        }
        .stButton > button[data-testid="stBaseButton-secondary"] {
            background: #fff !important;
            border-color: #cbd9ce !important;
            color: var(--forest) !important;
        }
        .stButton > button[data-testid="stBaseButton-secondary"] *,
        .stButton > button[data-testid="stBaseButton-secondary"]:hover {
            color: var(--forest) !important;
        }
        .stButton > button[data-testid="stBaseButton-secondary"]:hover {
            background: #f0f6f1 !important;
            border-color: #9ab5a1 !important;
        }
        section[data-testid="stMain"] button[data-testid="stBaseButton-primaryFormSubmit"] {
            background: var(--forest) !important;
            border: 1px solid var(--forest) !important;
            color: #fff !important;
            border-radius: 12px;
            min-height: 2.8rem;
            font-weight: 700;
        }
        section[data-testid="stMain"] button[data-testid="stBaseButton-primaryFormSubmit"] * {
            color: #fff !important;
        }
        section[data-testid="stMain"] button[data-testid="stBaseButton-primaryFormSubmit"]:hover {
            background: #1b6e4a !important;
            border-color: #1b6e4a !important;
        }
        .stButton > button:focus-visible {
            outline: 3px solid #8cc9a5 !important;
            outline-offset: 2px;
        }
        [data-testid="stFileUploader"] { padding: .25rem; }
        section[data-testid="stMain"] [data-testid="stFileUploaderDropzone"] {
            background: #f0f6f1 !important;
            border: 1px dashed #a8c6b0 !important;
            border-radius: 14px;
        }
        section[data-testid="stMain"] [data-testid="stFileUploaderDropzoneInstructions"],
        section[data-testid="stMain"] [data-testid="stFileUploaderDropzoneInstructions"] * {
            color: #315244 !important;
            opacity: 1 !important;
        }
        section[data-testid="stMain"] [data-testid="stFileUploader"] button,
        section[data-testid="stMain"] [data-testid="stFileUploader"] button * {
            color: #fff !important;
            background: var(--forest) !important;
        }
        [data-testid="stAlertContainer"],
        [data-testid="stAlertContainer"] p,
        [data-testid="stAlertContainer"] span {
            color: #244237 !important;
            opacity: 1 !important;
        }
        section[data-testid="stMain"] input,
        section[data-testid="stMain"] textarea {
            color: var(--ink) !important;
            background: #fff;
            border-color: var(--line);
            border-radius: 10px;
        }
        section[data-testid="stMain"] [data-baseweb="select"] {
            background: var(--forest) !important;
            border: 1px solid var(--forest) !important;
            border-radius: 10px !important;
        }
        section[data-testid="stMain"] [data-baseweb="select"] *,
        section[data-testid="stMain"] [data-baseweb="select"] svg {
            color: #fff !important;
            fill: #fff !important;
            font-weight: 500 !important;
        }
        section[data-testid="stMain"] [data-baseweb="select"] input {
            color: #fff !important;
            -webkit-text-fill-color: #fff !important;
            caret-color: #fff !important;
        }
        [data-baseweb="popover"] [role="listbox"],
        [data-baseweb="popover"] [role="option"],
        [data-baseweb="menu"] [role="option"] {
            background: #fff !important;
            color: var(--ink) !important;
        }
        [data-baseweb="popover"] [role="option"] *,
        [data-baseweb="menu"] [role="option"] * { color: var(--ink) !important; }
        [data-baseweb="popover"] [aria-selected="true"],
        [data-baseweb="menu"] [aria-selected="true"] {
            background: #e5f2e8 !important;
            color: var(--forest) !important;
        }
        section[data-testid="stMain"] [data-testid="stWidgetLabel"] label,
        section[data-testid="stMain"] [data-testid="stWidgetLabel"] p {
            font-weight: 600 !important;
            color: var(--ink) !important;
        }
        [data-testid="stSidebar"] [data-baseweb="select"] {
            background: var(--forest) !important;
            border-radius: 10px;
        }
        [data-testid="stSidebar"] [data-baseweb="select"] * {
            color: #fff !important;
            font-weight: 700 !important;
        }
        .hero-image {
            border-radius: 24px;
            min-height: 380px;
            background:
                linear-gradient(135deg, rgba(11, 65, 46, .18), rgba(11, 65, 46, .72)),
                url('https://images.unsplash.com/photo-1497250681960-ef046c08a56e?auto=format&fit=crop&w=1200&q=85')
                center / cover;
        }
        .step-number { font-size: .75rem; color: var(--leaf); font-weight: 700; letter-spacing: .12em; }
        .home-trust-row {
            display: flex;
            flex-wrap: wrap;
            gap: .55rem;
            margin-top: 1.5rem;
        }
        .st-key-app-navbar {
            position: relative;
            z-index: 20;
            background: rgba(255, 255, 255, .96);
            border: 1px solid var(--line);
            border-radius: 20px;
            padding: .7rem 1rem .6rem;
            margin: .2rem 0 2rem;
            box-shadow: 0 10px 28px rgba(18, 55, 42, .06);
        }
        .app-navbar-brand {
            display: flex;
            align-items: center;
            gap: .7rem;
            min-height: 2.7rem;
            color: var(--forest);
            font-weight: 700;
            white-space: nowrap;
        }
        .app-navbar-mark {
            display: grid;
            place-items: center;
            width: 2.45rem;
            height: 2.45rem;
            flex: 0 0 auto;
            border-radius: 13px;
            background: #e2efe5;
            color: var(--forest);
            font-size: 1.15rem;
        }
        .app-navbar-name { font-size: 1rem; letter-spacing: -.025em; }
        .app-navbar-name span { color: var(--leaf); }
        .app-navbar-tagline {
            display: block;
            color: var(--muted);
            font-size: .72rem;
            font-weight: 500;
            letter-spacing: 0;
        }
        .st-key-app-navbar [data-baseweb="select"] {
            background: var(--forest) !important;
            border-radius: 10px;
        }
        section[data-testid="stMain"] .st-key-app-navbar [data-baseweb="select"] *,
        section[data-testid="stMain"] .st-key-app-navbar [data-baseweb="select"] svg {
            color: #fff !important;
            fill: #fff !important;
            font-weight: 700 !important;
        }
        section[data-testid="stMain"] .st-key-app-navbar [data-baseweb="select"] input {
            color: #fff !important;
            -webkit-text-fill-color: #fff !important;
            caret-color: #fff !important;
        }
        .st-key-app-navbar-links {
            max-width: 100%;
            overflow-x: auto;
            scrollbar-width: none;
        }
        .st-key-app-navbar-links::-webkit-scrollbar { display: none; }
        .st-key-app-navbar-links [data-testid="stPageLink"],
        .st-key-app-navbar-links .stMarkdown {
            width: auto;
            flex: 0 0 auto;
        }
        .st-key-app-navbar-links a,
        .st-key-app-navbar-links .app-nav-current {
            display: flex;
            align-items: center;
            width: auto;
            min-height: 2.4rem;
            padding: .45rem .7rem;
            border: 1px solid var(--forest);
            border-radius: 11px;
            background: var(--forest);
            color: #fff !important;
            font-size: .84rem;
            font-weight: 600;
            line-height: 1.2;
            text-decoration: none !important;
            white-space: nowrap;
            transition: background .16s ease, color .16s ease, border-color .16s ease;
        }
        .st-key-app-navbar-links a *,
        .st-key-app-navbar-links .app-nav-current * {
            color: #fff !important;
        }
        .st-key-app-navbar-links a:hover {
            background: #1b6e4a;
            border-color: #1b6e4a;
            color: #fff !important;
        }
        .st-key-app-navbar-links a[aria-current="page"],
        .st-key-app-navbar-links .app-nav-current {
            background: #1b6e4a;
            border-color: #1b6e4a;
            color: #fff !important;
            font-weight: 700;
        }
        .footer {
            border-top: 1px solid var(--line);
            margin-top: 3.5rem;
            padding-top: 1.25rem;
            color: var(--muted);
            font-size: .82rem;
        }
        @media (max-width: 700px) {
            .block-container { padding: 1.5rem 1rem 2.5rem; }
            .hero-image { min-height: 250px; }
            .st-key-app-navbar {
                position: sticky;
                top: .25rem;
                padding: .65rem .7rem .55rem;
                margin: 0 0 1.5rem;
                border-radius: 16px;
                backdrop-filter: blur(12px);
            }
            .app-navbar-tagline { display: none; }
            .st-key-app-navbar-links a,
            .st-key-app-navbar-links .app-nav-current {
                min-height: 2.25rem;
                padding: .4rem .6rem;
                font-size: .8rem;
            }
        }
        </style>
        """
    st.markdown(styles.replace("__BACKGROUND_IMAGE__", background_image), unsafe_allow_html=True)


def app_navigation() -> None:
    if "language" not in st.session_state:
        st.session_state.language = "en"

    pages = [
        (":material/home:", "Home", "Home.py"),
        (":material/biotech:", "Disease Detection", "pages/1_Disease_Detection.py"),
        (":material/psychiatry:", "Plant Disease Copilot", "pages/6_Plant_Disease_Copilot.py"),
        (":material/menu_book:", "Disease Library", "pages/2_Disease_Library.py"),
        (":material/history:", "Analysis History", "pages/3_Analysis_History.py"),
        (":material/monitoring:", "Model Insights", "pages/4_Model_Insights.py"),
        (":material/info:", "About / Help", "pages/5_About.py"),
    ]

    with st.container(key="app-navbar"):
        with st.container(
            key="app-navbar-brand-row",
            horizontal=True,
            vertical_alignment="center",
            gap="large",
        ):
            st.markdown(
                f"""
                <div class="app-navbar-brand">
                    <span class="app-navbar-mark">✦</span>
                    <span class="app-navbar-name">LeafCare <span>AI</span>
                        <small class="app-navbar-tagline">{text("Intelligent Plant Health · Smarter Farming")}</small>
                    </span>
                </div>
                """,
                unsafe_allow_html=True,
            )
            selected = st.selectbox(
                text("Language"),
                list(LANGUAGES.keys()),
                index=0 if st.session_state.language == "en" else 1,
                key="ui_language",
                label_visibility="collapsed",
                width=150,
            )
            st.session_state.language = LANGUAGES[selected]

    if st.session_state.language == "ta":
        st.markdown(
            """
            <style>
            [data-testid="stFileUploaderDropzoneInstructions"] > div,
            [data-testid="stFileUploaderDropzoneInstructions"] small {
                visibility:hidden!important;
                font-size:0!important;
            }
            [data-testid="stFileUploaderDropzoneInstructions"]::after {
                content:"படத்தை இங்கே இழுத்து விடுங்கள்\\A JPG, JPEG, PNG · அதிகபட்சம் 200MB";
                white-space:pre;
                visibility:visible;
                display:block;
                color:#315244!important;
                font-size:.85rem!important;
                font-weight:700;
                line-height:1.6;
            }
            [data-testid="stFileUploader"] button {
                font-size:0!important;
            }
            [data-testid="stFileUploader"] button::after {
                content:"கோப்புகளைத் தேர்ந்தெடுக்கவும்";
                font-size:.85rem!important;
                color:#fff!important;
                font-weight:700;
            }
            </style>
            """,
            unsafe_allow_html=True,
        )
    with st.container(
        key="app-navbar-links",
        horizontal=True,
        vertical_alignment="center",
        gap="small",
    ):
        for icon, label, page in pages:
            st.page_link(page, label=text(label), icon=icon)


def page_header(eyebrow: str, title: str, description: str) -> None:
    st.markdown(f'<div class="eyebrow">{text(eyebrow)}</div>', unsafe_allow_html=True)
    st.title(text(title))
    st.markdown(f'<p class="muted" style="max-width:720px;font-size:1.05rem;">{text(description)}</p>', unsafe_allow_html=True)


def footer() -> None:
    st.markdown(
        f'<div class="footer">LeafCare AI · TensorFlow + Keras + Streamlit · {text("Educational decision support, not a substitute for local agronomy.")}</div>',
        unsafe_allow_html=True,
    )
