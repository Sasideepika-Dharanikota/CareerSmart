# CareerSmart

AI-based resume screening, ranking, and feedback platform with Recruiter and Student dashboards.

## Setup

```bash
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Open `http://127.0.0.1:5000`.

## Notes
- SQLite database is stored at `app.db`.
- Uploaded resumes are stored in `uploads/`.
- Email sending uses SMTP if `SMTP_HOST`, `SMTP_USER`, `SMTP_PASS`, and optional `SMTP_PORT` are set. Otherwise emails are logged to console.

## Recruiter Flow
1. Sign up as Recruiter.
2. Post jobs.
3. Analyze & rank applicants.
4. Shortlist Top N to send emails.

## Student Flow
1. Sign up as Student.
2. Browse jobs and apply with PDF resume.
3. View status + feedback.
