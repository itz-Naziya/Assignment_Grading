# System Interaction Flows

This document details the precise data flows and API interactions between the **FastAPI Backend** and the **Apache Airflow Orchestration**.

## 1. Automated Pipeline Trigger
**Trigger Condition**: Pending assignments count ≥ 5.

```mermaid
sequenceDiagram
    participant UI as Frontend Dashboard
    participant BE as FastAPI Backend
    participant DB as SQLite (portal.db)
    participant AF as Airflow API v2

    UI->>BE: POST /assignments/create
    BE->>DB: INSERT INTO assignments (status='pending')
    BE->>DB: SELECT COUNT(*) FROM assignments WHERE status='pending'
    alt Count >= 5
        BE->>AF: POST /auth/token (admin:auth)
        AF-->>BE: 201 Created (JWT access_token)
        BE->>AF: POST /api/v2/dags/assignment_grading_dag/dagRuns
        Note over BE,AF: Payload: {"conf": {}, "logical_date": "...", "note": "..."}
        AF-->>BE: 201 Created
    end
    BE-->>UI: 200 OK (Success)
```

---

## 2. Assignment Grading Workflow
`assignment_grading_dag`

| Task ID | Operator | API Endpoint | Data Passed | Result / XCom |
| :--- | :--- | :--- | :--- | :--- |
| `collect_task` | `PythonOperator` | `GET /assignments/pending` | None | Lists of assignments & **assignment_ids** |
| `grade_task` | `PythonOperator` | `POST /assignments/grade` | `{"assignment_id": "uuid"}` | Grading result object (grade, summary) |
| `report_task` | `PythonOperator` | `POST /reports/create` | `{"assignment_id": "uuid", "grade": "...", "summary": "..."}` | Report confirmation |
| `trigger_notify_task` | `TriggerDagRunOperator` | Internal | `conf={"assignment_ids": [...]}` | Triggers `notification_pipeline_dag` |

---

## 3. Notification Workflow
`notification_pipeline_dag`

| Task ID | Operator | API Endpoint | Data Passed | Result / XCom |
| :--- | :--- | :--- | :--- | :--- |
| `check_reports_task` | `PythonOperator` | `GET /reports` | None | List of reports **filtered by conf.assignment_ids** |
| `notify_task` | `PythonOperator` | `POST /notify` | `{"name": "Student Name"}` | Notification status |

---

## 4. Backup Workflow
`backup_pipeline_dag`

| Task ID | Operator | API Endpoint | Data Passed | Result / XCom |
| :--- | :--- | :--- | :--- | :--- |
| `scan_task` | `PythonOperator` | `POST /backups/scan` | None | List of folders found for backup |
| `backup_task` | `PythonOperator` | `POST /backups/create` | None | Backup ID and filesystem path |
| `verify_task` | `PythonOperator` | `POST /backups/verify` | None | Verification status and latest backup ID |

---


