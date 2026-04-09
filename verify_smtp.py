import os
from dotenv import load_dotenv
load_dotenv()

from email_service import EmailConfig, send_email_sync

print("--- Email System Verification ---")
EmailConfig.print_status()

print(f"SMTP Host: {EmailConfig.SMTP_HOST}")
print(f"SMTP Port: {EmailConfig.SMTP_PORT}")
print(f"SMTP User: {EmailConfig.SMTP_USER}")
print(f"MAIL_ENABLED: {EmailConfig.MAIL_ENABLED}")

if not EmailConfig.MAIL_ENABLED:
    print("❌ ERROR: Email system is NOT enabled. Check SMTP_USER and SMTP_PASS in .env")
else:
    print("✅ Configuration looks good. Testing connection...")
    try:
        import smtplib
        with smtplib.SMTP(EmailConfig.SMTP_HOST, EmailConfig.SMTP_PORT) as server:
            server.starttls()
            server.login(EmailConfig.SMTP_USER, EmailConfig.SMTP_PASS)
            print("✅ SMTP Login Successful!")
            
            # test_email = "damarlasruthisri@gmail.com"
            # print(f"Sending test email to {test_email}...")
            # success = send_email_sync(
            #     test_email, 
            #     "CareerSmart Email Test", 
            #     "<h1>Success</h1><p>The email system is working correctly.</p>"
            # )
            # if success:
            #     print(f"✅ Test email sent to {test_email}")
            # else:
            #     print(f"❌ Failed to send test email to {test_email}")
    except Exception as e:
        print(f"❌ Connection Error: {str(e)}")
