import sqlite3
from datetime import datetime
from .database import get_db_connection

def create_report(grading_data):
    assignment_id = grading_data.get("assignment_id")
    grade = grading_data.get("grade")
    summary = grading_data.get("summary")
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO reports (assignment_id, grade, summary)
        VALUES (?, ?, ?)
    ''', (assignment_id, grade, summary))
    
    report_id = cursor.lastrowid
    conn.commit()
    conn.close()
    
    return {"message": "Report generated successfully in database", "report_id": report_id}

def list_reports():
    conn = get_db_connection()
    cursor = conn.cursor()
    # Join with assignments to get author/topic for the UI
    cursor.execute('''
        SELECT r.*, a.author, a.topic 
        FROM reports r
        JOIN assignments a ON r.assignment_id = a.id
        ORDER BY r.generated_at DESC
    ''')
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]
