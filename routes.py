"""
Flask routes for CareerSmart application.
"""
from flask import render_template, request, redirect, url_for, session, flash, send_from_directory
from werkzeug.utils import secure_filename
from datetime import datetime, timedelta
import os

# Import from local modules
from models import (
    get_user_by_email, create_user, verify_password, get_user_by_id,
    create_job, get_job_by_id, get_jobs_by_recruiter, get_all_jobs,
    update_job, delete_job,
    create_application, get_applications_by_job, get_applications_by_student,
    check_existing_application, update_application_analysis, update_application_status,
    mark_email_sent, get_application_count_by_recruiter, get_application_by_id,
    save_contact_message,
    allowed_file
)
from email_service import send_shortlist_email, send_rejection_email


def login_required(role=None):
    """Decorator to require login and optionally specific role."""
    def decorator(fn):
        def wrapper(*args, **kwargs):
            if "user_id" not in session:
                if request.endpoint and request.endpoint not in ["login", "signup", "index"]:
                    flash("Session expired. Please log in again.", "error")
                return redirect(url_for("login"))
            if role and session.get("role") != role:
                return redirect(url_for("index"))
            return fn(*args, **kwargs)
        wrapper.__name__ = fn.__name__
        return wrapper
    return decorator


def register_routes(app, nlp_module):
    """
    Register all Flask routes.
    
    Args:
        app: Flask application instance
        nlp_module: Module containing NLP functions (from app.py)
    """
    
    # ==================== Public Routes ====================
    
    @app.route("/")
    def index():
        return render_template("index.html")
    
    
    @app.route("/contact-submit", methods=["POST"])
    def contact_submit():
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        message = request.form.get("message", "").strip()
        
        if not name or not email or not message:
            flash("Please fill all contact fields.", "error")
            return redirect(url_for("index"))
            
        if save_contact_message(name, email, message):
            flash("Thank you! Your message has been sent.", "success")
        else:
            flash("Something went wrong. Please try again later.", "error")
            
        return redirect(url_for("index"))
    
    
    @app.route("/signup", methods=["GET", "POST"])
    def signup():
        if request.method == "GET":
            session.clear()
        
        if request.method == "POST":
            name = request.form.get("name", "").strip()
            email = request.form.get("email", "").strip().lower()
            password = request.form.get("password", "")
            role = request.form.get("role")
            company_name = request.form.get("company_name", "").strip() if role == "recruiter" else None
            designation = request.form.get("designation", "").strip() if role == "recruiter" else None

            if not name or not email or not password or role not in {"recruiter", "student"}:
                flash("Please fill all fields.", "error")
                return redirect(url_for("signup"))
            
            if role == "recruiter" and (not company_name or not designation):
                flash("Recruiters must provide company and designation.", "error")
                return redirect(url_for("signup"))

            user_id = create_user(name, email, password, role, company_name, designation)
            if user_id is None:
                flash("Email already exists.", "error")
                return redirect(url_for("signup"))
    
            flash("Account created. Please log in.", "success")
            return redirect(url_for("login"))
    
        return render_template("auth_signup.html")
    
    
    @app.route("/login", methods=["GET", "POST"])
    def login():
        if request.method == "GET":
            session.clear()
            
        if request.method == "POST":
            email = request.form.get("email", "").strip().lower()
            password = request.form.get("password", "")
            
            user = get_user_by_email(email)
            
            if not user:
                app.logger.info(f"Login attempt failed: unknown email={email}")
                flash("Invalid credentials.", "error")
                return redirect(url_for("login"))
            
            app.logger.info(f"Login attempt for email={email}, role={user['role']}")
            
            if verify_password(user, password):
                app.logger.info(f"Login success for user_id={user['id']} email={email}")
                session["user_id"] = user["id"]
                session["role"] = user["role"]
                session["name"] = user["name"]
                session.permanent = True
                
                if user["role"] == "recruiter":
                    return redirect(url_for("recruiter_dashboard"))
                return redirect(url_for("student_dashboard"))
            
            app.logger.info(f"Login failed for email={email}: invalid credentials")
            flash("Invalid credentials.", "error")
            return redirect(url_for("login"))
        
        return render_template("auth_login.html")
    
    
    @app.route("/logout")
    def logout():
        session.clear()
        flash("You have been logged out.", "info")
        return redirect(url_for("index"))
    
    
    @app.route("/forgot-password", methods=["GET", "POST"])
    def forgot_password():
        if request.method == "POST":
            email = request.form.get("email", "").strip().lower()
            user = get_user_by_email(email)
            
            if user:
                import secrets
                token = secrets.token_urlsafe(32)
                expiry = datetime.utcnow() + timedelta(hours=1)
                
                from models import set_user_reset_token
                if set_user_reset_token(email, token, expiry):
                    reset_link = url_for("reset_password", token=token, _external=True)
                    from email_service import send_password_reset_email
                    send_password_reset_email(email, user["name"], reset_link)
            
            # Always show success message for security to prevent email enumeration
            flash("If an account exists with that email, you will receive a password reset link.", "info")
            return redirect(url_for("login"))
            
        return render_template("auth_forgot_password.html")
    
    
    @app.route("/reset-password/<token>", methods=["GET", "POST"])
    def reset_password(token):
        from models import get_user_by_reset_token, reset_user_password
        user = get_user_by_reset_token(token)
        
        if not user:
            flash("Invalid or expired reset link.", "error")
            return redirect(url_for("forgot_password"))
            
        if request.method == "POST":
            password = request.form.get("password", "")
            confirm_password = request.form.get("confirm_password", "")
            
            if not password or password != confirm_password:
                flash("Passwords do not match.", "error")
                return render_template("auth_reset_password.html", token=token)
                
            if reset_user_password(user["id"], password):
                flash("Your password has been reset. Please log in.", "success")
                return redirect(url_for("login"))
            else:
                flash("Failed to reset password. Please try again.", "error")
                
        return render_template("auth_reset_password.html", token=token)
    
    
    
    
    # ==================== Recruiter Routes ====================
    
    @app.route("/recruiter")
    @login_required(role="recruiter")
    def recruiter_dashboard():
        jobs = get_jobs_by_recruiter(session["user_id"])
        total_apps = get_application_count_by_recruiter(session["user_id"])
        return render_template("recruiter_dashboard.html", jobs=jobs, total_apps=total_apps)
    
    
    @app.route("/recruiter/jobs/new", methods=["GET", "POST"])
    @login_required(role="recruiter")
    def recruiter_new_job():
        if request.method == "POST":
            title = request.form.get("title", "").strip()
            description = request.form.get("description", "").strip()
            skills = request.form.get("skills", "").strip()
            education = request.form.get("education", "").strip()
            experience = request.form.get("experience", "").strip()
            certifications = request.form.get("certifications", "").strip()
    
            if not title or not description or not skills or not education or not experience:
                flash("Please fill all required fields.", "error")
                return redirect(url_for("recruiter_new_job"))
    
            create_job(session["user_id"], title, description, skills, education, experience, certifications)
            flash("Job posted successfully.", "success")
            return redirect(url_for("recruiter_dashboard"))
    
        return render_template("recruiter_new_job.html")
    
    
    @app.route("/recruiter/jobs/<int:job_id>/edit", methods=["GET", "POST"])
    @login_required(role="recruiter")
    def recruiter_edit_job(job_id):
        job = get_job_by_id(job_id)
        if not job or job["recruiter_id"] != session["user_id"]:
            flash("Job not found.", "error")
            return redirect(url_for("recruiter_dashboard"))
            
        if request.method == "POST":
            title = request.form.get("title", "").strip()
            description = request.form.get("description", "").strip()
            skills = request.form.get("skills", "").strip()
            education = request.form.get("education", "").strip()
            experience = request.form.get("experience", "").strip()
            certifications = request.form.get("certifications", "").strip()
    
            if not title or not description or not skills or not education or not experience:
                flash("Please fill all required fields.", "error")
                return redirect(url_for("recruiter_edit_job", job_id=job_id))
    
            success = update_job(job_id, session["user_id"], title, description, skills, 
                                education, experience, certifications)
            if success:
                flash("Job updated successfully.", "success")
            else:
                flash("Failed to update job.", "error")
            return redirect(url_for("recruiter_dashboard"))
    
        return render_template("recruiter_edit_job.html", job=job)
    
    
    @app.route("/recruiter/jobs/<int:job_id>/delete", methods=["POST"])
    @login_required(role="recruiter")
    def recruiter_delete_job(job_id):
        success = delete_job(job_id, session["user_id"])
        if success:
            flash("Job deleted successfully.", "success")
        else:
            flash("Failed to delete job.", "error")
        return redirect(url_for("recruiter_dashboard"))
    
    
    @app.route("/recruiter/jobs/<int:job_id>")
    @login_required(role="recruiter")
    def recruiter_job_detail(job_id):
        job = get_job_by_id(job_id)
        if not job or job["recruiter_id"] != session["user_id"]:
            flash("Job not found.", "error")
            return redirect(url_for("recruiter_dashboard"))
    
        applicants = get_applications_by_job(job_id)
        
        shortlist_template = (
            "Hi {{name}},\\n\\n"
            "Congratulations! You have been shortlisted for {{job}}. We will contact you soon.\\n\\n"
            "CareerSmart"
        )
        reject_template = (
            "Hi {{name}},\\n\\n"
            "Thank you for applying to {{job}}. Feedback: {{feedback}}\\n\\n"
            "CareerSmart"
        )
        
        return render_template(
            "recruiter_job_detail.html",
            job=job,
            applicants=applicants,
            shortlist_template=shortlist_template,
            reject_template=reject_template,
        )
    
    
    @app.route("/recruiter/jobs/<int:job_id>/analyze")
    @login_required(role="recruiter")
    def recruiter_analyze(job_id):
        job = get_job_by_id(job_id)
        if not job or job["recruiter_id"] != session["user_id"]:
            flash("Job not found.", "error")
            return redirect(url_for("recruiter_dashboard"))
    
        job_text = nlp_module.build_job_corpus(job)
        skill_list = [s.strip() for s in job["skills"].split(",") if s.strip()]
    
        applications = get_applications_by_job(job_id)
    
        for app_row in applications:
            resume_path = os.path.join(app.config["UPLOAD_FOLDER"], app_row["resume_filename"])
            
            if not os.path.exists(resume_path):
                app.logger.warning(f"Resume file not found: {resume_path}")
                update_application_analysis(
                    app_row["id"], 0.0, ", ".join(skill_list), "Resume file not found."
                )
                continue
            
            resume_text = nlp_module.extract_file_text(resume_path, app_row["resume_filename"])
            
            if not resume_text.strip():
                app.logger.warning(f"No text extracted from {app_row['resume_filename']}")
                update_application_analysis(
                    app_row["id"], 0.0, ", ".join(skill_list), "Could not extract text from resume."
                )
                continue
            
            found, missing = nlp_module.extract_skills_from_text(resume_text, skill_list)
            score = nlp_module.compute_match(job_text, resume_text, skill_list, found)
            match_percent = round(score * 100, 2)
            feedback = nlp_module.generate_ai_feedback(job, resume_text, match_percent, found, missing)
    
            update_application_analysis(
                app_row["id"], match_percent, ", ".join(missing), feedback
            )
    
        flash("Resume analysis complete. Rankings updated.", "success")
        return redirect(url_for("recruiter_job_detail", job_id=job_id))
    
    
    @app.route("/recruiter/jobs/<int:job_id>/shortlist", methods=["POST"])
    @login_required(role="recruiter")
    def recruiter_shortlist(job_id):
        """Auto-shortlist top N candidates and send emails."""
        top_n = int(request.form.get("top_n", "10"))
        
        job = get_job_by_id(job_id)
        if not job or job["recruiter_id"] != session["user_id"]:
            flash("Job not found.", "error")
            return redirect(url_for("recruiter_dashboard"))
    
        applicants = get_applications_by_job(job_id)
        shortlisted = applicants[:top_n]
        rejected = applicants[top_n:]
        
        # Get recruiter name for email signature
        recruiter = get_user_by_id(session["user_id"])
        recruiter_name = recruiter["name"] if recruiter else "Recruitment Team"
    
        # Shortlist top candidates
        for app_row in shortlisted:
            should_send, _ = update_application_status(app_row["id"], "Shortlisted")
            
            if should_send:
                send_shortlist_email(
                    candidate_email=app_row["email"],
                    candidate_name=app_row["name"],
                    job_title=job["title"],
                    match_score=app_row["match_score"] or 0.0,
                    strengths=app_row["feedback"] or "Your profile matched our requirements well.",
                    next_steps="Our recruitment team will contact you within 2-3 business days.",
                    recruiter_name=recruiter_name
                )
                mark_email_sent(app_row["id"], "Shortlisted")
    
        # Reject remaining candidates
        for app_row in rejected:
            should_send, _ = update_application_status(app_row["id"], "Not Shortlisted")
            
            if should_send:
                send_rejection_email(
                    candidate_email=app_row["email"],
                    candidate_name=app_row["name"],
                    job_title=job["title"],
                    match_score=app_row["match_score"] or 0.0,
                    feedback=app_row["feedback"] or "Your profile did not match the current requirements.",
                    missing_skills=app_row["missing_skills"] or "Please review the job requirements.",
                    recruiter_name=recruiter_name
                )
                mark_email_sent(app_row["id"], "Not Shortlisted")
    
        flash(f"Shortlist updated. Emails sent to {len(shortlisted)} shortlisted and {len(rejected)} rejected candidates.", "success")
        return redirect(url_for("recruiter_job_detail", job_id=job_id))
    
    
    @app.route("/recruiter/application/<int:app_id>/update_status", methods=["POST"])
    @login_required(role="recruiter")
    def recruiter_update_status(app_id):
        """Update individual application status and send email."""
        new_status = request.form.get("status", "").strip()
        
        if new_status not in ["Shortlisted", "Rejected", "Not Shortlisted", "Under Review", "Applied"]:
            flash("Invalid status.", "error")
            return redirect(request.referrer or url_for("recruiter_dashboard"))
        
        # Get application details
        app_row = get_application_by_id(app_id)
        if not app_row:
            flash("Application not found.", "error")
            return redirect(url_for("recruiter_dashboard"))
        
        # Get job details
        job = get_job_by_id(app_row["job_id"])
        if not job or job["recruiter_id"] != session["user_id"]:
            flash("Unauthorized access.", "error")
            return redirect(url_for("recruiter_dashboard"))
        
        # Update status and check if email should be sent
        should_send, previous_status = update_application_status(app_id, new_status)
        
        # Send email if status changed to Shortlisted or Rejected
        if should_send:
            # Get student details
            student = get_user_by_id(app_row["student_id"])
            
            # Get recruiter name for email signature
            recruiter = get_user_by_id(session["user_id"])
            recruiter_name = recruiter["name"] if recruiter else "Recruitment Team"
            
            if new_status == "Shortlisted":
                send_shortlist_email(
                    candidate_email=student["email"],
                    candidate_name=student["name"],
                    job_title=job["title"],
                    match_score=app_row["match_score"] or 0.0,
                    strengths=app_row["feedback"] or "Your profile matched our requirements well.",
                    next_steps="Our recruitment team will contact you within 2-3 business days.",
                    recruiter_name=recruiter_name
                )
                mark_email_sent(app_id, new_status)
                flash(f"Status updated to {new_status}. Shortlist email sent to {student['name']}.", "success")
            
            elif new_status in ["Rejected", "Not Shortlisted"]:
                send_rejection_email(
                    candidate_email=student["email"],
                    candidate_name=student["name"],
                    job_title=job["title"],
                    match_score=app_row["match_score"] or 0.0,
                    feedback=app_row["feedback"] or "Your profile did not match the current requirements.",
                    missing_skills=app_row["missing_skills"] or "Please review the job requirements.",
                    recruiter_name=recruiter_name
                )
                mark_email_sent(app_id, new_status)
                flash(f"Status updated to {new_status}. Feedback email sent to {student['name']}.", "success")
        else:
            flash(f"Status updated to {new_status}. No email sent (status unchanged or already notified).", "info")
        
        return redirect(url_for("recruiter_job_detail", job_id=job["id"]))
    
    
    # ==================== Student Routes ====================
    
    @app.route("/student")
    @login_required(role="student")
    def student_dashboard():
        applications = get_applications_by_student(session["user_id"])
        return render_template("student_dashboard.html", applications=applications)
    
    
    @app.route("/student/jobs")
    @login_required(role="student")
    def student_jobs():
        jobs = get_all_jobs()
        return render_template("student_jobs.html", jobs=jobs)
    
    
    @app.route("/student/jobs/<int:job_id>", methods=["GET", "POST"])
    @login_required(role="student")
    def student_job_detail(job_id):
        job = get_job_by_id(job_id)
        if not job:
            flash("Job not found.", "error")
            return redirect(url_for("student_jobs"))
    
        existing = check_existing_application(job_id, session["user_id"])
    
        if request.method == "POST":
            if existing:
                flash("You already applied for this job.", "error")
                return redirect(url_for("student_job_detail", job_id=job_id))
    
            resume = request.files.get("resume")
            if not resume or resume.filename == "":
                flash("Please upload a resume (PDF, DOCX, or image).", "error")
                return redirect(url_for("student_job_detail", job_id=job_id))
    
            if not allowed_file(resume.filename):
                flash("Only PDF, DOCX, JPG, PNG files are allowed.", "error")
                return redirect(url_for("student_job_detail", job_id=job_id))
    
            filename = secure_filename(f"{session['user_id']}_{int(datetime.utcnow().timestamp())}_{resume.filename}")
            save_path = os.path.join(app.config["UPLOAD_FOLDER"], filename)
            resume.save(save_path)
    
            create_application(job_id, session["user_id"], filename)
            
            # Send automated acknowledgment email
            from email_service import send_acknowledgment_email
            student_email = session.get("email") # Wait, I don't have email in session? Let me check signup.
            # Actually, I'll get it from DB to be safe
            student = get_user_by_id(session["user_id"])
            if student:
                send_acknowledgment_email(student["email"], student["name"], job["title"])
                
            flash("Application submitted successfully. A confirmation email has been sent.", "success")
            return redirect(url_for("student_dashboard"))
    
        return render_template("student_job_detail.html", job=job, existing=existing)
    
    
    @app.route("/resume/<path:filename>")
    @login_required()
    def resume_download(filename):
        return send_from_directory(app.config["UPLOAD_FOLDER"], filename, as_attachment=True)
