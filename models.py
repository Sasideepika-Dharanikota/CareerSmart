"""
Database models and operations for CareerSmart application.
"""
import sqlite3
import os
import re
from datetime import datetime
from typing import List, Tuple, Dict, Optional
from werkzeug.security import generate_password_hash, check_password_hash

APP_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(APP_DIR, "app.db")
ALLOWED_EXTENSIONS = {"pdf", "docx", "doc", "jpg", "jpeg", "png", "txt"}


def get_db():
    """Get database connection with row factory."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Initialize database with required tables."""
    conn = get_db()
    cur = conn.cursor()
    
    # Users table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL,
            company_name TEXT,
            designation TEXT,
            created_at TEXT NOT NULL,
            reset_token TEXT,
            reset_token_expiry TEXT
        )
    """)
    
    # Jobs table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS jobs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            recruiter_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            skills TEXT NOT NULL,
            education TEXT NOT NULL,
            experience TEXT NOT NULL,
            certifications TEXT,
            created_at TEXT NOT NULL,
            FOREIGN KEY (recruiter_id) REFERENCES users (id)
        )
    """)
    
    # Applications table with email tracking
    cur.execute("""
        CREATE TABLE IF NOT EXISTS applications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            job_id INTEGER NOT NULL,
            student_id INTEGER NOT NULL,
            resume_filename TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Applied',
            match_score REAL,
            missing_skills TEXT,
            feedback TEXT,
            created_at TEXT NOT NULL,
            email_sent INTEGER DEFAULT 0,
            email_sent_at TEXT,
            last_status TEXT,
            FOREIGN KEY (job_id) REFERENCES jobs (id),
            FOREIGN KEY (student_id) REFERENCES users (id)
        )
    """)
    
    # Check if email tracking columns exist, add if missing
    try:
        cur.execute("SELECT email_sent FROM applications LIMIT 1")
    except sqlite3.OperationalError:
        cur.execute("ALTER TABLE applications ADD COLUMN email_sent INTEGER DEFAULT 0")
        cur.execute("ALTER TABLE applications ADD COLUMN email_sent_at TEXT")
        cur.execute("ALTER TABLE applications ADD COLUMN last_status TEXT")
        print("✅ Added email tracking columns to applications table")

    # Check if reset token columns exist, add if missing
    try:
        cur.execute("SELECT reset_token FROM users LIMIT 1")
    except sqlite3.OperationalError:
        cur.execute("ALTER TABLE users ADD COLUMN reset_token TEXT")
        cur.execute("ALTER TABLE users ADD COLUMN reset_token_expiry TEXT")
        print("✅ Added reset token columns to users table")
    
    # Check if company and designation columns exist, add if missing
    try:
        cur.execute("SELECT company_name FROM users LIMIT 1")
    except sqlite3.OperationalError:
        cur.execute("ALTER TABLE users ADD COLUMN company_name TEXT")
        cur.execute("ALTER TABLE users ADD COLUMN designation TEXT")
        print("✅ Added company and designation columns to users table")
    
    # Contact messages table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS contact_messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            message TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)
    
    conn.commit()
    conn.close()


def allowed_file(filename: str) -> bool:
    """Check if file extension is allowed."""
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def clean_text(text: str) -> str:
    """Clean and normalize text for NLP processing."""
    text = text.lower()
    text = re.sub(r"[^a-z0-9\s\+\#\-]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


# ==================== User Operations ====================

def create_user(name: str, email: str, password: str, role: str, 
                company_name: str = None, designation: str = None) -> Optional[int]:
    """
    Create a new user.
    
    Returns:
        User ID if successful, None if email already exists
    """
    conn = get_db()
    cur = conn.cursor()
    try:
        cur.execute(
            """INSERT INTO users (name, email, password_hash, role, company_name, 
               designation, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (name, email.lower(), generate_password_hash(password), role, 
             company_name, designation, datetime.utcnow().isoformat()),
        )
        conn.commit()
        user_id = cur.lastrowid
        conn.close()
        return user_id
    except sqlite3.IntegrityError:
        conn.close()
        return None


def get_user_by_email(email: str) -> Optional[sqlite3.Row]:
    """Get user by email address."""
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE email = ?", (email.lower(),))
    user = cur.fetchone()
    conn.close()
    return user


def get_user_by_id(user_id: int) -> Optional[sqlite3.Row]:
    """Get user by ID."""
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE id = ?", (user_id,))
    user = cur.fetchone()
    conn.close()
    return user


def set_user_reset_token(email: str, token: str, expiry: datetime) -> bool:
    """Set reset token and expiry for a user."""
    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        "UPDATE users SET reset_token = ?, reset_token_expiry = ? WHERE email = ?",
        (token, expiry.isoformat(), email.lower())
    )
    conn.commit()
    success = cur.rowcount > 0
    conn.close()
    return success


def get_user_by_reset_token(token: str) -> Optional[sqlite3.Row]:
    """Get user by reset token if not expired."""
    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        "SELECT * FROM users WHERE reset_token = ? AND reset_token_expiry > ?",
        (token, datetime.utcnow().isoformat())
    )
    user = cur.fetchone()
    conn.close()
    return user


def reset_user_password(user_id: int, new_password: str) -> bool:
    """Update user password and clear reset token."""
    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        "UPDATE users SET password_hash = ?, reset_token = NULL, reset_token_expiry = NULL WHERE id = ?",
        (generate_password_hash(new_password), user_id)
    )
    conn.commit()
    success = cur.rowcount > 0
    conn.close()
    return success


def verify_password(user: sqlite3.Row, password: str) -> bool:
    """Verify user password."""
    return check_password_hash(user["password_hash"], password)


# ==================== Job Operations ====================

def create_job(recruiter_id: int, title: str, description: str, skills: str,
               education: str, experience: str, certifications: str = "") -> int:
    """Create a new job posting."""
    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        """INSERT INTO jobs (recruiter_id, title, description, skills, education, 
           experience, certifications, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
        (recruiter_id, title, description, skills, education, experience, 
         certifications, datetime.utcnow().isoformat()),
    )
    conn.commit()
    job_id = cur.lastrowid
    conn.close()
    return job_id


def get_job_by_id(job_id: int) -> Optional[sqlite3.Row]:
    """Get job by ID with recruiter info."""
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        SELECT jobs.*, users.company_name, users.designation, users.name as recruiter_name
        FROM jobs 
        JOIN users ON jobs.recruiter_id = users.id 
        WHERE jobs.id = ?
    """, (job_id,))
    job = cur.fetchone()
    conn.close()
    return job


def get_jobs_by_recruiter(recruiter_id: int) -> List[sqlite3.Row]:
    """Get all jobs posted by a recruiter."""
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM jobs WHERE recruiter_id = ? ORDER BY created_at DESC", (recruiter_id,))
    jobs = cur.fetchall()
    conn.close()
    return jobs


def get_all_jobs() -> List[sqlite3.Row]:
    """Get all job postings with recruiter info."""
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        SELECT jobs.*, users.company_name, users.designation 
        FROM jobs 
        JOIN users ON jobs.recruiter_id = users.id 
        ORDER BY jobs.created_at DESC
    """)
    jobs = cur.fetchall()
    conn.close()
    return jobs


def update_job(job_id: int, recruiter_id: int, title: str, description: str, skills: str,
               education: str, experience: str, certifications: str = "") -> bool:
    """
    Update an existing job posting.
    
    Returns:
        True if updated, False if job not found or not owned by recruiter
    """
    conn = get_db()
    cur = conn.cursor()
    
    # Check ownership
    cur.execute("SELECT id FROM jobs WHERE id = ? AND recruiter_id = ?", (job_id, recruiter_id))
    if not cur.fetchone():
        conn.close()
        return False
        
    cur.execute(
        """UPDATE jobs 
           SET title = ?, description = ?, skills = ?, education = ?, 
               experience = ?, certifications = ?
           WHERE id = ?""",
        (title, description, skills, education, experience, certifications, job_id),
    )
    conn.commit()
    conn.close()
    return True


def delete_job(job_id: int, recruiter_id: int) -> bool:
    """
    Delete a job posting and its associated applications.
    
    Returns:
        True if deleted, False if job not found or not owned by recruiter
    """
    conn = get_db()
    cur = conn.cursor()
    
    # Check ownership
    cur.execute("SELECT id FROM jobs WHERE id = ? AND recruiter_id = ?", (job_id, recruiter_id))
    if not cur.fetchone():
        conn.close()
        return False
        
    # Delete applications first (foreign key constraint)
    cur.execute("DELETE FROM applications WHERE job_id = ?", (job_id,))
    
    # Delete job
    cur.execute("DELETE FROM jobs WHERE id = ?", (job_id,))
    
    conn.commit()
    conn.close()
    return True


# ==================== Application Operations ====================

def create_application(job_id: int, student_id: int, resume_filename: str) -> int:
    """Create a new job application."""
    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO applications (job_id, student_id, resume_filename, created_at) VALUES (?, ?, ?, ?)",
        (job_id, student_id, resume_filename, datetime.utcnow().isoformat()),
    )
    conn.commit()
    app_id = cur.lastrowid
    conn.close()
    return app_id


def get_application_by_id(app_id: int) -> Optional[sqlite3.Row]:
    """Get application by ID."""
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM applications WHERE id = ?", (app_id,))
    app = cur.fetchone()
    conn.close()
    return app


def get_applications_by_job(job_id: int) -> List[sqlite3.Row]:
    """Get all applications for a job with user details."""
    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        """
        SELECT a.*, u.name, u.email
        FROM applications a
        JOIN users u ON a.student_id = u.id
        WHERE a.job_id = ?
        ORDER BY a.match_score DESC NULLS LAST, a.created_at DESC
        """,
        (job_id,),
    )
    applications = cur.fetchall()
    conn.close()
    return applications


def get_applications_by_student(student_id: int) -> List[sqlite3.Row]:
    """Get all applications by a student with job details."""
    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        """
        SELECT a.*, j.title, j.description
        FROM applications a
        JOIN jobs j ON a.job_id = j.id
        WHERE a.student_id = ?
        ORDER BY a.created_at DESC
        """,
        (student_id,),
    )
    applications = cur.fetchall()
    conn.close()
    return applications


def check_existing_application(job_id: int, student_id: int) -> Optional[sqlite3.Row]:
    """Check if student already applied for a job."""
    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        "SELECT * FROM applications WHERE job_id = ? AND student_id = ?",
        (job_id, student_id),
    )
    app = cur.fetchone()
    conn.close()
    return app


def update_application_analysis(app_id: int, match_score: float, 
                                missing_skills: str, feedback: str):
    """Update application with AI analysis results."""
    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        "UPDATE applications SET match_score = ?, missing_skills = ?, feedback = ? WHERE id = ?",
        (match_score, missing_skills, feedback, app_id),
    )
    conn.commit()
    conn.close()


def update_application_status(app_id: int, status: str) -> Tuple[bool, Optional[str]]:
    """
    Update application status and track for email sending.
    
    Returns:
        (should_send_email, previous_status)
    """
    conn = get_db()
    cur = conn.cursor()
    
    # Get current status
    cur.execute("SELECT status, last_status, email_sent FROM applications WHERE id = ?", (app_id,))
    app = cur.fetchone()
    
    if not app:
        conn.close()
        return False, None
    
    previous_status = app["status"]
    last_status = app["last_status"]
    email_sent = app["email_sent"]
    
    # Determine if email should be sent
    # Send email only if status changed to Shortlisted or Rejected and not already sent for this status
    should_send = (
        status in ["Shortlisted", "Rejected", "Not Shortlisted"] and 
        (status != last_status or email_sent == 0)
    )
    
    # Update status
    cur.execute(
        "UPDATE applications SET status = ? WHERE id = ?",
        (status, app_id),
    )
    conn.commit()
    conn.close()
    
    return should_send, previous_status


def mark_email_sent(app_id: int, status: str):
    """Mark that email has been sent for this application status."""
    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        """UPDATE applications 
           SET email_sent = 1, email_sent_at = ?, last_status = ? 
           WHERE id = ?""",
        (datetime.utcnow().isoformat(), status, app_id),
    )
    conn.commit()
    conn.close()


def get_application_count_by_recruiter(recruiter_id: int) -> int:
    """Get total number of applications for recruiter's jobs."""
    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        """SELECT COUNT(*) FROM applications a 
           JOIN jobs j ON a.job_id = j.id 
           WHERE j.recruiter_id = ?""",
        (recruiter_id,),
    )
    count = cur.fetchone()[0]
    conn.close()
    return count
# ==================== Contact Messages ====================

def save_contact_message(name: str, email: str, message: str) -> int:
    """Save a contact form submission."""
    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO contact_messages (name, email, message, created_at) VALUES (?, ?, ?, ?)",
        (name, email.lower(), message.strip(), datetime.utcnow().isoformat())
    )
    conn.commit()
    msg_id = cur.lastrowid
    conn.close()
    return msg_id
