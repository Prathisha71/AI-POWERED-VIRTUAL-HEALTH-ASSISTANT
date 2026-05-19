import os
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from typing import Dict, List, Optional

app = FastAPI(title="AI Powered Virtual Health Assistant")

app.mount("/static", StaticFiles(directory="frontend"), name="static")

class SensorData(BaseModel):
    heart_rate: Optional[float] = Field(72, ge=0)
    blood_pressure_sys: Optional[float] = Field(120, ge=0)
    blood_pressure_dia: Optional[float] = Field(80, ge=0)
    oxygen_saturation: Optional[float] = Field(98, ge=0, le=100)
    temperature: Optional[float] = Field(36.8, ge=30, le=45)
    respiration_rate: Optional[float] = Field(16, ge=0)

class WearableData(BaseModel):
    steps: Optional[int] = Field(5000, ge=0)
    sleep_hours: Optional[float] = Field(7.0, ge=0)
    stress_level: Optional[int] = Field(3, ge=0, le=10)

class PatientData(BaseModel):
    patient_id: str = Field(..., min_length=3)
    genomic_data: Optional[str] = ""
    text_input: Optional[str] = ""
    iot_sensor_data: SensorData = SensorData()
    medical_history: Optional[str] = ""
    voice_input: Optional[str] = ""
    wearable_device_data: WearableData = WearableData()

# In-memory data store for demonstration purposes
database: Dict[str, Dict[str, Dict]] = {
    "patient_records": {},
    "risk_analysis": {},
    "recommendations": {},
    "diagnosis_reports": {}
}

HIGH_RISK_KEYWORDS = [
    "severe chest pain",
    "shortness of breath",
    "fainting",
    "high fever",
    "irregular heartbeat",
    "stroke",
    "heart attack",
    "unconscious"
]


def analyze_risk(iot_data: SensorData, text: str, history: str) -> str:
    score = 0
    text_lower = text.lower()
    history_lower = history.lower()

    for keyword in HIGH_RISK_KEYWORDS:
        if keyword in text_lower or keyword in history_lower:
            score += 2

    if iot_data.blood_pressure_sys >= 140 or iot_data.blood_pressure_dia >= 90:
        score += 2
    if iot_data.oxygen_saturation < 94:
        score += 2
    if iot_data.heart_rate > 110 or iot_data.heart_rate < 50:
        score += 1
    if iot_data.temperature >= 38.0 or iot_data.temperature <= 35.0:
        score += 1
    if iot_data.respiration_rate > 24:
        score += 1
    if "diabetes" in history_lower or "hypertension" in history_lower or "asthma" in history_lower:
        score += 1

    if score >= 6:
        return "High"
    if score >= 3:
        return "Medium"
    return "Low"


def get_recommendations(risk: str, history: str) -> Dict[str, str]:
    recommendations = {
        "high": "Seek immediate medical attention and contact your healthcare provider.",
        "medium": "Schedule a physician visit soon and continue monitoring vital signs.",
        "low": "Maintain a healthy lifestyle, follow preventive care, and stay hydrated."
    }

    lifestyle = "Follow a balanced diet, exercise regularly, and maintain good sleep hygiene."
    medication = "Use prescribed medications exactly as directed by your doctor."

    if "diabetes" in history.lower():
        medication = "Monitor blood glucose carefully and take diabetes medication on schedule."
    elif "hypertension" in history.lower():
        medication = "Monitor blood pressure and follow hypertension medication guidance."

    return {
        "overall": recommendations[risk.lower()],
        "medication": medication,
        "lifestyle": lifestyle,
        "follow_up": "If symptoms worsen, go to the nearest emergency department."
    }


def generate_report(patient_id: str, risk: str, summary: str) -> str:
    return f"Patient {patient_id}: Risk level is {risk}. Summary: {summary}"


def build_patient_response(patient: PatientData) -> Dict[str, object]:
    risk = analyze_risk(patient.iot_sensor_data, patient.text_input, patient.medical_history)
    recommendations = get_recommendations(risk, patient.medical_history)
    diagnosis = (
        "Potential cardiac or respiratory concern. Immediate medical evaluation is recommended."
        if risk == "High"
        else "Moderate symptoms. Continue monitoring and consult a clinician if they worsen."
        if risk == "Medium"
        else "Low immediate risk. Keep following healthy habits."
    )
    report = generate_report(patient.patient_id, risk, diagnosis)

    database["patient_records"][patient.patient_id] = patient.dict()
    database["risk_analysis"][patient.patient_id] = {
        "risk": risk,
        "symptoms": patient.text_input or patient.voice_input,
        "vitals": patient.iot_sensor_data.dict(),
    }
    database["recommendations"][patient.patient_id] = recommendations
    database["diagnosis_reports"][patient.patient_id] = report

    return {
        "patient_id": patient.patient_id,
        "risk_assessment": risk,
        "diagnosis": diagnosis,
        "recommendations": recommendations,
        "report": report,
        "stored_record": True
    }


@app.post("/api/patient")
async def process_patient(patient: PatientData):
    if patient.patient_id in database["patient_records"]:
        raise HTTPException(status_code=409, detail="Patient ID already exists. Use a unique ID.")
    return build_patient_response(patient)


@app.get("/api/output/{patient_id}")
def get_patient_output(patient_id: str):
    if patient_id not in database["patient_records"]:
        raise HTTPException(status_code=404, detail="Patient data not found")

    return {
        "patient_record": database["patient_records"][patient_id],
        "risk_analysis": database["risk_analysis"][patient_id],
        "recommendations": database["recommendations"][patient_id],
        "report": database["diagnosis_reports"][patient_id],
    }


@app.get("/api/patients")
def list_patients():
    return {"patient_ids": list(database["patient_records"].keys())}


@app.get("/")
def serve_frontend():
    frontend_path = os.path.join(os.path.dirname(__file__), "frontend", "index.html")
    return FileResponse(frontend_path)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
