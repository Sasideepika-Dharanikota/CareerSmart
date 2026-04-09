"""
Email service for CareerSmart application.
Handles sending professional HTML emails with threading-based async processing.
"""
import os
import smtplib
import logging
import threading
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class EmailConfig:
    """Email configuration from environment variables."""
    SMTP_HOST = os.environ.get("SMTP_HOST", "smtp.gmail.com")
    SMTP_PORT = int(os.environ.get("SMTP_PORT", "587"))
    SMTP_USER = os.environ.get("SMTP_USER", "")
    SMTP_PASS = os.environ.get("SMTP_PASS", "")
    MAIL_FROM_NAME = os.environ.get("MAIL_FROM_NAME", "CareerSmart")
    MAIL_ENABLED = bool(os.environ.get("SMTP_USER") and os.environ.get("SMTP_PASS"))


def get_shortlist_email_html(candidate_name: str, job_title: str, 
                             match_score: float, strengths: str, 
                             next_steps: str, recruiter_name: str = "Recruitment Team") -> str:
    """Generate HTML template for shortlist email."""
    return f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <style>
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            line-height: 1.6;
            color: #333;
            max-width: 600px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f4f4f4;
        }}
        .container {{
            background: white;
            border-radius: 10px;
            padding: 30px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }}
        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            border-radius: 10px 10px 0 0;
            margin: -30px -30px 30px -30px;
            text-align: center;
        }}
        .header h1 {{
            margin: 0;
            font-size: 28px;
            font-weight: 600;
        }}
        .badge {{
            display: inline-block;
            background: rgba(255,255,255,0.2);
            padding: 8px 16px;
            border-radius: 20px;
            margin-top: 10px;
            font-size: 14px;
        }}
        .content {{
            padding: 20px 0;
        }}
        .greeting {{
            font-size: 18px;
            color: #333;
            margin-bottom: 20px;
        }}
        .score-section {{
            background: #f8f9fa;
            padding: 20px;
            border-radius: 8px;
            margin: 20px 0;
            border-left: 4px solid #667eea;
        }}
        .score-label {{
            font-size: 14px;
            color: #666;
            margin-bottom: 8px;
        }}
        .score-bar {{
            background: #e0e0e0;
            height: 30px;
            border-radius: 15px;
            overflow: hidden;
            position: relative;
        }}
        .score-fill {{
            background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
            height: 100%;
            width: {match_score}%;
            display: flex;
            align-items: center;
            justify-content: center;
            color: white;
            font-weight: bold;
            font-size: 14px;
        }}
        .strengths {{
            background: #e8f5e9;
            padding: 20px;
            border-radius: 8px;
            margin: 20px 0;
            border-left: 4px solid #4caf50;
        }}
        .strengths h3 {{
            margin-top: 0;
            color: #2e7d32;
            font-size: 16px;
        }}
        .strengths ul {{
            margin: 10px 0;
            padding-left: 20px;
        }}
        .strengths li {{
            margin: 8px 0;
            color: #333;
        }}
        .next-steps {{
            background: #fff3e0;
            padding: 20px;
            border-radius: 8px;
            margin: 20px 0;
            border-left: 4px solid #ff9800;
        }}
        .next-steps h3 {{
            margin-top: 0;
            color: #e65100;
            font-size: 16px;
        }}
        .footer {{
            margin-top: 30px;
            padding-top: 20px;
            border-top: 2px solid #f0f0f0;
            text-align: center;
            color: #666;
            font-size: 14px;
        }}
        .brand {{
            font-weight: 600;
            color: #667eea;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🎉 Congratulations!</h1>
            <div class="badge">You've Been Shortlisted</div>
        </div>
        
        <div class="content">
            <div class="greeting">
                Hi <strong>{candidate_name}</strong>,
            </div>
            
            <p>
                We're excited to inform you that you've been <strong>shortlisted</strong> for the 
                <strong>{job_title}</strong> position! Your profile stood out among many talented candidates.
            </p>
            
            <div class="strengths">
                <h3>✨ AI Feedback & Insights</h3>
                <div style="font-size: 14px; color: #333; line-height: 1.6;">
                    {strengths}
                </div>
            </div>
            
            <p>
                We're looking forward to the next stage of the hiring process with you. 
                Our team will be in touch shortly with further details.
            </p>
            
            <p style="margin-top: 30px;">
                Best regards,<br>
                <strong>{recruiter_name}</strong><br>
                <em>via CareerSmart Recruitment Platform</em>
            </p>
        </div>
        
        <div class="footer">
            <span class="brand">CareerSmart</span> - AI-Powered Resume Intelligence<br>
            © {datetime.now().year} CareerSmart. All rights reserved.
        </div>
    </div>
</body>
</html>
"""


def get_rejection_email_html(candidate_name: str, job_title: str, 
                             match_score: float, feedback: str, 
                             missing_skills: str, recruiter_name: str = "Recruitment Team") -> str:
    """Generate HTML template for rejection email with constructive feedback."""
    return f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <style>
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            line-height: 1.6;
            color: #333;
            max-width: 600px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f4f4f4;
        }}
        .container {{
            background: white;
            border-radius: 10px;
            padding: 30px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }}
        .header {{
            background: linear-gradient(135deg, #5f72bd 0%, #9b23ea 100%);
            color: white;
            padding: 30px;
            border-radius: 10px 10px 0 0;
            margin: -30px -30px 30px -30px;
            text-align: center;
        }}
        .header h1 {{
            margin: 0;
            font-size: 24px;
            font-weight: 600;
        }}
        .content {{
            padding: 20px 0;
        }}
        .greeting {{
            font-size: 18px;
            color: #333;
            margin-bottom: 20px;
        }}
        .score-section {{
            background: #f8f9fa;
            padding: 20px;
            border-radius: 8px;
            margin: 20px 0;
            border-left: 4px solid #5f72bd;
        }}
        .score-label {{
            font-size: 14px;
            color: #666;
            margin-bottom: 8px;
        }}
        .score-bar {{
            background: #e0e0e0;
            height: 30px;
            border-radius: 15px;
            overflow: hidden;
            position: relative;
        }}
        .score-fill {{
            background: linear-gradient(90deg, #5f72bd 0%, #9b23ea 100%);
            height: 100%;
            width: {match_score}%;
            display: flex;
            align-items: center;
            justify-content: center;
            color: white;
            font-weight: bold;
            font-size: 14px;
        }}
        .feedback-section {{
            background: #e3f2fd;
            padding: 20px;
            border-radius: 8px;
            margin: 20px 0;
            border-left: 4px solid #2196f3;
        }}
        .feedback-section h3 {{
            margin-top: 0;
            color: #1565c0;
            font-size: 16px;
        }}
        .improvement-section {{
            background: #fff3e0;
            padding: 20px;
            border-radius: 8px;
            margin: 20px 0;
            border-left: 4px solid #ff9800;
        }}
        .improvement-section h3 {{
            margin-top: 0;
            color: #e65100;
            font-size: 16px;
        }}
        .skills-list {{
            background: white;
            padding: 15px;
            border-radius: 6px;
            margin-top: 10px;
        }}
        .skill-tag {{
            display: inline-block;
            background: #ffecb3;
            color: #e65100;
            padding: 6px 12px;
            border-radius: 4px;
            margin: 4px;
            font-size: 13px;
        }}
        .encouragement {{
            background: #e8f5e9;
            padding: 20px;
            border-radius: 8px;
            margin: 20px 0;
            border-left: 4px solid #4caf50;
            text-align: center;
        }}
        .footer {{
            margin-top: 30px;
            padding-top: 20px;
            border-top: 2px solid #f0f0f0;
            text-align: center;
            color: #666;
            font-size: 14px;
        }}
        .brand {{
            font-weight: 600;
            color: #5f72bd;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>Thank You for Your Application</h1>
        </div>
        
        <div class="content">
            <div class="greeting">
                Hi <strong>{candidate_name}</strong>,
            </div>
            
            <p>
                Thank you for applying to the <strong>{job_title}</strong> position. 
                We truly appreciate the time and effort you invested in your application.
            </p>
            
            <p>
                After careful review, we are unable to move forward with your application at this time. 
                However, we believe in supporting your career growth and have prepared personalized feedback to help you succeed.
            </p>
            
            <div class="feedback-section">
                <h3>🤖 Detailed AI Feedback</h3>
                <div style="font-size: 14px; color: #333; line-height: 1.6;">
                    {feedback}
                </div>
            </div>
            
            <p style="margin-top: 20px;">
                <strong>Recommendation:</strong> We encourage you to focus on the suggested areas to strengthen your profile for future opportunities.
            </p>
            </div>
            
            <div class="encouragement">
                <p style="margin: 0; font-size: 16px; color: #2e7d32;">
                    <strong>💪 Keep Going!</strong><br>
                    Every application is a learning opportunity. We encourage you to continue developing these skills 
                    and apply for future opportunities with us.
                </p>
            </div>
            
            <p style="margin-top: 30px;">
                Best wishes for your career journey,<br>
                <strong>{recruiter_name}</strong><br>
                <em>via CareerSmart Recruitment Platform</em>
            </p>
        </div>
        
        <div class="footer">
            <span class="brand">CareerSmart</span> - AI-Powered Resume Intelligence<br>
            © {datetime.now().year} CareerSmart. All rights reserved.
        </div>
    </div>
</body>
</html>
"""


def send_email_sync(to_email: str, subject: str, html_body: str, 
                   text_body: Optional[str] = None) -> bool:
    """
    Send email synchronously using SMTP.
    
    Args:
        to_email: Recipient email address
        subject: Email subject
        html_body: HTML email body
    Returns:
        True if successful, False otherwise
    """
    if not EmailConfig.MAIL_ENABLED:
        logger.warning("⚠️  Email not configured. Logging email instead:")
        logger.info(f"To: {to_email}")
        logger.info(f"Subject: {subject}")
        logger.info(f"Body: {html_body[:200]}...")
        return False
    
    try:
        # Create message
        msg = MIMEMultipart('alternative')
        msg['Subject'] = subject
        msg['From'] = f"{EmailConfig.MAIL_FROM_NAME} <{EmailConfig.SMTP_USER}>"
        msg['To'] = to_email
        
        # Attach text and HTML parts
        if text_body:
            part1 = MIMEText(text_body, 'plain')
            msg.attach(part1)
        
        part2 = MIMEText(html_body, 'html')
        msg.attach(part2)
        
        # Send email
        with smtplib.SMTP(EmailConfig.SMTP_HOST, EmailConfig.SMTP_PORT) as server:
            server.starttls()
            server.login(EmailConfig.SMTP_USER, EmailConfig.SMTP_PASS)
            server.send_message(msg)
        
        logger.info(f"✅ Email sent successfully to {to_email}")
        return True
        
    except Exception as e:
        logger.error(f"❌ Failed to send email to {to_email}: {str(e)}")
        return False


def send_email_async(to_email: str, subject: str, html_body: str, 
                    text_body: Optional[str] = None):
    """
    Send email asynchronously using threading.
    
    This prevents blocking the main request while email is being sent.
    """
    thread = threading.Thread(
        target=send_email_sync,
        args=(to_email, subject, html_body, text_body),
        daemon=True
    )
    thread.start()
    logger.info(f"📧 Email queued for async sending to {to_email}")


def send_shortlist_email(candidate_email: str, candidate_name: str, 
                        job_title: str, match_score: float, 
                        strengths: str, next_steps: str = None, recruiter_name: str = "Recruitment Team"):
    """
    Send shortlist notification email.
    
    Args:
        candidate_email: Candidate's email address
        candidate_name: Candidate's name
        job_title: Job title
        match_score: Match score percentage (0-100)
        strengths: Summary of candidate's strengths
        next_steps: Next steps in the hiring process
    """
    if next_steps is None:
        next_steps = "Our recruitment team will contact you within 2-3 business days with details about the next round of interviews."
    
    subject = f"🎉 Congratulations! You're Shortlisted for {job_title}"
    html_body = get_shortlist_email_html(
        candidate_name, job_title, match_score, strengths, next_steps, recruiter_name
    )
    
    # Plain text fallback
    text_body = f"""
Hi {candidate_name},

Congratulations! You've been shortlisted for the {job_title} position!

Your Match Score: {match_score:.1f}%

Your Key Strengths:
{strengths}

Next Steps:
{next_steps}

We're looking forward to the next stage of the hiring process with you.

Best regards,
The CareerSmart Recruitment Team
"""
    
    send_email_async(candidate_email, subject, html_body, text_body)


def send_rejection_email(candidate_email: str, candidate_name: str, 
                        job_title: str, match_score: float, 
                        feedback: str, missing_skills: str, recruiter_name: str = "Recruitment Team"):
    """
    Send rejection email with constructive feedback.
    
    Args:
        candidate_email: Candidate's email address
        candidate_name: Candidate's name
        job_title: Job title
        match_score: Match score percentage (0-100)
        feedback: AI-generated feedback
        missing_skills: Comma-separated list of missing skills
    """
    subject = f"Application Update: {job_title} Position"
    html_body = get_rejection_email_html(
        candidate_name, job_title, match_score, feedback, missing_skills, recruiter_name
    )
    
    # Plain text fallback
    text_body = f"""
Hi {candidate_name},

Thank you for applying to the {job_title} position. We appreciate your interest and the time you invested in your application.

After careful review, we are unable to move forward at this time.

Your Match Score: {match_score:.1f}%

AI-Generated Feedback:
{feedback}

Missing Skills/Keywords:
{missing_skills}

We encourage you to continue building these skills and apply for future opportunities.

Best wishes for your career journey,
The CareerSmart Recruitment Team
"""
    
    send_email_async(candidate_email, subject, html_body, text_body)


def get_acknowledgment_email_html(candidate_name: str, job_title: str) -> str:
    """Generate HTML template for application acknowledgment."""
    return f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <style>
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            line-height: 1.6;
            color: #333;
            max-width: 600px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f4f4f4;
        }}
        .container {{
            background: white;
            border-radius: 10px;
            padding: 30px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }}
        .header {{
            background: linear-gradient(135deg, #1e3a8a 0%, #3b82f6 100%);
            color: white;
            padding: 30px;
            border-radius: 10px 10px 0 0;
            margin: -30px -30px 30px -30px;
            text-align: center;
        }}
        .header h1 {{
            margin: 0;
            font-size: 24px;
        }}
        .content {{
            padding: 20px 0;
        }}
        .footer {{
            margin-top: 30px;
            padding-top: 20px;
            border-top: 1px solid #eee;
            text-align: center;
            color: #666;
            font-size: 14px;
        }}
        .brand {{
            font-weight: 600;
            color: #1e3a8a;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>Application Received!</h1>
        </div>
        <div class="content">
            <p>Hi <strong>{candidate_name}</strong>,</p>
            <p>We've successfully received your application for the <strong>{job_title}</strong> position.</p>
            <p>Our AI is currently analyzing your resume to find the best match. You can check your application status and feedback anytime on your dashboard.</p>
            <p>Thank you for choosing CareerSmart!</p>
            <p style="margin-top: 30px;">Best regards,<br>The CareerSmart Team</p>
        </div>
        <div class="footer">
            <span class="brand">CareerSmart</span> - AI-Powered Resume Intelligence<br>
            © {datetime.now().year} CareerSmart. All rights reserved.
        </div>
    </div>
</body>
</html>
"""


def send_acknowledgment_email(candidate_email: str, candidate_name: str, job_title: str):
    """Send application acknowledgment email."""
    subject = f"Application Received: {job_title}"
    html_body = get_acknowledgment_email_html(candidate_name, job_title)
    
    text_body = f"""
Hi {candidate_name},

We've successfully received your application for the {job_title} position.
Our AI is currently analyzing your resume. You can check your dashboard for updates.

Best regards,
The CareerSmart Team
"""
    send_email_async(candidate_email, subject, html_body, text_body)


def get_password_reset_email_html(name: str, reset_link: str) -> str:
    """Generate HTML template for password reset email."""
    return f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <style>
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            line-height: 1.6;
            color: #333;
            max-width: 600px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f4f4f4;
        }}
        .container {{
            background: white;
            border-radius: 10px;
            padding: 30px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }}
        .header {{
            background: linear-gradient(135deg, #4f46e5 0%, #7c3aed 100%);
            color: white;
            padding: 30px;
            border-radius: 10px 10px 0 0;
            margin: -30px -30px 30px -30px;
            text-align: center;
        }}
        .header h1 {{
            margin: 0;
            font-size: 24px;
        }}
        .content {{
            padding: 20px 0;
            text-align: center;
        }}
        .btn {{
            display: inline-block;
            padding: 12px 24px;
            background-color: #4f46e5;
            color: white !important;
            text-decoration: none;
            border-radius: 6px;
            font-weight: 600;
            margin: 20px 0;
        }}
        .footer {{
            margin-top: 30px;
            padding-top: 20px;
            border-top: 1px solid #eee;
            text-align: center;
            color: #666;
            font-size: 14px;
        }}
        .brand {{
            font-weight: 600;
            color: #4f46e5;
        }}
        .expiry {{
            font-size: 12px;
            color: #999;
            margin-top: 10px;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>Password Reset Request</h1>
        </div>
        <div class="content">
            <p>Hi <strong>{name}</strong>,</p>
            <p>We received a request to reset your CareerSmart password. Click the button below to choose a new one:</p>
            <a href="{reset_link}" class="btn">Reset My Password</a>
            <p>If you didn't request this, you can safely ignore this email.</p>
            <p class="expiry">This link will expire in 1 hour.</p>
        </div>
        <div class="footer">
            <span class="brand">CareerSmart</span> - AI-Powered Resume Intelligence<br>
            © {datetime.now().year} CareerSmart. All rights reserved.
        </div>
    </div>
</body>
</html>
"""


def send_password_reset_email(email: str, name: str, reset_link: str):
    """Send password reset email."""
    subject = "Reset Your CareerSmart Password"
    html_body = get_password_reset_email_html(name, reset_link)
    
    text_body = f"""
Hi {name},

We received a request to reset your CareerSmart password. 
You can reset it using the following link (valid for 1 hour):

{reset_link}

If you didn't request this, you can safely ignore this email.

Best regards,
The CareerSmart Team
"""
    send_email_async(email, subject, html_body, text_body)
