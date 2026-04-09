"""
Test script for email system functionality.
Run this to verify email configuration and sending.
"""
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

from email_service import EmailConfig, send_email_sync, send_shortlist_email, send_rejection_email

def test_email_config():
    """Test email configuration."""
    print("=" * 60)
    print("EMAIL CONFIGURATION TEST")
    print("=" * 60)
    print(f"SMTP Host: {EmailConfig.SMTP_HOST}")
    print(f"SMTP Port: {EmailConfig.SMTP_PORT}")
    print(f"SMTP User: {EmailConfig.SMTP_USER}")
    print(f"SMTP Pass: {'*' * len(EmailConfig.SMTP_PASS) if EmailConfig.SMTP_PASS else 'NOT SET'}")
    print(f"Mail From Name: {EmailConfig.MAIL_FROM_NAME}")
    print(f"Mail Enabled: {EmailConfig.MAIL_ENABLED}")
    print("=" * 60)
    
    if not EmailConfig.MAIL_ENABLED:
        print("\n⚠️  WARNING: Email is not configured!")
        print("Please set SMTP_USER and SMTP_PASS in your .env file")
        print("\nSee EMAIL_SETUP.md for instructions on getting Gmail App Password")
        return False
    
    print("\n✅ Email configuration looks good!")
    return True


def test_shortlist_email():
    """Test shortlist email template."""
    print("\n" + "=" * 60)
    print("TESTING SHORTLIST EMAIL")
    print("=" * 60)
    
    test_email = input("Enter your email address to receive test email: ").strip()
    if not test_email:
        print("❌ No email provided, skipping test")
        return
    
    print(f"\n📧 Sending shortlist email to {test_email}...")
    
    send_shortlist_email(
        candidate_email=test_email,
        candidate_name="Test Candidate",
        job_title="Senior Python Developer",
        match_score=85.5,
        strengths="Python, Flask, SQL, Machine Learning, REST APIs",
        next_steps="Our recruitment team will contact you within 2-3 business days to schedule a technical interview."
    )
    
    print("✅ Shortlist email queued for async sending")
    print("Check your inbox in a few seconds!")


def test_rejection_email():
    """Test rejection email template."""
    print("\n" + "=" * 60)
    print("TESTING REJECTION EMAIL")
    print("=" * 60)
    
    test_email = input("Enter your email address to receive test email: ").strip()
    if not test_email:
        print("❌ No email provided, skipping test")
        return
    
    print(f"\n📧 Sending rejection email to {test_email}...")
    
    send_rejection_email(
        candidate_email=test_email,
        candidate_name="Test Candidate",
        job_title="Senior Python Developer",
        match_score=62.3,
        feedback="AI Feedback: Match score 62.3%. Your profile shows good foundational skills in Python and web development. However, we're looking for candidates with more advanced experience in machine learning and cloud technologies.",
        missing_skills="Machine Learning, TensorFlow, AWS, Docker, Kubernetes"
    )
    
    print("✅ Rejection email queued for async sending")
    print("Check your inbox in a few seconds!")


def main():
    """Run all tests."""
    print("\n🧪 CareerSmart Email System Test Suite\n")
    
    # Test configuration
    if not test_email_config():
        print("\n⚠️  Skipping email sending tests due to missing configuration")
        return
    
    # Ask user which tests to run
    print("\n" + "=" * 60)
    print("SELECT TESTS TO RUN")
    print("=" * 60)
    print("1. Test Shortlist Email")
    print("2. Test Rejection Email")
    print("3. Test Both")
    print("4. Skip Email Tests")
    
    choice = input("\nEnter your choice (1-4): ").strip()
    
    if choice == "1":
        test_shortlist_email()
    elif choice == "2":
        test_rejection_email()
    elif choice == "3":
        test_shortlist_email()
        print("\n" + "-" * 60)
        test_rejection_email()
    else:
        print("\n✅ Tests complete!")
        return
    
    print("\n" + "=" * 60)
    print("✅ ALL TESTS COMPLETE!")
    print("=" * 60)
    print("\nNote: Emails are sent asynchronously in background threads.")
    print("It may take a few seconds for emails to arrive in your inbox.")
    print("\nIf you don't receive emails, check:")
    print("  1. Your .env file has correct SMTP credentials")
    print("  2. Gmail App Password is valid (not regular password)")
    print("  3. 2-Step Verification is enabled on your Gmail account")
    print("  4. Check spam/junk folder")


if __name__ == "__main__":
    main()
