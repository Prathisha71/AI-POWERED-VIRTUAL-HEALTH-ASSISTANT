# AI Powered Virtual Health Assistant

A complete full-stack health assistant prototype with a FastAPI backend and a browser-based frontend.

## Features
- AI-driven risk assessment from patient text, history, and sensor data
- Personalized recommendations, medication reminders, and alerts
- REST API endpoints for patient submission and output retrieval
- Static frontend UI to submit patient data and display results

## Run locally
1. Create a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. Install dependencies:

```powershell
pip install -r requirements.txt
```

3. Start the app:

```powershell
uvicorn main:app --reload
```

4. Open the frontend in your browser:

`http://127.0.0.1:8000/`

## API Endpoints
- `POST /api/patient` - submit one patient record
- `GET /api/output/{patient_id}` - retrieve processed patient output
- `GET /api/patients` - list stored patient IDs

## Notes
This implementation is designed for local testing and demonstration only. It uses an in-memory data store.
