from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import requests
import os
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
FRONTEND_DIR = os.path.join(BASE_DIR, "frontend")

from pydantic import BaseModel
from typing import Optional, Dict, Any

from services.assignments import create_assignment, grade_assignment, list_assignments, get_pending_assignments
from services.backups import scan_folders, create_backup, verify_backup, list_backups
from services.reports import create_report, list_reports
from services.notifications import send_notification
from services.database import init_db

init_db()

AIRFLOW_BASE_URL = "http://localhost:8080"
AIRFLOW_API_URL = f"{AIRFLOW_BASE_URL}/api/v2"

AIRFLOW_USERNAME = "admin"
AIRFLOW_PASSWORD = "ShU3ZtgprTH3zSDZ"

def get_airflow_token():
    """Fetches a JWT token from Airflow."""
    url = f"{AIRFLOW_BASE_URL}/auth/token"
    payload = {
        "username": AIRFLOW_USERNAME,
        "password": AIRFLOW_PASSWORD
    }
    try:
        response = requests.post(url, json=payload, auth=(AIRFLOW_USERNAME, AIRFLOW_PASSWORD))
        if response.status_code == 201:
            return response.json().get("access_token")
        else:
            print(f"Failed to get Airflow token: {response.status_code} - {response.text}")
            return None
    except Exception as e:
        print(f"Error getting Airflow token: {e}")
        return None

def trigger_airflow_dag(dag_id):
    """Triggers an Airflow DAG using JWT authentication."""
    token = get_airflow_token()
    if not token:
        print("Aborting trigger: No auth token available.")
        return

    url = f"{AIRFLOW_API_URL}/dags/{dag_id}/dagRuns"
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    now = datetime.now().strftime("%Y-%m-%dT%H:%M:%SZ")
    payload = {
        "conf": {},
        "logical_date": now,
        "note": "Triggered by Student Portal Threshold"
    }
    
    try:
        response = requests.post(url, json=payload, headers=headers)
        if response.status_code in [200, 201]:
            print(f"Successfully triggered {dag_id}")
        else:
            print(f"Failed to trigger {dag_id}: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"Error triggering Airflow: {e}")

class AssignmentCreate(BaseModel):
    name: str = "John Doe"
    topic: str = "Airflow Basics"

class GradeRequest(BaseModel):
    assignment_id: str
    reviewer: Optional[str] = "AI Grader"

class ReportRequest(BaseModel):
    assignment_id: str
    grade: str
    summary: str
    metadata: Optional[Dict[str, Any]] = None

class NotificationRequest(BaseModel):
    name: str = "User"

app = FastAPI(title="Smart Student Automation Portal")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

for folder in ["assignments", "backups"]:
    path = os.path.join(DATA_DIR, folder)
    if not os.path.exists(path):
        os.makedirs(path)

@app.post("/assignments/create")
async def api_create_assignment(data: AssignmentCreate):
    result = create_assignment(name=data.name, topic=data.topic)
    
    pending = get_pending_assignments()
    if len(pending) >= 5:
        print(f"Threshold reached ({len(pending)}). Triggering Airflow...")
        trigger_airflow_dag("assignment_grading_dag")
        
    return result

@app.get("/assignments/pending")
async def api_get_pending_assignments():
    return get_pending_assignments()

@app.post("/assignments/grade")
async def api_grade_assignment(data: GradeRequest):
    return grade_assignment(assignment_id=data.assignment_id, reviewer=data.reviewer)

@app.get("/assignments")
async def api_list_assignments():
    return list_assignments()

@app.post("/reports/create")
async def api_create_report(data: ReportRequest):
    return create_report(grading_data=data.dict())

@app.get("/reports")
async def api_list_reports():
    return list_reports()

@app.post("/backups/scan")
async def api_scan_backups():
    return scan_folders()

@app.post("/backups/create")
async def api_create_backup():
    return create_backup()

@app.get("/backups")
async def api_list_backups():
    return list_backups()

@app.post("/backups/verify")
async def api_verify_backup():
    return verify_backup()

@app.post("/notify")
async def api_notify(data: NotificationRequest):
    return send_notification(name=data.name)


app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
