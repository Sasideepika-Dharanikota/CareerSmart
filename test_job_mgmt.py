import sqlite3
import os
from models import update_job, delete_job, create_job, get_job_by_id

def test_job_management():
    # Setup
    recruiter_id = 1
    job_id = create_job(
        recruiter_id=recruiter_id,
        title="Test Job",
        description="Test Description",
        skills="Test Skills",
        education="Test Education",
        experience="Test Experience"
    )
    print(f"✅ Created job {job_id}")
    
    # Test Update
    success = update_job(
        job_id=job_id,
        recruiter_id=recruiter_id,
        title="Updated Job Title",
        description="Updated Description",
        skills="Python, SQL",
        education="B.S.",
        experience="5 years",
        certifications="None"
    )
    if success:
        job = get_job_by_id(job_id)
        if job['title'] == "Updated Job Title":
            print("✅ update_job successful")
        else:
            print(f"❌ update_job title mismatch: {job['title']}")
    else:
        print("❌ update_job failed")
        
    # Test Update (Security)
    wrong_recruiter_id = 999
    security_success = update_job(
        job_id=job_id,
        recruiter_id=wrong_recruiter_id,
        title="Hacked Title",
        description="X",
        skills="X",
        education="X",
        experience="X"
    )
    if not security_success:
        print("✅ update_job security check passed")
    else:
        print("❌ update_job security check FAILED")
        
    # Test Delete
    delete_success = delete_job(job_id, recruiter_id)
    if delete_success:
        job = get_job_by_id(job_id)
        if not job:
            print("✅ delete_job successful")
        else:
            print("❌ delete_job failed: job still exists")
    else:
        print("❌ delete_job failed")

if __name__ == "__main__":
    if os.path.exists("app.db"):
        test_job_management()
    else:
        print("❌ app.db not found")
