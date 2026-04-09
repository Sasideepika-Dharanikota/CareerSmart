"""
Load resumes from sample_resumes/teacher folder to Teacher job
"""
import os
import shutil
import sqlite3
from pathlib import Path
import time

# Configuration
SAMPLE_RESUMES_DIR = 'sample_resumes/teacher'
UPLOADS_DIR = 'uploads'
JOB_ID = 7  # Teacher job ID
DB_FILE = 'app.db'

def load_teacher_resumes():
    """Load resumes from teacher folder for Teacher job"""
    
    if not os.path.exists(SAMPLE_RESUMES_DIR):
        print(f"❌ {SAMPLE_RESUMES_DIR} folder not found!")
        return
    
    # Connect to database
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    # Get students for assignment
    cursor.execute('SELECT id, name, email FROM users WHERE role = "student" ORDER BY id')
    students = cursor.fetchall()
    
    if not students:
        print("❌ No students found in database!")
        conn.close()
        return
    
    print(f"✓ Found {len(students)} students to assign resumes")
    
    # Find all PDF files in teacher folder (recursive)
    pdf_files = []
    for root, dirs, files in os.walk(SAMPLE_RESUMES_DIR):
        for file in files:
            if file.lower().endswith('.pdf'):
                pdf_files.append(os.path.join(root, file))
    
    pdf_files.sort()
    
    if not pdf_files:
        print(f"❌ No PDF files found in {SAMPLE_RESUMES_DIR}")
        conn.close()
        return
    
    print(f"📄 Found {len(pdf_files)} PDF files")
    
    # Create uploads directory if it doesn't exist
    os.makedirs(UPLOADS_DIR, exist_ok=True)
    
    # Load resumes
    student_index = 0
    loaded_count = 0
    
    for pdf_path in pdf_files:
        try:
            # Get student for this resume (cycle through students)
            student = students[student_index % len(students)]
            student_id, student_name, student_email = student
            
            # Generate filename
            timestamp = int(time.time())
            original_name = os.path.basename(pdf_path)
            new_filename = f"{student_id}_{timestamp}_{original_name}"
            new_path = os.path.join(UPLOADS_DIR, new_filename)
            
            # Copy file
            shutil.copy2(pdf_path, new_path)
            print(f"  📋 Copied: {original_name} → {new_filename}")
            
            # Create application record
            cursor.execute('''
                INSERT INTO applications (job_id, student_id, resume_filename, status, created_at)
                VALUES (?, ?, ?, 'Applied', datetime('now'))
            ''', (JOB_ID, student_id, new_filename))
            
            print(f"    ✓ Created application for {student_name} ({student_email})")
            
            student_index += 1
            loaded_count += 1
            
        except Exception as e:
            print(f"  ❌ Error processing {pdf_path}: {e}")
    
    conn.commit()
    conn.close()
    
    print(f"\n✅ Teacher resumes loaded successfully!")
    print(f"📊 Loaded {loaded_count} resumes for Teacher job (ID: {JOB_ID})")
    print(f"\n📋 Next Steps:")
    print(f"1. Login as recruiter")
    print(f"2. View the Teacher job in your dashboard")
    print(f"3. Click 'Analyze Resumes' to score all resumes with AI")
    print(f"4. Click 'Shortlist Top Candidates' to send personalized emails")

if __name__ == '__main__':
    load_teacher_resumes()
