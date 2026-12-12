from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime
import requests

from utils import api_request

def scan_files():
    result = api_request("POST", "backups/scan")
    print(f"Folders to backup: {result['folders']}")

def create_backup():
    result = api_request("POST", "backups/create")
    print(f"DB Entry Created: {result['id']} at {result['path']}")

def verify_backup():
    result = api_request("POST", "backups/verify")
    print(f"Integrity Status: {result['status']}")

with DAG(
    dag_id="backup_pipeline_dag",
    schedule="@daily",
    catchup=False,
    start_date=datetime(2024, 1, 1),
    tags=["smart student"],
) as dag:

    scan_task = PythonOperator(task_id="scan_files", python_callable=scan_files)
    backup_task = PythonOperator(task_id="create_backup", python_callable=create_backup)
    verify_task = PythonOperator(task_id="verify_backup", python_callable=verify_backup)

    scan_task >> backup_task >> verify_task
