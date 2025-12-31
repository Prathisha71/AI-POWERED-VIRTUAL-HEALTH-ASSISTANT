from fastapi import FastAPI
from pydantic import BaseModel
from typing import Dict, List

app = FastAPI()

class PatientData(BaseModel):
    patient_id: str
    genomic_data: str
    text_input: str
    iot_sensor_data: Dict[str, float]
    medical_history: str
    voice_input: str
    wearable_device_data: Dict[str, float]

database = {
    "user_history": {},
    "medical_records": {},
    "blockchain_storage": {},
    "secure_ai_models": {},
    "diagnosis_reports": {}
}

def analyze_risk(iot_data: Dict[str, float], text: str) -> str:
    if "severe chest pain" in text.lower() or \
       iot_data.get("blood_pressure", 0) > 140 or \
       iot_data.get("oxygen_saturation", 100) < 90:
        return "High"
    return "Low"

def get_ai_recommendation(risk: str) -> str:
    return "Consult a cardiologist immediately and monitor vitals closely." \
        if risk == "High" else "Stay hydrated and maintain a healthy routine."

def smart_drug_analysis(medical_history: str) -> str:
    if "diabetes" in medical_history.lower():
        return "Ensure timely insulin intake; monitor glucose levels."
    elif "hypertension" in medical_history.lower():
        return "Monitor sodium intake and follow prescribed medication."
    return "Follow a balanced diet and exercise regularly."

def chronic_monitoring(risk: str) -> str:
    return "Regular ECG and BP monitoring is recommended." \
        if risk == "High" else "No continuous monitoring required."

def medication_reminder(medical_history: str) -> str:
    if "hypertension" in medical_history.lower():
        return "Take antihypertensive medication daily."
    if "diabetes" in medical_history.lower():
        return "Ensure daily insulin injections or oral medication."
    return "Take prescribed medications as directed by your doctor."

def ai_diagnosis(risk: str) -> str:
    return "Possible cardiac risk detected. Immediate medical attention advised." \
        if risk == "High" else "No critical issues detected."

def store_user_history(patient: PatientData):
    database["user_history"][patient.patient_id] = {
        "genomic_data": patient.genomic_data,
        "medical_history": patient.medical_history
    }

def store_medical_records(patient: PatientData):
    database["medical_records"][patient.patient_id] = {
        "iot_sensor_data": patient.iot_sensor_data,
        "wearable_device_data": patient.wearable_device_data
    }

def store_on_blockchain(patient_id: str, data: Dict):
    database["blockchain_storage"][patient_id] = data

def secure_ai_models(patient_id: str, ai_analysis: Dict):
    database["secure_ai_models"][patient_id] = ai_analysis

def generate_diagnosis_report(patient_id: str, risk: str) -> str:
    report = f"Patient {patient_id}: Risk Level - {risk}. Further analysis required."
    database["diagnosis_reports"][patient_id] = report
    return report

def virtual_consult(risk: str) -> str:
    return "Schedule a cardiology consultation." \
        if risk == "High" else "Routine health checkup suggested."

def ai_driven_advice(risk: str) -> str:
    return "AI suggests immediate medical evaluation." \
        if risk == "High" else "Continue maintaining a healthy lifestyle."

def health_insights(risk: str) -> str:
    return "Cardiac health risk detected. Monitor vitals closely." \
        if risk == "High" else "Good health status maintained."

def doctor_alerts(risk: str) -> str:
    return "Doctor alert triggered for emergency response!" \
        if risk == "High" else "No urgent doctor intervention needed."

def emergency_warnings(risk: str) -> str:
    return "Emergency! Seek medical help now!" \
        if risk == "High" else "No immediate emergency detected."

@app.post("/process_patients/")
async def process_patients(patients: List[PatientData]):
    results = []
    for patient in patients:
        risk = analyze_risk(patient.iot_sensor_data, patient.text_input)

        store_user_history(patient)
        store_medical_records(patient)
        store_on_blockchain(patient.patient_id, {"risk_assessment": risk})
        secure_ai_models(patient.patient_id, {"ai_diagnosis": ai_diagnosis(risk)})

        results.append({
            "patient_id": patient.patient_id,
            "nlp_analysis": f"NLP processed text: {patient.text_input[:30]}...",
            "risk_assessment": risk,
            "personalized_ai_recommendation": get_ai_recommendation(risk),
            "smart_drug_analysis": smart_drug_analysis(patient.medical_history),
            "chronic_monitoring": chronic_monitoring(risk),
            "medication_reminder": medication_reminder(patient.medical_history),
            "ai_diagnosis": ai_diagnosis(risk),
            "database_status": "Data securely stored",
            "diagnosis_report": generate_diagnosis_report(patient.patient_id, risk),
            "virtual_consult": virtual_consult(risk),
            "ai_driven_advice": ai_driven_advice(risk),
            "health_insights": health_insights(risk),
            "doctor_alerts": doctor_alerts(risk),
            "emergency_warnings": emergency_warnings(risk)
        })
    return results

# Output Layer API
@app.get("/output/{patient_id}")
def generate_output(patient_id: str):
    if patient_id not in database["diagnosis_reports"]:
        return {"error": "Patient data not found"}

    return {
        "Diagnosis Report": database["diagnosis_reports"][patient_id],
        "Virtual Consult": virtual_consult("High"),
        "AI-Driven Advice": ai_driven_advice("High"),
        "Health Insights": health_insights("High"),
        "Doctor Alerts": doctor_alerts("High"),
        "Emergency Warnings": emergency_warnings("High")
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
