from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime
import requests

from utils import api_request

def check_reports(ti, dag_run):
    """Pulls and filters reports based on current run context."""
    all_reports = api_request("GET", "reports")
    
    # Get IDs from trigger conf (passed from grading_dag)
    target_ids = dag_run.conf.get('assignment_ids', [])
    
    if target_ids:
        # If IDs are provided, filter to only include those
        filtered_reports = [r for r in all_reports if r['assignment_id'] in target_ids]
        print(f"Filtered to {len(filtered_reports)} reports matching the current run.")
    else:
        # Fallback for manual or legacy runs
        filtered_reports = all_reports
        print(f"No filter IDs found in conf. Processing all {len(all_reports)} reports.")
        
    ti.xcom_push(key='filtered_reports', value=filtered_reports)

def send_notifications_task(ti):
    """Sends personalized notifications."""
    reports = ti.xcom_pull(key='filtered_reports', task_ids='check_report')
    
    if not reports:
        print("No reports found.")
        return

    for report in reports:
        student_name = report.get('author', 'Student')
        
        payload = {"name": student_name}
        result = api_request("POST", "notify", payload)
        
        print(f"Notification sent to {student_name}: {result['message']}")

with DAG(
    dag_id="notification_pipeline_dag",
    schedule=None, # Triggered by assignment_grading_dag
    catchup=False,
    start_date=datetime(2024, 1, 1),
    tags=["smart student"],
) as dag:

    check_reports_task = PythonOperator(
        task_id="check_report", 
        python_callable=check_reports
    )
    
    notify_task = PythonOperator(
        task_id="send_notification", 
        python_callable=send_notifications_task
    )

    check_reports_task >> notify_task
