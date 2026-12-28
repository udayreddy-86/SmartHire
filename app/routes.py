import os
from werkzeug.utils import secure_filename
from flask import Blueprint, render_template, request, redirect, url_for, flash, send_from_directory, current_app, session
from werkzeug.security import generate_password_hash, check_password_hash

from flask_login import login_user, logout_user, login_required, current_user
from app.models import User, Job, Application
from app import db
from sqlalchemy.exc import IntegrityError


main = Blueprint("main", __name__)
ALLOWED_EXTENSIONS = {"pdf"}


def allowed_file(file):
    if not file or not file.filename:
        return False

    if "." not in file.filename:
        return False

    extension = file.filename.rsplit(".", 1)[1].lower()

    if extension != "pdf":
        return False

    # Check actual PDF file signature
    file.seek(0)
    file_signature = file.read(5)
    file.seek(0)

    return file_signature == b"%PDF-"


def is_valid_email(email):
    """Perform basic server-side email format validation."""
    if not email or len(email) > 120 or any(char.isspace() for char in email):
        return False
    local, separator, domain = email.partition("@")
    return bool(
        separator
        and local
        and domain
        and "." in domain
        and not domain.startswith(".")
        and not domain.endswith(".")
        and email.count("@") == 1
    )


def validate_job_form(form):
    """Return validated job fields and an error message, if any."""
    fields = {
        "title": form.get("title", "").strip(),
        "company": form.get("company", "").strip(),
        "location": form.get("location", "").strip(),
        "job_type": form.get("job_type", "").strip(),
        "salary": form.get("salary", "").strip(),
        "description": form.get("description", "").strip(),
        "requirements": form.get("requirements", "").strip(),
    }

    required = ("title", "company", "location", "job_type", "description")
    if any(not fields[key] for key in required):
        return None, "Please complete all required fields."

    limits = {
        "title": 150,
        "company": 150,
        "location": 100,
        "job_type": 50,
        "salary": 100,
        "description": 10000,
        "requirements": 10000,
    }
    for key, limit in limits.items():
        if len(fields[key]) > limit:
            label = key.replace("_", " ").capitalize()
            return None, f"{label} cannot exceed {limit} characters."

    return fields, None

@main.route("/")
def home():
    return render_template("index.html")


@main.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")
        role = request.form.get("role", "").strip()

        if not all([name, email, password, confirm_password, role]):
            flash("Please fill in all fields.", "error")
            return redirect(url_for("main.register"))

        if len(name) < 2 or len(name) > 100:
            flash("Name must be between 2 and 100 characters.", "error")
            return redirect(url_for("main.register"))

        if not all(char.isalpha() or char in " '-." for char in name):
            flash("Name can contain only letters, spaces, apostrophes, hyphens and periods.", "error")
            return redirect(url_for("main.register"))

        if not is_valid_email(email):
            flash("Please enter a valid email address.", "error")
            return redirect(url_for("main.register"))

        if len(password) < 8 or len(password) > 128:
            flash("Password must be between 8 and 128 characters.", "error")
            return redirect(url_for("main.register"))

        if password != confirm_password:
            flash("Passwords do not match.", "error")
            return redirect(url_for("main.register"))

        if role not in {"candidate", "recruiter"}:
            flash("Invalid account type.", "error")
            return redirect(url_for("main.register"))

        if User.query.filter_by(email=email).first():
            flash("Email already registered.", "error")
            return redirect(url_for("main.register"))

        new_user = User(
            name=name,
            email=email,
            password=generate_password_hash(password),
            role=role
        )

        try:
            db.session.add(new_user)
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            flash("Email already registered.", "error")
            return redirect(url_for("main.register"))

        flash("Registration successful! Please log in.", "success")
        return redirect(url_for("main.login"))

    return render_template("register.html")


@main.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not email or not password:
            flash("Please enter email and password.", "error")
            return render_template("login.html")

        if len(email) > 120 or len(password) > 128 or not is_valid_email(email):
            flash("Invalid email or password.", "error")
            return render_template("login.html")

        user = User.query.filter_by(email=email).first()

        if user and check_password_hash(user.password, password):
            login_user(user, remember=False, fresh=True)
            session.permanent = True
            return redirect(url_for("main.dashboard"))

        flash("Invalid email or password.", "error")

    return render_template("login.html")


@main.route("/dashboard")
@login_required
def dashboard():

    if current_user.role == "candidate":
        return render_template(
            "candidate_dashboard.html",
            user=current_user
        )

    elif current_user.role == "recruiter":

        # Total jobs posted by this recruiter
        total_jobs = Job.query.filter_by(
            recruiter_id=current_user.id
        ).count()
        
        # Total active jobs
        active_jobs = Job.query.filter_by(
            recruiter_id=current_user.id,
            is_active=True
        ).count()

        # Total inactive jobs
        inactive_jobs = Job.query.filter_by(
            recruiter_id=current_user.id,
            is_active=False
        ).count()
        # Total applicants for this recruiter's jobs
        total_applicants = (
            db.session.query(Application)
            .join(Job, Application.job_id == Job.id)
            .filter(Job.recruiter_id == current_user.id)
            .count()
        )

        # Total shortlisted candidates
        shortlisted_candidates = (
            db.session.query(Application)
            .join(Job, Application.job_id == Job.id)
            .filter(
                Job.recruiter_id == current_user.id,
                Application.status == "Shortlisted"
            )
            .count()
        )

        return render_template(
            "recruiter_dashboard.html",
            user=current_user,
            total_jobs=total_jobs,
            active_jobs=active_jobs,
            inactive_jobs=inactive_jobs,
            total_applicants=total_applicants,
            shortlisted_candidates=shortlisted_candidates
        )

    return "Invalid user role", 403


@main.route("/logout", methods=["POST"])
@login_required
def logout():

    logout_user()

    flash("You have logged out successfully.", "success")

    return redirect(url_for("main.login"))
# Post a new job

@main.route("/post-job", methods=["GET", "POST"])
@login_required
def post_job():
    if current_user.role != "recruiter":
        return "Access denied", 403

    if request.method == "POST":
        fields, error = validate_job_form(request.form)
        if error:
            flash(error, "error")
            return redirect(url_for("main.post_job"))

        job = Job(
            **fields,
            recruiter_id=current_user.id
        )
        db.session.add(job)
        db.session.commit()

        flash("Job posted successfully!", "success")
        return redirect(url_for("main.manage_jobs"))

    return render_template("post_job.html")


# View all available jobs

@main.route("/jobs")
@login_required
def jobs():

    search = request.args.get("search", "").strip()
    company = request.args.get("company", "").strip()
    location = request.args.get("location", "").strip()
    job_type = request.args.get("job_type", "").strip()

    query = Job.query.filter_by(is_active=True)

    # Search by job title
    if search:
        query = query.filter(
            Job.title.ilike(f"%{search}%")
        )

    # Filter by company
    if company:
        query = query.filter(
            Job.company.ilike(f"%{company}%")
        )

    # Filter by location
    if location:
        query = query.filter(
            Job.location.ilike(f"%{location}%")
        )

    # Filter by job type
    if job_type:
        query = query.filter(
            Job.job_type == job_type
        )

    all_jobs = query.order_by(
        Job.created_at.desc()
    ).all()

    return render_template(
        "jobs.html",
        jobs=all_jobs,
        search=search,
        company=company,
        location=location,
        job_type=job_type
    )

# Recruiter job management

@main.route("/manage-jobs")
@login_required
def manage_jobs():

    if current_user.role != "recruiter":
        return "Access denied", 403

    recruiter_jobs = Job.query.filter_by(
        recruiter_id=current_user.id
    ).order_by(Job.created_at.desc()).all()

    return render_template(
        "manage_jobs.html",
        jobs=recruiter_jobs
    )
@main.route("/edit-job/<int:job_id>", methods=["GET", "POST"])
@login_required
def edit_job(job_id):
    if current_user.role != "recruiter":
        return "Access denied", 403

    job = Job.query.filter_by(
        id=job_id,
        recruiter_id=current_user.id
    ).first_or_404()

    if request.method == "POST":
        fields, error = validate_job_form(request.form)
        if error:
            flash(error, "error")
            return redirect(url_for("main.edit_job", job_id=job.id))

        for key, value in fields.items():
            setattr(job, key, value)

        db.session.commit()
        flash("Job updated successfully!", "success")
        return redirect(url_for("main.manage_jobs"))

    return render_template("edit_job.html", job=job)


@main.route("/delete-job/<int:job_id>", methods=["POST"])
@login_required
def delete_job(job_id):

    if current_user.role != "recruiter":
        return "Access denied", 403

    job = Job.query.filter_by(
        id=job_id,
        recruiter_id=current_user.id
    ).first_or_404()

    # Delete applications associated with this job
    Application.query.filter_by(job_id=job.id).delete()

    # Delete the job
    db.session.delete(job)
    db.session.commit()

    flash("Job deleted successfully!", "success")

    return redirect(url_for("main.manage_jobs"))
@main.route("/toggle-job/<int:job_id>", methods=["POST"])
@login_required
def toggle_job(job_id):

    if current_user.role != "recruiter":
        return "Access denied", 403

    job = Job.query.filter_by(
        id=job_id,
        recruiter_id=current_user.id
    ).first_or_404()

    # Change job status
    job.is_active = not job.is_active

    db.session.commit()

    if job.is_active:
        flash("Job activated successfully!", "success")
    else:
        flash("Job deactivated successfully!", "success")

    return redirect(url_for("main.manage_jobs"))
@main.route("/apply/<int:job_id>", methods=["POST"])
@login_required
def apply_job(job_id):

    if current_user.role != "candidate":
        return "Only candidates can apply for jobs.", 403

    job = db.session.get(Job, job_id)

    if job is None:
        return "Job not found.", 404
    if not job.is_active:
        flash("This job is currently inactive and not accepting applications.", "error")
        return redirect(url_for("main.jobs"))
    

    existing_application = Application.query.filter_by(
        candidate_id=current_user.id,
        job_id=job.id
    ).first()

    if existing_application:
        flash("You have already applied for this job.", "error")
        return redirect(url_for("main.jobs"))

    application = Application(
        candidate_id=current_user.id,
        job_id=job.id
    )

    db.session.add(application)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        flash("You have already applied for this job.", "error")
        return redirect(url_for("main.jobs"))

    flash("Application submitted successfully!", "success")

    return redirect(url_for("main.my_applications"))
@main.route("/my-applications")
@login_required
def my_applications():

    if current_user.role != "candidate":
        return "Access denied.", 403

    applications = Application.query.filter_by(
        candidate_id=current_user.id
    ).order_by(Application.applied_at.desc()).all()

    application_details = []

    for application in applications:
        job = db.session.get(Job, application.job_id)

        application_details.append({
            "application": application,
            "job": job
        })

    return render_template(
        "my_applications.html",
        applications=application_details
    )
@main.route("/job-applicants/<int:job_id>")
@login_required
def job_applicants(job_id):

    if current_user.role != "recruiter":
        return "Access denied", 403

    job = db.session.get(Job, job_id)

    if job is None:
        return "Job not found", 404

    if job.recruiter_id != current_user.id:
        return "Access denied", 403

    applicants = (
        db.session.query(Application, User)
        .join(User, Application.candidate_id == User.id)
        .filter(Application.job_id == job_id)
        .all()
    )

    return render_template(
        "job_applicants.html",
        job=job,
        applicants=applicants
    )
@main.route("/update-application/<int:application_id>/<status>", methods=["POST"])
@login_required
def update_application(application_id, status):

    if current_user.role != "recruiter":
        return "Access denied", 403

    allowed_statuses = ["Shortlisted", "Rejected", "Selected"]

    if status not in allowed_statuses:
        return "Invalid status", 400

    application = db.session.get(Application, application_id)

    if application is None:
        return "Application not found", 404

    job = db.session.get(Job, application.job_id)

    if job is None or job.recruiter_id != current_user.id:
        return "Access denied", 403

    application.status = status

    db.session.commit()

    flash(f"Application status updated to {status}.", "success")

    return redirect(url_for(
        "main.job_applicants",
        job_id=job.id
    ))
# Candidate Profile Management

# Candidate Profile Management

@main.route("/profile", methods=["GET", "POST"])
@login_required
def profile():

    if current_user.role != "candidate":
        return "Access denied", 403

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()

        if not name or not email:
            flash("Name and email are required.", "error")
            return redirect(url_for("main.profile"))

        if len(name) < 2 or len(name) > 100:
            flash("Name must be between 2 and 100 characters.", "error")
            return redirect(url_for("main.profile"))

        if not all(char.isalpha() or char in " '-." for char in name):
            flash("Please enter a valid name.", "error")
            return redirect(url_for("main.profile"))

        if not is_valid_email(email):
            flash("Please enter a valid email address.", "error")
            return redirect(url_for("main.profile"))

        phone = request.form.get("phone", "").strip()
        location = request.form.get("location", "").strip()
        skills = request.form.get("skills", "").strip()
        bio = request.form.get("bio", "").strip()

        if len(phone) > 20 or len(location) > 150:
            flash("Phone or location exceeds the allowed length.", "error")
            return redirect(url_for("main.profile"))

        if len(skills) > 5000 or len(bio) > 5000:
            flash("Skills and bio must each be 5,000 characters or fewer.", "error")
            return redirect(url_for("main.profile"))

        existing_user = User.query.filter(
            User.email == email,
            User.id != current_user.id
        ).first()

        if existing_user:
            flash("This email is already registered.", "error")
            return redirect(url_for("main.profile"))

        # Handle resume upload
        resume_file = request.files.get("resume")
        old_resume = current_user.resume
        new_resume = None

        if resume_file and resume_file.filename:

            if not allowed_file(resume_file):
                flash("Only PDF files are allowed.", "error")
                return redirect(url_for("main.profile"))

            filename = secure_filename(
                f"user_{current_user.id}_{resume_file.filename}"
            )

            upload_folder = current_app.config["UPLOAD_FOLDER"]
            os.makedirs(upload_folder, exist_ok=True)

            resume_file.save(os.path.join(upload_folder, filename))
            new_resume = filename

        # Update profile details
        current_user.name = name
        current_user.email = email
        current_user.phone = phone
        current_user.location = location
        current_user.skills = skills
        current_user.bio = bio

        if new_resume:
            current_user.resume = new_resume

        db.session.commit()

        # Remove previous resume after successful replacement
        if new_resume and old_resume:
            old_path = os.path.join(
                current_app.config["UPLOAD_FOLDER"],
                old_resume
            )

            if os.path.exists(old_path):
                os.remove(old_path)

        flash("Profile updated successfully!", "success")

        return redirect(url_for("main.profile"))

    completed_fields = [
        current_user.name,
        current_user.email,
        current_user.phone,
        current_user.location,
        current_user.skills,
        current_user.bio,
        current_user.resume
    ]

    filled_fields = sum(
        1 for field in completed_fields if field and field.strip()
    )

    profile_completion = int(
        (filled_fields / len(completed_fields)) * 100
    )

    return render_template(
        "profile.html",
        user=current_user,
        profile_completion=profile_completion
    )
# Candidate Resume Download

@main.route("/download-resume")
@login_required
def download_resume():

    if current_user.role != "candidate":
        return "Access denied", 403

    if not current_user.resume:
        flash("No resume uploaded yet.", "error")
        return redirect(url_for("main.profile"))

    return send_from_directory(
        current_app.config["UPLOAD_FOLDER"],
        current_user.resume,
        as_attachment=True
    )
# Recruiter Resume Download

@main.route("/recruiter/download-resume/<int:application_id>")
@login_required
def recruiter_download_resume(application_id):

    if current_user.role != "recruiter":
        return "Access denied", 403

    application = db.session.get(Application, application_id)

    if application is None:
        return "Application not found", 404

    job = db.session.get(Job, application.job_id)

    if job is None or job.recruiter_id != current_user.id:
        return "Access denied", 403

    candidate = db.session.get(User, application.candidate_id)

    if not candidate or not candidate.resume:
        flash("Candidate has not uploaded a resume.", "error")
        return redirect(
            url_for("main.job_applicants", job_id=job.id)
        )

    return send_from_directory(
        current_app.config["UPLOAD_FOLDER"],
        candidate.resume,
        as_attachment=True
    )