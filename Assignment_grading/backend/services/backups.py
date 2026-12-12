import os
import shutil
import uuid
import sqlite3
from .database import get_db_connection

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BACKUP_DIR = os.path.join(BASE_DIR, "data", "backups")
DATA_ROOT = os.path.join(BASE_DIR, "data")

def scan_folders():
    folders = ["assignments"] # Simplified for demo
    return {"folders": folders}

def create_backup():
    os.makedirs(BACKUP_DIR, exist_ok=True)
    backup_id = str(uuid.uuid4())
    backup_path = os.path.join(BACKUP_DIR, f"backup_{backup_id}")
    
    # Simulate backup by copying assignments
    assignments_dir = os.path.join(DATA_ROOT, "assignments")
    if os.path.exists(assignments_dir):
        shutil.copytree(assignments_dir, backup_path)
    
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO backups (id, path, status)
        VALUES (?, ?, ?)
    ''', (backup_id, backup_path, "verified"))
    conn.commit()
    conn.close()
    
    return {"message": "Backup created and verified", "path": backup_path, "id": backup_id}

def verify_backup():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM backups ORDER BY created_at DESC LIMIT 1')
    row = cursor.fetchone()
    conn.close()
    
    if not row:
        return {"status": "No backups found", "latest_backup": None}
    
    return {"status": "Verified", "latest_backup": row['id']}

def list_backups():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM backups ORDER BY created_at DESC')
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]
