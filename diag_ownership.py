import sqlite3
import os

DB_PATH = "app.db"

def check_ownership():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    
    email = "sasideepikadharanikota20@gmail.com"
    r = cur.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
    if not r:
        print(f"❌ User {email} not found")
        return
    
    print(f"✅ User found: ID={r['id']}, Name={r['name']}")
    
    js = cur.execute("SELECT * FROM jobs WHERE recruiter_id = ?", (r['id'],)).fetchall()
    if not js:
        print(f"❌ User {email} has posted NO jobs.")
    else:
        for j in js:
            print(f"✅ Job ID {j['id']}: {j['title']}")
            
            apps = cur.execute("SELECT a.*, u.email FROM applications a JOIN users u ON a.student_id = u.id WHERE a.job_id = ?", (j['id'],)).fetchall()
            for a in apps:
                print(f"   📄 Application ID {a['id']}: {a['email']}, Match Score: {a['match_score']}, Status: {a['status']}")
    
    conn.close()

if __name__ == "__main__":
    check_ownership()
