import json
import os
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR))

import joblib
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.naive_bayes import GaussianNB
from sklearn.model_selection import train_test_split
from backend.config import MODEL_DIR, DIABETES_MODEL_FILE, HEART_MODEL_FILE, INTENT_PIPELINE_FILE
from data.preprocess import load_diabetes_data, load_heart_data
from backend.utils import load_intent_data, build_intent_pipeline, evaluate_model


def ensure_artifact_dir():
    os.makedirs(MODEL_DIR, exist_ok=True)


def train_classification_pipeline(df, target_column, algorithm="random_forest"):
    features = df.drop(columns=[target_column])
    target = df[target_column]
    if algorithm == "random_forest":
        model = RandomForestClassifier(n_estimators=150, random_state=42)
    elif algorithm == "naive_bayes":
        model = GaussianNB()
    else:
        model = LogisticRegression(max_iter=1000, random_state=42)

    pipeline = Pipeline([
        ("scaler", StandardScaler()),
        ("classifier", model)
    ])
    X_train, X_test, y_train, y_test = train_test_split(features, target, test_size=0.2, random_state=42, stratify=target)
    pipeline.fit(X_train, y_train)
    metrics = evaluate_model(pipeline, X_test, y_test)
    return pipeline, metrics


def train_diabetes_model():
    df = load_diabetes_data()
    pipeline, metrics = train_classification_pipeline(df, "Outcome", algorithm="random_forest")
    joblib.dump(pipeline, DIABETES_MODEL_FILE)
    return metrics


def train_heart_model():
    df = load_heart_data()
    pipeline, metrics = train_classification_pipeline(df, "target", algorithm="random_forest")
    joblib.dump(pipeline, HEART_MODEL_FILE)
    return metrics


def train_intent_model():
    intents = load_intent_data()
    pipeline = build_intent_pipeline(intents)
    joblib.dump(pipeline, INTENT_PIPELINE_FILE)
    return intents


def generate_training_report(diabetes_metrics, heart_metrics):
    report = {
        "diabetes_model": diabetes_metrics,
        "heart_model": heart_metrics,
    }
    return report


def run_training_pipeline():
    ensure_artifact_dir()
    diabetes_metrics = train_diabetes_model()
    heart_metrics = train_heart_model()
    train_intent_model()

    report = generate_training_report(diabetes_metrics, heart_metrics)
    report_path = Path(MODEL_DIR) / "training_report.json"
    with report_path.open("w", encoding="utf-8") as fp:
        json.dump(report, fp, indent=2)
    print("Training complete. Models saved to", MODEL_DIR)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    run_training_pipeline()
