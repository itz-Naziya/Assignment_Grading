import os
import uuid
import sqlite3
from datetime import datetime
from .database import get_db_connection

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA_DIR = os.path.join(BASE_DIR, "data", "assignments")

def create_assignment(name="John Doe", topic="Airflow Basics"):
    os.makedirs(DATA_DIR, exist_ok=True)
    
    assignment_id = str(uuid.uuid4())
    pdf_filename = f"{assignment_id}.pdf"
    pdf_path = os.path.join(DATA_DIR, pdf_filename)
    
    # Create a dummy PDF
    with open(pdf_path, "w") as f:
        f.write(f"%PDF-1.4\n1 0 obj\n<< /Title ({topic}) /Author ({name}) >>\nendobj\n")
        
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO assignments (id, filename, author, topic, status)
        VALUES (?, ?, ?, ?, ?)
    ''', (assignment_id, pdf_filename, name, topic, 'pending'))
    conn.commit()
    
    # Fetch the created record to return
    cursor.execute('SELECT * FROM assignments WHERE id = ?', (assignment_id,))
    row = cursor.fetchone()
    conn.close()
    
    return {"message": "Assignment created", "assignment": dict(row)}

def list_assignments():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM assignments ORDER BY created_at DESC')
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def get_pending_assignments():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM assignments WHERE status = "pending"')
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def grade_assignment(assignment_id, reviewer="AI Grader"):
    # This now just updates the status in assignments table
    # The actual grade/summary will be stored in the reports table later
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Check if exists
    cursor.execute('SELECT * FROM assignments WHERE id = ?', (assignment_id,))
    assignment = cursor.fetchone()
    if not assignment:
        conn.close()
        return {"error": "Assignment not found"}
    
    cursor.execute('UPDATE assignments SET status = "graded" WHERE id = ?', (assignment_id,))
    conn.commit()
    
    # Simulate AI grading logic (to be passed to report service)
    grade = "A"
    summary = f"Excellent work on {assignment['topic']}. The implementation shows a deep understanding of Airflow patterns."
    
    # We return the grading result which the DAG will then pass to the report service
    result = {
        "assignment_id": assignment_id,
        "grade": grade,
        "summary": summary,
        "metadata": dict(assignment)
    }
    
    conn.close()
    return result
