# Smart Student Automation Portal

A professional student management system that leverages **FastAPI** for backend logic and **Apache Airflow** for automated task orchestration.

## System Architecture

```mermaid
graph TD
    User((User)) -->|Interacts| Frontend[Frontend]
    Frontend -->|API Requests| FastAPI[FastAPI Backend]
    
    subgraph "Data Layer"
        FastAPI -->|CRUD| SQLite[(SQLite)]
        FastAPI -->|Files| Storage[data/assignments/]
    end
    
    subgraph "Orchestration (Airflow)"
        FastAPI -->|Trigger JWT| API_V2[Airflow API v2]
        API_V2 --> GradingDAG[Assignment Grading DAG]
        GradingDAG -->|Triggers| NotifyDAG[Notification DAG]
        BackupDAG[Backup DAG]
    end
    
    GradingDAG -.->|API Callback| FastAPI
    NotifyDAG -.->|API Callback| FastAPI
    BackupDAG -.->|API Callback| FastAPI
```

## Pipeline Workflows

### 1. Assignment Grading Pipeline
`assignment_grading_dag`
```mermaid
graph LR
    Collect[collect_task] --> Grade[grade_task]
    Grade --> Report[report_task]
    Report --> Notify[trigger_notify_task]
```

### 2. Notification Pipeline
`notification_pipeline_dag`
```mermaid
graph LR
    Check[check_reports_task] --> Send[notify_task]
```

### 3. Backup Pipeline
`backup_pipeline_dag`
```mermaid
graph LR
    Scan[scan_task] --> Backup[backup_task]
    Backup --> Verify[verify_task]
```

## Project Structure

```text
airflow-tuts/
├── backend/
│   ├── main.py             # FastAPI App & UI Server
│   └── services/
│       ├── assignments.py   # Submission logic
│       ├── database.py      # SQLite configuration
│       ├── notifications.py # Notification logic
│       └── reports.py       # DB-only reporting
├── dags/
│   ├── assignment_grading_dag.py
│   ├── backup_pipeline_dag.py
│   ├── notification_pipeline_dag.py
│   └── utils.py            # Shared API utility
├── data/                   # SQLite & Filesystem storage
└── frontend/               # Minimal Dashboard (HTML/CSS/JS)
```

## Setup & Running

1. **Environment Variables**: Configure `.env` with your Airflow credentials.
2. **Start Backend**:
   ```bash
   python3 backend/main.py
   ```
3. **Trigger Orchestration**: Submit 5 assignments through the dashboard to see the Airflow pipeline in action.
