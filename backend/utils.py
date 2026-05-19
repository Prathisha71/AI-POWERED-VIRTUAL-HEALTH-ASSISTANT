import json
import os
import re
import joblib
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import GaussianNB
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix
from typing import Dict, List, Tuple
from .config import DIABETES_MODEL_FILE, HEART_MODEL_FILE, INTENT_PIPELINE_FILE, DIABETES_DATA_CSV, HEART_DATA_CSV, INTENT_DATA_JSON

try:
    import openai
except Exception:
    openai = None

SYMPTOM_KEYWORDS = {
    "headache": ["headache", "head hurts", "migraine", "pain in head"],
    "fever": ["fever", "temperature", "hot", "chills"],
    "cough": ["cough", "coughing"],
    "chest_pain": ["chest pain", "pressure", "tightness", "angina"],
    "shortness_of_breath": ["breathless", "shortness of breath", "difficulty breathing"],
    "fatigue": ["tired", "fatigue", "exhausted"],
    "dizziness": ["dizzy", "lightheaded", "vertigo"],
    "nausea": ["nausea", "nauseous", "queasy", "sick to my stomach"],
    "sore_throat": ["sore throat", "throat pain", "scratchy throat"]
}

RECOMMENDATION_TEMPLATES = {
    "Low": [
        "Maintain regular exercise and balanced meals.",
        "Continue tracking your water intake and sleep patterns.",
        "Keep up preventive care and routine health screenings."
    ],
    "Moderate": [
        "Schedule a follow-up with your primary care provider.",
        "Reduce processed foods and increase daily movement.",
        "Monitor your blood pressure and stress levels closely."
    ],
    "High": [
        "Seek medical attention promptly for serious symptoms.",
        "Follow your doctor's prescriptions and rest adequately.",
        "Avoid strenuous activity until cleared by a physician."
    ]
}

EMERGENCY_KEYWORDS = [
    "heart attack",
    "severe chest pain",
    "unconscious",
    "not breathing",
    "stop breathing",
    "severe bleeding",
    "stroke",
]


def normalize_text(value: str) -> str:
    return re.sub(r"[^a-z0-9 ]", " ", value.lower()).strip()


def text_to_symptom_flags(symptom_text: str) -> Dict[str, int]:
    lowered = normalize_text(symptom_text)
    return {key: int(any(word in lowered for word in values)) for key, values in SYMPTOM_KEYWORDS.items()}


def load_intent_data() -> Dict:
    with open(INTENT_DATA_JSON, "r", encoding="utf-8") as fp:
        return json.load(fp)


def build_intent_pipeline(intents: Dict) -> Pipeline:
    patterns = []
    labels = []
    for intent in intents["intents"]:
        for pattern in intent["patterns"]:
            patterns.append(pattern)
            labels.append(intent["tag"])

    pipeline = Pipeline([
        ("vectorizer", TfidfVectorizer(stop_words="english")),
        ("classifier", LogisticRegression(max_iter=1000))
    ])
    pipeline.fit(patterns, labels)
    return pipeline


def load_models() -> Tuple[object, object, Pipeline]:
    diabetes_model = joblib.load(DIABETES_MODEL_FILE)
    heart_model = joblib.load(HEART_MODEL_FILE)
    intent_pipeline = joblib.load(INTENT_PIPELINE_FILE)
    return diabetes_model, heart_model, intent_pipeline


def evaluate_model(model, X_test, y_test) -> Dict[str, object]:
    y_pred = model.predict(X_test)
    return {
        "accuracy": float(accuracy_score(y_test, y_pred)),
        "precision": float(precision_score(y_test, y_pred, zero_division=0)),
        "recall": float(recall_score(y_test, y_pred, zero_division=0)),
        "f1_score": float(f1_score(y_test, y_pred, zero_division=0)),
        "confusion_matrix": confusion_matrix(y_test, y_pred).tolist()
    }


def load_medical_datasets() -> Dict[str, pd.DataFrame]:
    diabetes = pd.read_csv(DIABETES_DATA_CSV)
    heart = pd.read_csv(HEART_DATA_CSV)
    return {"diabetes": diabetes, "heart": heart}


def preprocess_diabetes(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    fill_cols = ["Glucose", "BloodPressure", "SkinThickness", "Insulin", "BMI"]
    for col in fill_cols:
        median = df.loc[df[col] > 0, col].median()
        df[col] = df[col].replace(0, np.nan).fillna(median)
    return df


def preprocess_heart(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df = df.dropna()
    return df


def fit_prediction_model(df: pd.DataFrame, target_column: str, model_type: str = "random_forest") -> Tuple[object, Dict[str, float]]:
    X = df.drop(columns=[target_column])
    y = df[target_column]
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    X_train, X_test, y_train, y_test = train_test_split(X_scaled, y, test_size=0.2, random_state=42, stratify=y)

    if model_type == "random_forest":
        model = RandomForestClassifier(n_estimators=150, random_state=42)
    elif model_type == "naive_bayes":
        model = GaussianNB()
    else:
        model = LogisticRegression(max_iter=1000)

    model.fit(X_train, y_train)
    metrics = evaluate_model(model, X_test, y_test)
    model.scaler = scaler
    return model, metrics


def assemble_structured_record(payload: Dict) -> Dict[str, object]:
    symptom_flags = text_to_symptom_flags(payload.get("symptoms", ""))
    return {
        "age": payload.get("age", 35),
        "bmi": payload.get("bmi", 24.0),
        "glucose": payload.get("glucose", 100),
        "blood_pressure": payload.get("blood_pressure", 80),
        "cholesterol": payload.get("cholesterol", 190),
        "heart_rate": payload.get("heart_rate", 75),
        **symptom_flags
    }


def extract_feature_vector(record: Dict[str, object], feature_names: List[str]) -> np.ndarray:
    return np.array([record.get(name, 0) for name in feature_names], dtype=float).reshape(1, -1)


def classify_symptoms(pipeline, message: str, intents: Dict) -> Tuple[str, float, str]:
    tag = pipeline.predict([message])[0]
    probabilities = pipeline.predict_proba([message])[0]
    confidence = float(np.max(probabilities))
    response = next((item["response"] for item in intents["intents"] if item["tag"] == tag), "I'm here to help you with your health questions.")
    return tag, confidence, response


def maybe_risk_level(score: float) -> str:
    if score >= 0.65:
        return "High"
    if score >= 0.45:
        return "Moderate"
    return "Low"


def calculate_risk_metrics(metrics: Dict[str, float]) -> Dict[str, object]:
    score = 0.0
    score += 0.25 if metrics.get("heart_rate", 0) > 100 or metrics.get("heart_rate", 0) < 55 else 0
    score += 0.25 if metrics.get("systolic_bp", 0) > 130 or metrics.get("diastolic_bp", 0) > 85 else 0
    score += 0.2 if metrics.get("bmi", 0) >= 27 else 0
    score += 0.15 if metrics.get("sleep_hours", 0) < 6 else 0
    score += 0.15 if metrics.get("water_intake", 0) < 1.5 else 0
    risk_score = min(score, 1.0)
    return {
        "risk_score": float(risk_score),
        "risk_level": maybe_risk_level(risk_score),
        "summary": "Risk estimated from vital signs and lifestyle indicators."
    }


def create_recommendations(risk_level: str) -> List[str]:
    return RECOMMENDATION_TEMPLATES.get(risk_level, RECOMMENDATION_TEMPLATES["Low"])


def build_prediction_labels(diabetes_prob: float, heart_prob: float) -> List[Dict[str, object]]:
    return [
        {"condition": "Diabetes", "probability": round(diabetes_prob, 2), "risk": maybe_risk_level(diabetes_prob)},
        {"condition": "Heart Disease", "probability": round(heart_prob, 2), "risk": maybe_risk_level(heart_prob)}
    ]


def call_llm(message: str, system_prompt: str | None = None, model: str = "gpt-4o-mini") -> str:
    """
    Call an OpenAI-compatible chat completion. Requires `OPENAI_API_KEY` env var and `openai` package.
    Returns assistant text. Raises RuntimeError if API key missing or ImportError if package not installed.
    """
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY not set")
    if openai is None:
        raise ImportError("openai package is not installed in the environment")

    openai.api_key = api_key
    system = system_prompt or (
        "You are a helpful, compassionate, and safe AI medical assistant. Provide clear, evidence-based health information, "
        "include appropriate disclaimers that you are not a substitute for professional medical advice, and recommend seeing a clinician "
        "when necessary. Avoid giving step-by-step instructions for emergency situations and instead advise to seek immediate care."
    )

    resp = openai.ChatCompletion.create(
        model=model,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": message}
        ],
        max_tokens=600,
        temperature=0.6,
    )

    return resp["choices"][0]["message"]["content"].strip()


def generate_fallback_response(message: str) -> Tuple[str, float, str]:
    """
    Create a more specific, symptom-aware response when the intent classifier
    has low confidence or when OpenAI isn't available.

    Returns a tuple: (intent_tag, confidence_estimate, response_text)
    """
    lowered = message.lower()
    for kw in EMERGENCY_KEYWORDS:
        if kw in lowered:
            return (
                "emergency",
                1.0,
                (
                    "I can't provide emergency medical procedures. If you believe you or someone else "
                    "is having a medical emergency (for example, signs of a heart attack or stroke), "
                    "call your local emergency number or go to the nearest emergency department immediately."
                ),
            )

    flags = text_to_symptom_flags(message)
    detected = [k for k, v in flags.items() if v]
    if detected:
        tips = []
        for d in detected:
            if d == "headache":
                tips.append(
                    "Headaches are common and often improve with rest, hydration, and reducing screen time. "
                    "If the pain is severe, sudden, or accompanied by vision changes, confusion, or weakness, seek medical attention."
                )
            elif d == "chest_pain":
                tips.append(
                    "Chest pain can indicate heart-related issues. If it's severe, sudden, or accompanied by "
                    "shortness of breath, sweating, or fainting, seek emergency care right away."
                )
            elif d == "shortness_of_breath":
                tips.append(
                    "Shortness of breath can be serious. Monitor breathing and seek urgent medical attention "
                    "if it worsens or if you have trouble speaking or severe chest discomfort."
                )
            elif d == "fever":
                tips.append(
                    "Fever may indicate an infection—rest, stay hydrated, and seek care if the fever is very high, "
                    "persistent, or if you have additional concerning symptoms."
                )
            elif d == "cough":
                tips.append(
                    "A sudden severe cough or a cough with high fever and breathing difficulty may need medical evaluation."
                )
            elif d == "fatigue":
                tips.append(
                    "Persistent fatigue can have many causes; consider tracking sleep, activity, and diet, and consult "
                    "a provider if it continues or worsens."
                )
            elif d == "dizziness":
                tips.append(
                    "If you feel dizzy, sit or lie down until it passes. Seek care if dizziness causes fainting or falls."
                )
            elif d == "nausea":
                tips.append(
                    "Nausea can be eased by staying hydrated and eating bland foods. If you cannot keep fluids down, seek medical advice."
                )
            elif d == "sore_throat":
                tips.append(
                    "A sore throat often improves with warm fluids and rest. See a provider if you have difficulty swallowing or a high fever."
                )

        summary = " ".join(tips)
        follow = "Would you like monitoring tips, a risk assessment, or guidance on when to seek care?"
        return ("symptom_fallback", 0.45, f"{summary} {follow}")

# More conversational fallback for general health questions
    if any(word in lowered for word in ["how", "what", "why", "when", "can i", "should i", "help"]):
        return (
            "general_health",
            0.25,
            "I can help with health questions, symptom checks, and wellness guidance. Tell me more about how you feel or what you're concerned about, and I will do my best to help.",
        )

    return (
        "unknown",
        0.2,
        "I’m here to help with health questions — can you describe your symptoms or concerns in more detail?",
    )
