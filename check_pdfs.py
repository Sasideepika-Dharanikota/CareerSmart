import sqlite3
import os

conn = sqlite3.connect("app.db")
cur = conn.cursor()

cur.execute("""
SELECT job_id, resume_filename, match_score 
FROM applications 
WHERE resume_filename LIKE '%.pdf'
LIMIT 10
""")

results = cur.fetchall()
print(f"Total PDF applications: {len(results)}\n")
for app in results:
    job_id, filename, score = app
    resume_path = os.path.join("uploads", filename)
    exists = os.path.exists(resume_path)
    print(f"Job {job_id}: {filename[:40]:40} | Score: {score} | Exists: {exists}")

conn.close()
