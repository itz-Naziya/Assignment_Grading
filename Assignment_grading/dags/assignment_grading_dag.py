from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.operators.trigger_dagrun import TriggerDagRunOperator
from datetime import datetime
import requests
import json

from utils import api_request

def collect_pending_assignments(ti):
    """Fetches ALL pending assignments from SQLite."""
    assignments = api_request("GET", "assignments/pending")
    print(f"Collected {len(assignments)} pending assignments from DB")
    
    # Store just the IDs for easy filtering in downstream DAGs
    assignment_ids = [a['id'] for a in assignments]
    ti.xcom_push(key='pending_ids', value=assignment_ids)
    ti.xcom_push(key='pending_list', value=assignments)

def grade_all_assignments_task(ti):
    """Grades each assignment in SQLite."""
    pending_list = ti.xcom_pull(key='pending_list', task_ids='collect_assignment')
    
    if not pending_list:
        print("No pending assignments. Skipping.")
        ti.xcom_push(key='grading_results', value=[])
        return

    results = []
    for assignment in pending_list:
        payload = {
            "assignment_id": assignment['id'],
            "reviewer": "Airflow SQLite Orchestrator"
        }
        grading_result = api_request("POST", "assignments/grade", payload)
        results.append(grading_result)
    
    ti.xcom_push(key='grading_results', value=results)

def generate_all_reports_task(ti):
    """Generates DB rows for each report."""
    grading_results = ti.xcom_pull(key='grading_results', task_ids='grade_assignment')
    
    if not grading_results:
        return

    for grading_data in grading_results:
        report_payload = {
            "assignment_id": grading_data['assignment_id'],
            "grade": grading_data['grade'],
            "summary": grading_data['summary']
            # metadata is no longer needed in physical file since it's in DB
        }
        
        report_response = api_request("POST", "reports/create", report_payload)
        print(f"DB Report Created for {grading_data['assignment_id']}")

with DAG(
    dag_id="assignment_grading_dag",
    schedule=None, # Triggered via API
    catchup=False,
    start_date=datetime(2024, 1, 1),
    tags=["smart student"],
) as dag:

    collect_task = PythonOperator(
        task_id="collect_assignment", 
        python_callable=collect_pending_assignments
    )
    
    grade_task = PythonOperator(
        task_id="grade_assignment", 
        python_callable=grade_all_assignments_task
    )
    
    report_task = PythonOperator(
        task_id="generate_report", 
        python_callable=generate_all_reports_task
    )
    
    trigger_notify_task = TriggerDagRunOperator(
        task_id="trigger_notifications",
        trigger_dag_id="notification_pipeline_dag",
        conf={"assignment_ids": "{{ ti.xcom_pull(key='pending_ids', task_ids='collect_assignment') }}"},
    )

    collect_task >> grade_task >> report_task >> trigger_notify_task
