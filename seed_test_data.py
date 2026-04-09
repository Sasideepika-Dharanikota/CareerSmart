"""
Script to seed test data: sample users and job applications
Run this ONCE to populate the database with test students and a job listing.
Then students can upload resumes through the normal UI flow.
"""

import sqlite3
from werkzeug.security import generate_password_hash
from datetime import datetime
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "app.db")

def seed_data():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    
    # Sample recruiter (if not already exists)
    try:
        cur.execute(
            "INSERT INTO users (name, email, password_hash, role, created_at) VALUES (?, ?, ?, ?, ?)",
            ("Test Recruiter", "recruiter@test.com", generate_password_hash("password"), "recruiter", datetime.utcnow().isoformat())
        )
        print("✓ Added test recruiter: recruiter@test.com / password")
    except sqlite3.IntegrityError:
        print("✓ Test recruiter already exists")
    
    # Sample students
    students = [
        ("Alice Johnson", "alice@test.com"),
        ("Bob Smith", "bob@test.com"),
        ("Charlie Davis", "charlie@test.com"),
        ("Diana Wilson", "diana@test.com"),
        ("Eve Martinez", "eve@test.com"),
    ]
    
    for name, email in students:
        try:
            cur.execute(
                "INSERT INTO users (name, email, password_hash, role, created_at) VALUES (?, ?, ?, ?, ?)",
                (name, email, generate_password_hash("password"), "student", datetime.utcnow().isoformat())
            )
            print(f"✓ Added student: {email} / password")
        except sqlite3.IntegrityError:
            print(f"✓ Student {email} already exists")
    
    # Get recruiter ID
    cur.execute("SELECT id FROM users WHERE email = ?", ("recruiter@test.com",))
    recruiter = cur.fetchone()
    if not recruiter:
        print("ERROR: Could not find recruiter")
        conn.close()
        return
    
    recruiter_id = recruiter[0]
    
    # Sample job posting
    try:
        cur.execute(
            """INSERT INTO jobs (recruiter_id, title, description, skills, education, experience, certifications, created_at) 
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                recruiter_id,
                "Senior Python Developer",
                "We are looking for an experienced Python developer with expertise in data processing and machine learning.",
                "Python, Flask, SQL, NLP, Machine Learning, TensorFlow",
                "Bachelor's in Computer Science or related field",
                "5+ years of Python development experience",
                "AWS Certification, Machine Learning Certification (optional)",
                datetime.utcnow().isoformat()
            )
        )
        print("✓ Added sample job: 'Senior Python Developer'")
    except sqlite3.IntegrityError:
        print("✓ Sample job already exists")
    
    conn.commit()
    conn.close()
    
    print("\n✅ Test data seeded successfully!")
    print("\n📋 Next Steps:")
    print("1. Login as recruiter: recruiter@test.com / password")
    print("2. View your dashboard and the job posting")
    print("3. Login as students (alice@test.com, bob@test.com, etc.) and apply with resume PDFs")
    print("4. Back to recruiter dashboard → Analyze resumes → Shortlist candidates")

if __name__ == "__main__":
    seed_data()
