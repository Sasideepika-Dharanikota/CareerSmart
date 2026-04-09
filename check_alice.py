import sqlite3

conn = sqlite3.connect('app.db')
c = conn.cursor()

# Get Alice's job applications count
c.execute("""
    SELECT j.title, COUNT(*) as count
    FROM applications a 
    JOIN jobs j ON a.job_id = j.id 
    JOIN users u ON a.student_id = u.id 
    WHERE u.email = 'alice@test.com'
    GROUP BY j.title
    ORDER BY count DESC
""")

print("Alice's Job Applications:")
print("-" * 50)
for title, count in c.fetchall():
    print(f"{title}: {count} applications")

conn.close()
