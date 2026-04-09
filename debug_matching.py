from app import extract_skills_from_text, extract_file_text, build_job_corpus, compute_match
import sqlite3
import os

# Get a job and its resumesas
conn = sqlite3.connect("app.db")
cur = conn.cursor()

# Get job 6
cur.execute("SELECT * FROM jobs WHERE id = 6")
job = cur.fetchone()
print(f"Job ID: {job[0]}, Title: {job[2]}")
print(f"Skills: {job[4]}")

skill_list = [s.strip() for s in job[4].split(",") if s.strip()]
print(f"Skill list ({len(skill_list)} items): {skill_list}")

# Get one application for this job
cur.execute("SELECT * FROM applications WHERE job_id = 6 LIMIT 1")
app = cur.fetchone()
print(f"\nApplication ID: {app[0]}")
print(f"Resume: {app[3]}")

resume_path = os.path.join("uploads", app[3])
resume_text = extract_file_text(resume_path, app[3])
print(f"\nResume text extracted: {len(resume_text)} characters")
print(f"First 200 chars: {resume_text[:200]}")

# Extract skills
found, missing = extract_skills_from_text(resume_text, skill_list)
print(f"\nFound skills: {found}")
print(f"Missing skills: {missing}")

job_text = build_job_corpus(job)
print(f"\nJob corpus: {len(job_text)} characters")
print(f"First 200 chars: {job_text[:200]}")

# Compute match
score = compute_match(job_text, resume_text, skill_list, found)
print(f"\nMatch score: {score}")
print(f"Match percent: {round(score * 100, 2)}%")

conn.close()
