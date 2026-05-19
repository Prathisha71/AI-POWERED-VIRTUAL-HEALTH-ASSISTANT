# AI Powered Virtual Health Assistant

A complete production-style AI-powered healthcare assistant with a Flask backend, SQLite database, real ML prediction models, an intelligent chatbot, and a React + Tailwind dashboard.

## Features
- Disease prediction engine using real healthcare datasets
- Health chatbot with intent-based NLP responses
- Health metrics tracking and risk assessment
- Interactive React dashboard with charts and history
- SQLite database storage for health records, chat history, and recommendations
- Automatic dataset download and preprocessing pipeline
- Model training and artifact persistence

## Project Structure
- `/backend` — Flask backend, ML model training, database models, and REST APIs
- `/data` — dataset download and preprocessing scripts plus dataset source files
- `/frontend` — Vite React dashboard with TailwindCSS and Chart.js
- `requirements.txt` — Python backend dependencies
- `frontend/package.json` — frontend dependencies

## Local Setup
### 1. Python environment
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 2. Install frontend dependencies
```powershell
cd frontend
npm install
cd ..
```

### 3. Download datasets and train models
```powershell
python data/download_data.py
python backend/train.py
```

### 4. Start the backend server
```powershell
python backend/app.py
```

### 5. Start the frontend app
```powershell
cd frontend
npm run dev
```

Open the frontend at the URL shown by Vite, usually `http://localhost:3000`.

## Available Backend APIs
- `POST /api/predict-disease` — predict disease risk from symptoms and vitals
- `POST /api/chat` — chat with the AI health assistant
- `GET /api/dashboard-stats` — dashboard analytics and trends
- `POST /api/health-metrics` — save health metrics and compute risk
- `GET /api/history` — retrieve patient records, metrics, and chat history
- `GET /api/recommendations` — view wellness recommendations
- `GET /api/risk-analysis` — fetch the latest risk summary

## Notes
- The app uses SQLite at `data/health_assistant.db`.
- Model artifacts are saved in `backend/artifacts/`.
- The frontend uses Vite with a proxy to the backend API.
