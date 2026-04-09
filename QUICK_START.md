# 🚀 Quick Start Guide - Automated Email System

## ⚡ 3-Step Setup

### Step 1: Install Dependencies
```bash
pip install python-dotenv sentence-transformers
```

### Step 2: Configure Gmail
```bash
# Copy template
copy .env.example .env

# Edit .env and add:
SMTP_USER=your-email@gmail.com
SMTP_PASS=your-16-char-app-password
```

**Get Gmail App Password**: [https://myaccount.google.com/apppasswords](https://myaccount.google.com/apppasswords)

### Step 3: Run Application
```bash
python app.py
```

---

## 📧 How It Works

### Automatic Emails

When recruiter updates status:
- **Shortlisted** → Sends congratulatory email ✅
- **Rejected** → Sends feedback email 💙

### Features
- ✅ Professional HTML templates
- ✅ AI-generated feedback
- ✅ Match score visualization
- ✅ No duplicate emails
- ✅ Async sending (non-blocking)

---

## 🧪 Test Email System

```bash
python test_email_system.py
```

This will:
1. Check your configuration
2. Send test shortlist email
3. Send test rejection email

---

## 📁 New Files

| File | Purpose |
|------|---------|
| `models.py` | Database operations |
| `routes.py` | Flask routes |
| `email_service.py` | Email functionality |
| `.env.example` | Configuration template |
| `test_email_system.py` | Test suite |
| `EMAIL_SETUP.md` | Detailed setup guide |

---

## 🔧 Troubleshooting

**Emails not sending?**
- Check `.env` has correct Gmail App Password
- Enable 2-Step Verification on Gmail
- Check spam folder

**Import errors?**
- Ensure all files in same directory
- Run: `pip install -r requirements.txt`

---

## 📚 Documentation

- **Setup Guide**: [EMAIL_SETUP.md](file:///c:/Users/sasid/Downloads/csss/EMAIL_SETUP.md)
- **Implementation Details**: See walkthrough artifact
- **Test Script**: [test_email_system.py](file:///c:/Users/sasid/Downloads/csss/test_email_system.py)

---

## ✨ What Changed

### Before
- Monolithic `app.py` (938 lines)
- Basic text emails
- No duplicate prevention

### After
- Modular structure (4 files)
- Professional HTML emails
- Duplicate prevention
- Async processing
- Comprehensive logging
