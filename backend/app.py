import os
import sys
from pathlib import Path
from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
from sqlalchemy.exc import SQLAlchemyError

ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR))

from backend.config import DATABASE_PATH, MODEL_DIR
from backend.database import SessionLocal, init_db
from backend.models import PatientRecord, HealthMetric, ChatMessage, Recommendation, RiskAssessment
from backend.utils import (
    load_models,
    load_intent_data,
    classify_symptoms,
    generate_fallback_response,
    assemble_structured_record,
    build_prediction_labels,
    calculate_risk_metrics,
    create_recommendations,
    maybe_risk_level,
    call_llm,
)
from backend.train import run_training_pipeline

app = Flask(__name__, static_folder="../frontend/dist", static_url_path="/")
CORS(app)
init_db()


def ensure_models():
    if not os.path.isdir(MODEL_DIR) or not os.path.exists(os.path.join(MODEL_DIR, "diabetes_model.pkl")):
        run_training_pipeline()


ensure_models()

DIABETES_MODEL, HEART_MODEL, INTENT_PIPELINE = load_models()
INTENTS = load_intent_data()


def safe_float(value, default=0.0):
    try:
        return float(value)
    except Exception:
        return default


def build_diabetes_features(payload):
    return [
        safe_float(payload.get("pregnancies", payload.get("Pregnancies", 0))),
        safe_float(payload.get("glucose", payload.get("Glucose", 100))),
        safe_float(payload.get("blood_pressure", payload.get("BloodPressure", 70))),
        safe_float(payload.get("skin_thickness", payload.get("SkinThickness", 20))),
        safe_float(payload.get("insulin", payload.get("Insulin", 80))),
        safe_float(payload.get("bmi", payload.get("BMI", 25.0))),
        safe_float(payload.get("diabetes_pedigree_function", payload.get("DiabetesPedigreeFunction", 0.5))),
        safe_float(payload.get("age", payload.get("Age", 35)))
    ]


def build_heart_features(payload):
    return [
        safe_float(payload.get("age", 45)),
        safe_float(payload.get("sex", 1)),
        safe_float(payload.get("cp", 0)),
        safe_float(payload.get("trestbps", payload.get("trestbps", 120))),
        safe_float(payload.get("chol", payload.get("cholesterol", 200))),
        safe_float(payload.get("fbs", 0)),
        safe_float(payload.get("restecg", 1)),
        safe_float(payload.get("thalach", payload.get("heart_rate", 75))),
        safe_float(payload.get("exang", 0)),
        safe_float(payload.get("oldpeak", 1.0)),
        safe_float(payload.get("slope", 1)),
        safe_float(payload.get("ca", 0)),
        safe_float(payload.get("thal", 2))
    ]


def serialize_record(record):
    return {
        "id": record.id,
        "symptoms": record.symptoms,
        "predicted_conditions": record.predicted_conditions,
        "confidence": record.confidence,
        "risk_level": record.risk_level,
        "recommendations": record.recommendations,
        "timestamp": record.timestamp.isoformat()
    }


def serialize_metric(metric):
    return {
        "id": metric.id,
        "heart_rate": metric.heart_rate,
        "systolic_bp": metric.systolic_bp,
        "diastolic_bp": metric.diastolic_bp,
        "sugar_level": metric.sugar_level,
        "bmi": metric.bmi,
        "water_intake": metric.water_intake,
        "sleep_hours": metric.sleep_hours,
        "activity_minutes": metric.activity_minutes,
        "timestamp": metric.timestamp.isoformat()
    }


def with_session(func):
    def wrapper(*args, **kwargs):
        session = SessionLocal()
        try:
            response = func(session, *args, **kwargs)
            session.commit()
            return response
        except SQLAlchemyError as exc:
            session.rollback()
            return jsonify({"error": str(exc)}), 500
        except Exception as exc:
            # Catch-all to avoid Flask returning None when an unexpected error occurs
            session.rollback()
            return jsonify({"error": str(exc)}), 500
        finally:
            session.close()
    wrapper.__name__ = func.__name__
    return wrapper


@app.route("/api/predict-disease", methods=["POST"])
@with_session
def predict_disease(session):
    payload = request.json or {}
    symptom_text = payload.get("symptoms", "")
    patient_data = assemble_structured_record(payload)
    diabetes_features = build_diabetes_features(payload)
    heart_features = build_heart_features(payload)

    diabetes_proba = float(DIABETES_MODEL.predict_proba([diabetes_features])[0][1])
    heart_proba = float(HEART_MODEL.predict_proba([heart_features])[0][1])
    labels = build_prediction_labels(diabetes_proba, heart_proba)
    risk_score = max(diabetes_proba, heart_proba)
    risk_level = maybe_risk_level(risk_score)
    recommendations = create_recommendations(risk_level)

    record = PatientRecord(
        symptoms=symptom_text,
        structured_data=str(patient_data),
        predicted_conditions=str(labels),
        confidence=max(diabetes_proba, heart_proba),
        risk_level=risk_level,
        recommendations=str(recommendations)
    )
    session.add(record)
    session.flush()

    return jsonify({
        "patient_id": record.id,
        "summary": f"Estimated risk is {risk_level} based on symptom description and biometrics.",
        "predictions": labels,
        "risk_level": risk_level,
        "recommendations": recommendations,
        "confidence": round(record.confidence, 2)
    })


@app.route("/api/chat", methods=["POST"])
@with_session
def chat(session):
    payload = request.json or {}
    message = payload.get("message", "")
    if not message:
        return jsonify({"error": "Message is required."}), 400

    # Prefer LLM response when OpenAI key is configured
    if os.environ.get("OPENAI_API_KEY"):
        try:
            llm_text = call_llm(message)
            chat = ChatMessage(user_message=message, bot_response=llm_text, intent="llm")
            session.add(chat)
            return jsonify({"message": message, "intent": "llm", "confidence": None, "response": llm_text})
        except Exception as e:
            # Log and fall back to intent-based local response
            print("LLM call failed:", e)
    # Local intent-classifier and keyword fallback (runs when LLM not used or fails)
    intent, confidence, response = classify_symptoms(INTENT_PIPELINE, message, INTENTS)

    # If classifier confidence is low, use a keyword-based fallback responder
    if confidence < 0.5:
        intent, confidence, response = generate_fallback_response(message)

    chat = ChatMessage(user_message=message, bot_response=response, intent=intent)
    session.add(chat)

    return jsonify({
        "message": message,
        "intent": intent,
        "confidence": round(confidence, 2),
        "response": response
    })


@app.route("/api/dashboard-stats", methods=["GET"])
@with_session
def dashboard_stats(session):
    total_predictions = session.query(PatientRecord).count()
    total_metrics = session.query(HealthMetric).count()
    risks = {
        "Low": session.query(PatientRecord).filter_by(risk_level="Low").count(),
        "Moderate": session.query(PatientRecord).filter_by(risk_level="Moderate").count(),
        "High": session.query(PatientRecord).filter_by(risk_level="High").count(),
    }
    recent_predictions = [serialize_record(r) for r in session.query(PatientRecord).order_by(PatientRecord.timestamp.desc()).limit(6).all()]
    recent_metrics = [serialize_metric(m) for m in session.query(HealthMetric).order_by(HealthMetric.timestamp.desc()).limit(6).all()]

    return jsonify({
        "total_predictions": total_predictions,
        "total_metrics": total_metrics,
        "risk_distribution": risks,
        "recent_predictions": recent_predictions,
        "recent_metrics": recent_metrics,
        "health_score": round(100 - (risks["Moderate"] * 10 + risks["High"] * 20), 2)
    })


@app.route("/api/health-metrics", methods=["POST"])
@with_session
def health_metrics(session):
    payload = request.json or {}
    metric = HealthMetric(
        patient_id=payload.get("patient_id"),
        heart_rate=safe_float(payload.get("heart_rate", 75)),
        systolic_bp=safe_float(payload.get("systolic_bp", payload.get("systolicBloodPressure", 120))),
        diastolic_bp=safe_float(payload.get("diastolic_bp", payload.get("diastolicBloodPressure", 80))),
        sugar_level=safe_float(payload.get("sugar_level", payload.get("sugarLevel", 100))),
        bmi=safe_float(payload.get("bmi", 24.5)),
        water_intake=safe_float(payload.get("water_intake", payload.get("waterIntake", 1.8))),
        sleep_hours=safe_float(payload.get("sleep_hours", payload.get("sleepHours", 7.0))),
        activity_minutes=safe_float(payload.get("activity_minutes", payload.get("activityMinutes", 30)))
    )
    session.add(metric)
    session.flush()

    risk_result = calculate_risk_metrics(serialize_metric(metric))
    recommendations = create_recommendations(risk_result["risk_level"])
    risk_record = RiskAssessment(
        patient_id=metric.patient_id,
        risk_score=risk_result["risk_score"],
        risk_level=risk_result["risk_level"],
        summary=risk_result["summary"]
    )
    session.add(risk_record)
    for content in recommendations:
        session.add(Recommendation(patient_id=metric.patient_id, category=risk_result["risk_level"], content=content))

    return jsonify({
        "metrics": serialize_metric(metric),
        "risk_analysis": risk_result,
        "recommendations": recommendations
    })


@app.route("/api/history", methods=["GET"])
@with_session
def history(session):
    records = [serialize_record(r) for r in session.query(PatientRecord).order_by(PatientRecord.timestamp.desc()).limit(25).all()]
    metrics = [serialize_metric(m) for m in session.query(HealthMetric).order_by(HealthMetric.timestamp.desc()).limit(25).all()]
    chats = [{"user_message": chat.user_message, "bot_response": chat.bot_response, "intent": chat.intent, "timestamp": chat.timestamp.isoformat()} for chat in session.query(ChatMessage).order_by(ChatMessage.timestamp.desc()).limit(25).all()]
    return jsonify({"patient_history": records, "metric_history": metrics, "chat_history": chats})


@app.route("/api/recommendations", methods=["GET"])
@with_session
def recommendations(session):
    latest = session.query(Recommendation).order_by(Recommendation.timestamp.desc()).limit(12).all()
    return jsonify({"recommendations": [{"category": rec.category, "content": rec.content, "timestamp": rec.timestamp.isoformat()} for rec in latest]})


@app.route("/api/risk-analysis", methods=["GET"])
@with_session
def risk_analysis(session):
    latest = session.query(RiskAssessment).order_by(RiskAssessment.timestamp.desc()).first()
    if not latest:
        return jsonify({"error": "No risk data available."}), 404
    return jsonify({
        "risk_score": latest.risk_score,
        "risk_level": latest.risk_level,
        "summary": latest.summary,
        "timestamp": latest.timestamp.isoformat()
    })


@app.route("/api/status", methods=["GET"])
def status():
    return jsonify({"status": "ok", "models": ["diabetes", "heart", "chatbot"]})


@app.route("/")
def index():
    if os.path.exists(os.path.join(app.static_folder, "index.html")):
        return send_from_directory(app.static_folder, "index.html")
    return jsonify({"message": "AI-Powered Virtual Health Assistant backend"})


@app.route("/<path:path>")
def static_proxy(path):
    if os.path.exists(os.path.join(app.static_folder, path)):
        return send_from_directory(app.static_folder, path)
    return send_from_directory(app.static_folder, "index.html")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
