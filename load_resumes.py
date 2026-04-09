"""
Script to bulk-load sample resumes into the system.
Place your PDF resume files in a 'sample_resumes/' folder, then run this script.
"""

import os
import sqlite3
import shutil
from datetime import datetime
from werkzeug.utils import secure_filename

DB_PATH = os.path.join(os.path.dirname(__file__), "app.db")
SAMPLE_RESUMES_DIR = os.path.join(os.path.dirname(__file__), "sample_resumes")
UPLOADS_DIR = os.path.join(os.path.dirname(__file__), "uploads")

def load_sample_resumes(job_id=1):
    """
    Load all PDF files from sample_resumes/ folder (including subfolders) and create applications.
    """
    
    if not os.path.exists(SAMPLE_RESUMES_DIR):
        print(f"❌ Folder not found: {SAMPLE_RESUMES_DIR}")
        print(f"📁 Please create the 'sample_resumes' folder and place PDF files in it (or in subfolders).")
        return
    
    # Get all PDF files recursively from all subfolders
    pdf_files = []
    for root, dirs, files in os.walk(SAMPLE_RESUMES_DIR):
        for file in files:
            if file.lower().endswith('.pdf'):
                full_path = os.path.join(root, file)
                pdf_files.append(full_path)
    
    if not pdf_files:
        print(f"❌ No PDF files found in {SAMPLE_RESUMES_DIR} or its subfolders")
        print(f"📁 Tip: You can organize resumes in subfolders like:")
        print(f"   sample_resumes/")
        print(f"   ├── junior/")
        print(f"   │   ├── resume1.pdf")
        print(f"   │   └── resume2.pdf")
        print(f"   ├── senior/")
        print(f"   │   ├── resume3.pdf")
        print(f"   │   └── resume4.pdf")
        return
    
    print(f"📄 Found {len(pdf_files)} PDF files (including in subfolders)")
    
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    
    # Verify job exists
    cur.execute("SELECT id, title FROM jobs WHERE id = ?", (job_id,))
    job = cur.fetchone()
    if not job:
        print(f"❌ Job ID {job_id} not found in database")
        conn.close()
        return
    
    print(f"✓ Target job: {job[1]}")
    
    # Get all students
    cur.execute("SELECT id, name, email FROM users WHERE role = 'student' ORDER BY id")
    students = cur.fetchall()
    
    if not students:
        print("❌ No students found in database. Run seed_test_data.py first.")
        conn.close()
        return
    
    print(f"✓ Found {len(students)} students to assign resumes")
    
    # Process each PDF
    for idx, source_path in enumerate(pdf_files):
        pdf_file = os.path.basename(source_path)
        
        # Assign to student (cycle through if more PDFs than students)
        student_idx = idx % len(students)
        student_id, student_name, student_email = students[student_idx]
        
        # Create filename like app does: {user_id}_{timestamp}_{original_name}
        timestamp = int(datetime.utcnow().timestamp()) + idx  # Add idx to ensure unique timestamps
        filename = secure_filename(f"{student_id}_{timestamp}_{pdf_file}")
        dest_path = os.path.join(UPLOADS_DIR, filename)
        
        # Copy file to uploads
        try:
            shutil.copy2(source_path, dest_path)
            print(f"  📋 Copied: {pdf_file} → {filename}")
        except Exception as e:
            print(f"  ❌ Error copying {pdf_file}: {e}")
            continue
        
        # Create application record
        try:
            cur.execute(
                """INSERT INTO applications (job_id, student_id, resume_filename, created_at, status) 
                   VALUES (?, ?, ?, ?, ?)""",
                (job_id, student_id, filename, datetime.utcnow().isoformat(), "Applied")
            )
            print(f"    ✓ Created application for {student_name} ({student_email})")
        except sqlite3.IntegrityError as e:
            print(f"    ⚠ Application may already exist: {e}")
            cur.execute("ROLLBACK")
        except Exception as e:
            print(f"    ❌ Error creating application: {e}")
            continue
    
    conn.commit()
    conn.close()
    
    print("\n✅ Sample resumes loaded successfully!")
    print("\n📋 Next Steps:")
    print("1. Login as recruiter: recruiter@test.com / password")
    print("2. View the job in your dashboard")
    print("3. Click 'Analyze Resumes' to score all resumes with AI")
    print("4. Click 'Shortlist Top 10' to send personalized emails")

if __name__ == "__main__":
    # You can change job_id if you have multiple jobs
    load_sample_resumes(job_id=1)
