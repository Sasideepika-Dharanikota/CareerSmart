# CareerSmart - Automated Email System Setup

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Email Settings

1. Copy the example environment file:
```bash
copy .env.example .env
```

2. Edit `.env` and add your Gmail credentials:

```env
SECRET_KEY=your-random-secret-key-here
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASS=your-app-password-here
MAIL_FROM_NAME=CareerSmart
```

### 3. Get Gmail App Password

1. Go to [Google Account Security](https://myaccount.google.com/security)
2. Enable **2-Step Verification**
3. Go to [App Passwords](https://myaccount.google.com/apppasswords)
4. Generate an app password for "Mail"
5. Use that 16-character password as `SMTP_PASS` in your `.env` file

### 4. Run the Application

```bash
python app.py
```

## 📧 Email Features

### Automatic Email Triggers

Emails are automatically sent when recruiters update application status:

- **Shortlisted** → Professional congratulatory email with:
  - Match score visualization
  - Key strengths summary
  - Next steps information
  
- **Rejected/Not Shortlisted** → Constructive feedback email with:
  - AI-generated improvement suggestions
  - Missing skills breakdown
  - Encouraging tone

### Duplicate Prevention

- Emails are only sent when status changes
- Database tracks `email_sent`, `email_sent_at`, and `last_status`
- No duplicate emails for the same status

### Async Processing

- Uses Python threading for non-blocking email sending
- Main request completes immediately
- Emails sent in background threads

## 🏗️ Architecture

### Modular Structure

```
csss/
├── app.py              # Main Flask app with NLP module
├── models.py           # Database operations
├── routes.py           # Flask routes
├── email_service.py    # Email functionality
├── templates/          # HTML templates
├── static/             # CSS/JS assets
└── uploads/            # Resume uploads
```

### Key Components

1. **models.py** - Database layer
   - User, Job, Application CRUD operations
   - Email tracking columns
   - Duplicate prevention logic

2. **email_service.py** - Email service
   - HTML email templates
   - Threading-based async sending
   - SMTP configuration
   - Error handling and logging

3. **routes.py** - Route handlers
   - Authentication routes
   - Recruiter dashboard
   - Student dashboard
   - Status update endpoint with email trigger

4. **app.py** - Application core
   - Flask initialization
   - NLP functions module
   - Route registration

## 🔧 Testing Email System

### Test Email Configuration

```python
# Run this in Python console to test SMTP connection
from email_service import send_email_sync

send_email_sync(
    to_email="test@example.com",
    subject="Test Email",
    html_body="<h1>Test</h1>",
    text_body="Test"
)
```

### Manual Testing Flow

1. Login as recruiter
2. Navigate to job details page
3. Click "Analyze Resumes" to generate match scores
4. Click "Auto-Shortlist Top N" to trigger emails
5. Check candidate email inboxes for notifications

### Individual Status Update

Recruiters can also update individual application status:
- New endpoint: `/recruiter/application/<app_id>/update_status`
- Sends email only if status changes to Shortlisted/Rejected
- Prevents duplicate emails

## 📊 Database Schema Updates

New columns added to `applications` table:

```sql
email_sent INTEGER DEFAULT 0
email_sent_at TEXT
last_status TEXT
```

These are automatically added when you run the app for the first time.

## 🐛 Troubleshooting

### Email Not Sending

1. Check `.env` file exists and has correct credentials
2. Verify Gmail App Password is correct (not regular password)
3. Check console logs for error messages
4. Ensure 2-Step Verification is enabled on Gmail

### Import Errors

If you see import errors, ensure all files are in the same directory:
- `app.py`
- `models.py`
- `routes.py`
- `email_service.py`

### Database Errors

If you see database errors, delete `app.db` and restart the app to recreate tables.

## 📝 Logging

Email service logs all activity:
- ✅ Successful email sends
- ⚠️ Configuration warnings
- ❌ Error messages with details

Check console output for real-time logs.
