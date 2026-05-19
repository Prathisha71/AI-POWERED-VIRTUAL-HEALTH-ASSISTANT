import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(BASE_DIR, os.pardir))
DATA_DIR = os.path.join(PROJECT_ROOT, "data")
MODEL_DIR = os.path.join(BASE_DIR, "artifacts")
DATABASE_PATH = os.path.join(PROJECT_ROOT, "data", "health_assistant.db")

DIABETES_DATA_URL = "https://raw.githubusercontent.com/plotly/datasets/master/diabetes.csv"
HEART_DATA_URL = "https://raw.githubusercontent.com/dphi-official/Datasets/master/heart_disease.csv"

DIABETES_DATA_CSV = os.path.join(DATA_DIR, "diabetes.csv")
HEART_DATA_CSV = os.path.join(DATA_DIR, "heart_disease.csv")
INTENT_DATA_JSON = os.path.join(DATA_DIR, "health_intents.json")

DIABETES_MODEL_FILE = os.path.join(MODEL_DIR, "diabetes_model.pkl")
HEART_MODEL_FILE = os.path.join(MODEL_DIR, "heart_model.pkl")
INTENT_PIPELINE_FILE = os.path.join(MODEL_DIR, "chat_intent_pipeline.pkl")
VECTORIZER_FILE = os.path.join(MODEL_DIR, "chat_vectorizer.pkl")
