from app import extract_skills_from_text, extract_file_text, build_job_corpus, compute_match
import sqlite3
import os

# Get a job and its resumes
conn = sqlite3.connect("app.db")
cur = conn.cursor()

# Get job 6 with PDF file
cur.execute("SELECT * FROM applications WHERE job_id = 6 AND resume_filename LIKE '%.pdf' LIMIT 1")
app = cur.fetchone()

if app:
    print(f"Application ID: {app[0]}")
    print(f"Resume file: {app[3]}")
    
    # Get the job info
    cur.execute("SELECT * FROM jobs WHERE id = 6")
    job = cur.fetchone()
    print(f"\nJob: {job[2] if isinstance(job, tuple) else job['title']}")
    
    skill_list = [s.strip() for s in (job[4] if isinstance(job, tuple) else job['skills']).split(",") if s.strip()]
    print(f"Skills ({len(skill_list)}): {skill_list[:5]}...")
    
    resume_path = os.path.join("uploads", app[3])
    if os.path.exists(resume_path):
        resume_text = extract_file_text(resume_path, app[3])
        print(f"\nResume text extracted: {len(resume_text)} characters")
        
        # Extract skills
        found, missing = extract_skills_from_text(resume_text, skill_list)
        print(f"Found {len(found)} skills: {found[:3]}..." if found else "No skills found")
        print(f"Missing {len(missing)} skills")
        
        job_text = build_job_corpus(job)
        print(f"\nJob corpus: {len(job_text)} characters")
        
        # Compute match
        score = compute_match(job_text, resume_text, skill_list, found)
        print(f"\nMatch score (0-1): {score}")
        print(f"Match percent: {round(score * 100, 2)}%")
    else:
        print(f"File not found: {resume_path}")
else:
    print("No PDF applications found for job 6")

conn.close()
