# 🔐 Gmail App Password Setup - Quick Guide

## ⚠️ IMPORTANT: You Need a Gmail App Password

Your `.env` file has been created with:
- **Email**: academicarchive499@gmail.com
- **Password**: `your-app-password-here` ← **YOU MUST REPLACE THIS**

## 📝 How to Get Gmail App Password

### Step 1: Enable 2-Step Verification
1. Go to https://myaccount.google.com/security
2. Click on "2-Step Verification"
3. Follow the prompts to enable it (if not already enabled)

### Step 2: Generate App Password
1. Go to https://myaccount.google.com/apppasswords
2. Select app: **Mail**
3. Select device: **Windows Computer** (or Other)
4. Click **Generate**
5. Copy the 16-character password (e.g., `abcd efgh ijkl mnop`)

### Step 3: Update .env File
1. Open `.env` file in your project folder
2. Replace `your-app-password-here` with the 16-character password
3. Remove spaces from the password (e.g., `abcdefghijklmnop`)
4. Save the file

Example:
```
SMTP_PASS=abcdefghijklmnop
```

## ✅ After Setting Up

1. **Restart the application**:
   ```bash
   # Stop the current server (Ctrl+C)
   python app.py
   ```

2. **Test email sending**:
   ```bash
   python test_email_system.py
   ```

3. **Use the application**:
   - Sign up as recruiter
   - Post a job
   - Update application statuses
   - Emails will be sent automatically!

## 📧 Email Features

All emails will now include:
- **From**: academicarchive499@gmail.com
- **Signature**: Recruiter's name (who posted the job)
- **Footer**: "via CareerSmart Recruitment Platform"

Example signature:
```
Best regards,
John Doe
via CareerSmart Recruitment Platform
```

## 🔧 Troubleshooting

**"Invalid credentials" error?**
- Make sure you're using App Password, NOT your regular Gmail password
- Remove all spaces from the App Password
- Ensure 2-Step Verification is enabled

**"Less secure app" error?**
- This shouldn't happen with App Passwords
- Make sure you generated the password from https://myaccount.google.com/apppasswords

**Emails not sending?**
- Check console logs for error messages
- Verify SMTP_USER and SMTP_PASS in .env file
- Test with `python test_email_system.py`

---

**Next Step**: Get your Gmail App Password and update the `.env` file!
