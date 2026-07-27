"""
GlobalHire - a Deel-inspired global hiring platform.

Run with (from the project root):
    python backend/app.py

Then open http://127.0.0.1:5000/ in your browser.
Make sure you ran `python database/init_db.py` at least once before starting the app.
"""

import os
from datetime import datetime
from functools import wraps

import mysql.connector
from flask import (
    Flask, render_template, request, redirect, url_for,
    session, flash, jsonify, abort
)
from werkzeug.security import generate_password_hash, check_password_hash

from config import Config
import db

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(BASE_DIR)
FRONTEND_DIR = os.path.join(ROOT_DIR, "frontend")

app = Flask(
    __name__,
    template_folder=os.path.join(FRONTEND_DIR, "templates"),
    static_folder=os.path.join(FRONTEND_DIR, "static"),
)
app.config.from_object(Config)

JOB_TYPES = ["Full-time", "Part-time", "Contract", "Remote", "Internship"]


# --------------------------------------------------------------------------
# Helpers & decorators
# --------------------------------------------------------------------------

@app.context_processor
def inject_globals():
    return {
        "current_year": datetime.now().year,
        "current_user": get_current_user(),
    }


def get_current_user():
    if "user_id" not in session:
        return None
    return {
        "id": session.get("user_id"),
        "full_name": session.get("full_name"),
        "email": session.get("email"),
        "role": session.get("role"),
    }


def account_home():
    """Where logged-in users land after auth (admin → dashboard, others → profile)."""
    if session.get("role") == "admin":
        return url_for("admin_dashboard")
    return url_for("profile")


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in to continue.", "error")
            return redirect(url_for("login", next=request.path))
        return view(*args, **kwargs)
    return wrapped


def admin_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in to continue.", "error")
            return redirect(url_for("login", next=request.path))
        if session.get("role") != "admin":
            abort(403)
        return view(*args, **kwargs)
    return wrapped


@app.errorhandler(404)
def not_found(e):
    return render_template("404.html"), 404


@app.errorhandler(403)
def forbidden(e):
    return render_template("403.html"), 403


@app.errorhandler(mysql.connector.Error)
def handle_db_error(e):
    return render_template("db_error.html", error=str(e)), 500


def platform_stats():
    """Aggregate stats for homepage dashboard and admin overview."""
    open_jobs = db.query("SELECT COUNT(*) AS c FROM jobs WHERE status='Open'", fetchone=True)["c"]
    return {
        "jobs": db.query("SELECT COUNT(*) AS c FROM jobs", fetchone=True)["c"],
        "open_roles": open_jobs,
        "companies": db.query("SELECT COUNT(*) AS c FROM companies WHERE status='Active'", fetchone=True)["c"],
        "members": db.query("SELECT COUNT(*) AS c FROM company_members WHERE status='Active'", fetchone=True)["c"],
        "team_roles": db.query("SELECT COUNT(*) AS c FROM team_roles", fetchone=True)["c"],
        "users": db.query("SELECT COUNT(*) AS c FROM users", fetchone=True)["c"],
        "applications": db.query("SELECT COUNT(*) AS c FROM applications", fetchone=True)["c"],
    }


# --------------------------------------------------------------------------
# Public pages
# --------------------------------------------------------------------------

@app.route("/")
def home():
    latest_jobs = db.query(
        """SELECT j.*, u.full_name AS poster_name
           FROM jobs j JOIN users u ON j.posted_by = u.id
           WHERE j.status = 'Open'
           ORDER BY j.created_at DESC LIMIT 6""",
        fetchall=True,
    )
    stats = platform_stats()
    stats["companies_pct"] = min(stats["companies"] * 10, 100)
    stats["roles_pct"] = min(stats["team_roles"] * 15, 100)
    stats["members_pct"] = min(stats["members"] * 12, 100)
    stats["jobs_pct"] = min(stats["open_roles"] * 8, 100)

    status_rows = db.query(
        "SELECT status, COUNT(*) AS c FROM applications GROUP BY status", fetchall=True
    )
    status_map = {r["status"]: r["c"] for r in status_rows}
    chart_data = {
        "bars": [
            {"label": "Companies", "value": stats["companies"]},
            {"label": "Members", "value": stats["members"]},
            {"label": "Open Jobs", "value": stats["open_roles"]},
            {"label": "Applications", "value": stats["applications"]},
            {"label": "Team Roles", "value": stats["team_roles"]},
        ],
        "donut": [
            {"label": "Pending", "value": status_map.get("Pending", 0), "color": "#ffb020"},
            {"label": "Reviewed", "value": status_map.get("Reviewed", 0), "color": "#4fb0ff"},
            {"label": "Accepted", "value": status_map.get("Accepted", 0), "color": "#23e577"},
            {"label": "Rejected", "value": status_map.get("Rejected", 0), "color": "#ff6161"},
        ],
        "line": [
            stats["companies"],
            stats["members"],
            stats["open_roles"],
            stats["applications"],
            stats["team_roles"],
            stats["users"],
        ],
    }
    return render_template("index.html", jobs=latest_jobs, stats=stats, chart_data=chart_data)


@app.route("/services")
def services():
    return render_template("services.html")


@app.route("/about")
def about():
    stats = platform_stats()
    return render_template("about.html", stats=stats)


@app.route("/pricing")
def pricing():
    return render_template("pricing.html")


# --------------------------------------------------------------------------
# Auth
# --------------------------------------------------------------------------

@app.route("/signup", methods=["GET", "POST"])
def signup():
    if "user_id" in session:
        return redirect(account_home())

    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm = request.form.get("confirm_password", "")
        company_name = request.form.get("company_name", "").strip() or None

        errors = []
        if len(full_name) < 2:
            errors.append("Please enter your full name.")
        if "@" not in email or "." not in email:
            errors.append("Please enter a valid email address.")
        if len(password) < 6:
            errors.append("Password must be at least 6 characters long.")
        if password != confirm:
            errors.append("Passwords do not match.")

        if not errors:
            existing = db.query("SELECT id FROM users WHERE email=%s", (email,), fetchone=True)
            if existing:
                errors.append("An account with that email already exists.")

        if errors:
            for err in errors:
                flash(err, "error")
            return render_template("signup.html", form=request.form)

        hashed = generate_password_hash(password)
        user_id, _ = db.execute(
            """INSERT INTO users (full_name, email, password, role, company_name)
               VALUES (%s, %s, %s, 'user', %s)""",
            (full_name, email, hashed, company_name),
        )
        session["user_id"] = user_id
        session["full_name"] = full_name
        session["email"] = email
        session["role"] = "user"
        flash(f"Welcome to GlobalHire, {full_name.split(' ')[0]}!", "success")
        return redirect(account_home())

    return render_template("signup.html", form={})


@app.route("/login", methods=["GET", "POST"])
def login():
    if "user_id" in session:
        return redirect(account_home())

    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        user = db.query("SELECT * FROM users WHERE LOWER(email)=%s", (email,), fetchone=True)
        if user and check_password_hash(user["password"], password):
            session["user_id"] = user["id"]
            session["full_name"] = user["full_name"]
            session["email"] = user["email"]
            session["role"] = user["role"]
            flash(f"Welcome back, {user['full_name'].split(' ')[0]}!", "success")
            next_url = request.args.get("next")
            return redirect(next_url or account_home())

        flash("Invalid email or password.", "error")
        return render_template("login.html", email=email)

    return render_template("login.html", email="")


@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for("home"))


# --------------------------------------------------------------------------
# Jobs
# --------------------------------------------------------------------------

@app.route("/jobs")
def jobs():
    q = request.args.get("q", "").strip()
    category = request.args.get("category", "")
    location = request.args.get("location", "")
    job_type = request.args.get("job_type", "")

    sql = """SELECT j.*, u.full_name AS poster_name
              FROM jobs j JOIN users u ON j.posted_by = u.id
              WHERE j.status = 'Open'"""
    params = []

    if q:
        sql += " AND (j.title LIKE %s OR j.company LIKE %s OR j.description LIKE %s)"
        like = f"%{q}%"
        params += [like, like, like]
    if category:
        sql += " AND j.category = %s"
        params.append(category)
    if location:
        sql += " AND j.location LIKE %s"
        params.append(f"%{location}%")
    if job_type:
        sql += " AND j.job_type = %s"
        params.append(job_type)

    sql += " ORDER BY j.created_at DESC"
    job_list = db.query(sql, params, fetchall=True)

    categories = db.query("SELECT DISTINCT category FROM jobs ORDER BY category", fetchall=True)
    locations = db.query("SELECT DISTINCT location FROM jobs ORDER BY location", fetchall=True)

    applied_job_ids = set()
    if "user_id" in session:
        rows = db.query("SELECT job_id FROM applications WHERE user_id=%s", (session["user_id"],), fetchall=True)
        applied_job_ids = {r["job_id"] for r in rows}

    return render_template(
        "jobs.html",
        jobs=job_list,
        categories=[c["category"] for c in categories],
        locations=[l["location"] for l in locations],
        job_types=JOB_TYPES,
        filters={"q": q, "category": category, "location": location, "job_type": job_type},
        applied_job_ids=applied_job_ids,
    )


@app.route("/jobs/<int:job_id>")
def job_detail(job_id):
    job = db.query(
        """SELECT j.*, u.full_name AS poster_name, u.email AS poster_email
           FROM jobs j JOIN users u ON j.posted_by = u.id WHERE j.id=%s""",
        (job_id,), fetchone=True,
    )
    if not job:
        abort(404)

    already_applied = False
    if "user_id" in session:
        existing = db.query(
            "SELECT id FROM applications WHERE job_id=%s AND user_id=%s",
            (job_id, session["user_id"]), fetchone=True,
        )
        already_applied = existing is not None

    applicant_count = db.query(
        "SELECT COUNT(*) AS c FROM applications WHERE job_id=%s", (job_id,), fetchone=True
    )["c"]

    return render_template(
        "job_detail.html", job=job, already_applied=already_applied, applicant_count=applicant_count
    )


@app.route("/jobs/<int:job_id>/apply", methods=["POST"])
@login_required
def apply_job(job_id):
    job = db.query("SELECT * FROM jobs WHERE id=%s", (job_id,), fetchone=True)
    if not job:
        abort(404)

    if job["posted_by"] == session["user_id"]:
        flash("You can't apply to your own job posting.", "error")
        return redirect(url_for("job_detail", job_id=job_id))

    existing = db.query(
        "SELECT id FROM applications WHERE job_id=%s AND user_id=%s",
        (job_id, session["user_id"]), fetchone=True,
    )
    if existing:
        flash("You've already applied to this job.", "error")
        return redirect(url_for("job_detail", job_id=job_id))

    cover_letter = request.form.get("cover_letter", "").strip()
    db.execute(
        "INSERT INTO applications (job_id, user_id, cover_letter) VALUES (%s, %s, %s)",
        (job_id, session["user_id"], cover_letter),
    )
    flash("Application submitted successfully!", "success")
    return redirect(url_for("job_detail", job_id=job_id))


@app.route("/post-job", methods=["GET", "POST"])
@login_required
def post_job():
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        company = request.form.get("company", "").strip()
        description = request.form.get("description", "").strip()
        category = request.form.get("category", "").strip() or "General"
        location = request.form.get("location", "").strip() or "Remote"
        job_type = request.form.get("job_type", "Full-time")
        salary_min = request.form.get("salary_min", 0) or 0
        salary_max = request.form.get("salary_max", 0) or 0

        errors = []
        if len(title) < 3:
            errors.append("Job title is too short.")
        if len(company) < 2:
            errors.append("Company name is required.")
        if len(description) < 20:
            errors.append("Please provide a more detailed job description (20+ characters).")
        if job_type not in JOB_TYPES:
            errors.append("Invalid job type selected.")

        if errors:
            for err in errors:
                flash(err, "error")
            return render_template("post_job.html", form=request.form, job_types=JOB_TYPES)

        job_id, _ = db.execute(
            """INSERT INTO jobs
               (title, company, description, category, location, job_type, salary_min, salary_max, posted_by)
               VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)""",
            (title, company, description, category, location, job_type,
             salary_min, salary_max, session["user_id"]),
        )
        flash("Job posted successfully!", "success")
        return redirect(url_for("job_detail", job_id=job_id))

    default_company = ""
    user = db.query("SELECT company_name FROM users WHERE id=%s", (session["user_id"],), fetchone=True)
    if user and user["company_name"]:
        default_company = user["company_name"]

    return render_template("post_job.html", form={"company": default_company}, job_types=JOB_TYPES)


@app.route("/jobs/<int:job_id>/delete", methods=["POST"])
@login_required
def delete_job(job_id):
    job = db.query("SELECT * FROM jobs WHERE id=%s", (job_id,), fetchone=True)
    if not job:
        abort(404)
    if job["posted_by"] != session["user_id"] and session.get("role") != "admin":
        abort(403)
    db.execute("DELETE FROM jobs WHERE id=%s", (job_id,))
    flash("Job deleted.", "success")
    return redirect(request.referrer or account_home())


@app.route("/jobs/<int:job_id>/toggle-status", methods=["POST"])
@login_required
def toggle_job_status(job_id):
    job = db.query("SELECT * FROM jobs WHERE id=%s", (job_id,), fetchone=True)
    if not job:
        abort(404)
    if job["posted_by"] != session["user_id"] and session.get("role") != "admin":
        abort(403)
    new_status = "Closed" if job["status"] == "Open" else "Open"
    db.execute("UPDATE jobs SET status=%s WHERE id=%s", (new_status, job_id))
    flash(f"Job marked as {new_status}.", "success")
    return redirect(request.referrer or account_home())


# --------------------------------------------------------------------------
# Dashboard (role aware)
# --------------------------------------------------------------------------

@app.route("/dashboard")
@login_required
def dashboard():
    if session.get("role") != "admin":
        flash("The dashboard is available to administrators only.", "error")
        return redirect(url_for("home"))
    return redirect(url_for("admin_dashboard"))


@app.route("/admin")
@admin_required
def admin_dashboard():
    stats = platform_stats()
    users = db.query("SELECT * FROM users ORDER BY created_at DESC", fetchall=True)
    all_jobs = db.query(
        """SELECT j.*, u.full_name AS poster_name,
                  (SELECT COUNT(*) FROM applications a WHERE a.job_id=j.id) AS applicant_count
           FROM jobs j JOIN users u ON j.posted_by = u.id
           ORDER BY j.created_at DESC""",
        fetchall=True,
    )
    applications = db.query(
        """SELECT a.*, j.title AS job_title, u.full_name AS applicant_name, u.email AS applicant_email
           FROM applications a
           JOIN jobs j ON a.job_id = j.id
           JOIN users u ON a.user_id = u.id
           ORDER BY a.applied_at DESC""",
        fetchall=True,
    )
    companies = db.query(
        """SELECT c.*, (SELECT COUNT(*) FROM company_members m WHERE m.company_id=c.id) AS member_count
           FROM companies c ORDER BY c.created_at DESC""",
        fetchall=True,
    )
    team_roles = db.query("SELECT * FROM team_roles ORDER BY name", fetchall=True)
    members = db.query(
        """SELECT m.*, u.full_name, u.email, c.name AS company_name, r.name AS role_name
           FROM company_members m
           JOIN users u ON m.user_id = u.id
           JOIN companies c ON m.company_id = c.id
           JOIN team_roles r ON m.team_role_id = r.id
           ORDER BY m.joined_at DESC""",
        fetchall=True,
    )
    return render_template(
        "dashboard_admin.html",
        stats=stats, users=users, jobs=all_jobs, applications=applications,
        companies=companies, team_roles=team_roles, members=members,
    )


@app.route("/admin/companies/add", methods=["POST"])
@admin_required
def admin_add_company():
    name = request.form.get("name", "").strip()
    industry = request.form.get("industry", "Technology").strip()
    location = request.form.get("location", "Remote").strip()
    website = request.form.get("website", "").strip() or None
    description = request.form.get("description", "").strip() or None
    if len(name) < 2:
        flash("Company name is required.", "error")
    else:
        db.execute(
            "INSERT INTO companies (name, industry, location, website, description) VALUES (%s,%s,%s,%s,%s)",
            (name, industry, location, website, description),
        )
        flash(f"Company '{name}' added.", "success")
    return redirect(url_for("admin_dashboard"))


@app.route("/admin/companies/<int:company_id>/delete", methods=["POST"])
@admin_required
def admin_delete_company(company_id):
    db.execute("DELETE FROM companies WHERE id=%s", (company_id,))
    flash("Company deleted.", "success")
    return redirect(url_for("admin_dashboard"))


@app.route("/admin/roles/add", methods=["POST"])
@admin_required
def admin_add_role():
    name = request.form.get("name", "").strip()
    description = request.form.get("description", "").strip() or None
    if len(name) < 2:
        flash("Role name is required.", "error")
    else:
        db.execute("INSERT INTO team_roles (name, description) VALUES (%s, %s)", (name, description))
        flash(f"Role '{name}' added.", "success")
    return redirect(url_for("admin_dashboard"))


@app.route("/admin/roles/<int:role_id>/delete", methods=["POST"])
@admin_required
def admin_delete_role(role_id):
    db.execute("DELETE FROM team_roles WHERE id=%s", (role_id,))
    flash("Role deleted.", "success")
    return redirect(url_for("admin_dashboard"))


@app.route("/admin/members/add", methods=["POST"])
@admin_required
def admin_add_member():
    company_id = request.form.get("company_id")
    user_id = request.form.get("user_id")
    team_role_id = request.form.get("team_role_id")
    if not all([company_id, user_id, team_role_id]):
        flash("Company, user, and role are required.", "error")
    else:
        existing = db.query(
            "SELECT id FROM company_members WHERE company_id=%s AND user_id=%s",
            (company_id, user_id), fetchone=True,
        )
        if existing:
            flash("This user is already a member of that company.", "error")
        else:
            db.execute(
                "INSERT INTO company_members (company_id, user_id, team_role_id) VALUES (%s,%s,%s)",
                (company_id, user_id, team_role_id),
            )
            flash("Member added successfully.", "success")
    return redirect(url_for("admin_dashboard"))


@app.route("/admin/members/<int:member_id>/delete", methods=["POST"])
@admin_required
def admin_delete_member(member_id):
    db.execute("DELETE FROM company_members WHERE id=%s", (member_id,))
    flash("Member removed.", "success")
    return redirect(url_for("admin_dashboard"))


@app.route("/admin/users/<int:user_id>/delete", methods=["POST"])
@admin_required
def admin_delete_user(user_id):
    if user_id == session["user_id"]:
        flash("You can't delete your own admin account.", "error")
        return redirect(url_for("admin_dashboard"))
    db.execute("DELETE FROM users WHERE id=%s", (user_id,))
    flash("User deleted.", "success")
    return redirect(url_for("admin_dashboard"))


@app.route("/admin/applications/<int:app_id>/status", methods=["POST"])
@admin_required
def admin_update_application(app_id):
    new_status = request.form.get("status")
    if new_status not in ("Pending", "Reviewed", "Accepted", "Rejected"):
        abort(400)
    db.execute("UPDATE applications SET status=%s WHERE id=%s", (new_status, app_id))
    flash("Application status updated.", "success")
    return redirect(url_for("admin_dashboard"))


# --------------------------------------------------------------------------
# Profile
# --------------------------------------------------------------------------

@app.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    user_id = session["user_id"]

    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        company_name = request.form.get("company_name", "").strip() or None
        phone = request.form.get("phone", "").strip() or None
        location = request.form.get("location", "").strip() or None
        bio = request.form.get("bio", "").strip() or None
        skills = request.form.get("skills", "").strip() or None

        if len(full_name) < 2:
            flash("Full name is required.", "error")
        else:
            db.execute(
                """UPDATE users SET full_name=%s, company_name=%s, phone=%s,
                   location=%s, bio=%s, skills=%s WHERE id=%s""",
                (full_name, company_name, phone, location, bio, skills, user_id),
            )
            session["full_name"] = full_name
            flash("Profile updated successfully.", "success")

        new_password = request.form.get("new_password", "")
        if new_password:
            if len(new_password) < 6:
                flash("New password must be at least 6 characters.", "error")
            else:
                db.execute(
                    "UPDATE users SET password=%s WHERE id=%s",
                    (generate_password_hash(new_password), user_id),
                )
                flash("Password changed successfully.", "success")

        return redirect(url_for("profile"))

    user = db.query("SELECT * FROM users WHERE id=%s", (user_id,), fetchone=True)
    applications_count = db.query(
        "SELECT COUNT(*) AS c FROM applications WHERE user_id=%s", (user_id,), fetchone=True
    )["c"]
    jobs_posted_count = db.query(
        "SELECT COUNT(*) AS c FROM jobs WHERE posted_by=%s", (user_id,), fetchone=True
    )["c"]
    return render_template(
        "profile.html", user=user, applications_count=applications_count, jobs_posted_count=jobs_posted_count
    )


# --------------------------------------------------------------------------
# JSON APIs
# --------------------------------------------------------------------------

@app.route("/api/jobs", methods=["GET", "POST"])
def api_jobs():
    if request.method == "GET":
        rows = db.query(
            """SELECT j.*, u.full_name AS poster_name FROM jobs j
               JOIN users u ON j.posted_by = u.id
               WHERE j.status='Open' ORDER BY j.created_at DESC""",
            fetchall=True,
        )
        return jsonify([_serialize(r) for r in rows])

    if "user_id" not in session:
        return jsonify({"error": "Authentication required."}), 401

    data = request.get_json(silent=True) or {}
    required = ["title", "company", "description"]
    if not all(data.get(f) for f in required):
        return jsonify({"error": f"Missing required fields: {required}"}), 400

    job_id, _ = db.execute(
        """INSERT INTO jobs (title, company, description, category, location, job_type,
           salary_min, salary_max, posted_by) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
        (data["title"], data["company"], data["description"], data.get("category", "General"),
         data.get("location", "Remote"), data.get("job_type", "Full-time"),
         data.get("salary_min", 0), data.get("salary_max", 0), session["user_id"]),
    )
    return jsonify({"message": "Job created.", "job_id": job_id}), 201


@app.route("/api/jobs/<int:job_id>", methods=["GET", "DELETE"])
def api_job_detail(job_id):
    job = db.query("SELECT * FROM jobs WHERE id=%s", (job_id,), fetchone=True)
    if not job:
        return jsonify({"error": "Job not found."}), 404

    if request.method == "DELETE":
        if "user_id" not in session:
            return jsonify({"error": "Authentication required."}), 401
        if job["posted_by"] != session["user_id"] and session.get("role") != "admin":
            return jsonify({"error": "Forbidden."}), 403
        db.execute("DELETE FROM jobs WHERE id=%s", (job_id,))
        return jsonify({"message": "Job deleted."})

    return jsonify(_serialize(job))


@app.route("/api/users/me")
def api_current_user():
    if "user_id" not in session:
        return jsonify({"error": "Authentication required."}), 401
    user = db.query("SELECT id, full_name, email, role, company_name, phone, location, bio, skills "
                     "FROM users WHERE id=%s", (session["user_id"],), fetchone=True)
    return jsonify(_serialize(user))


@app.route("/api/applications", methods=["GET", "POST"])
def api_applications():
    if "user_id" not in session:
        return jsonify({"error": "Authentication required."}), 401

    if request.method == "GET":
        if session.get("role") == "admin":
            rows = db.query(
                """SELECT a.*, j.title AS job_title, u.full_name AS applicant_name
                   FROM applications a JOIN jobs j ON a.job_id=j.id JOIN users u ON a.user_id=u.id
                   ORDER BY a.applied_at DESC""",
                fetchall=True,
            )
        else:
            rows = db.query(
                """SELECT a.*, j.title AS job_title, j.company FROM applications a
                   JOIN jobs j ON a.job_id=j.id WHERE a.user_id=%s ORDER BY a.applied_at DESC""",
                (session["user_id"],), fetchall=True,
            )
        return jsonify([_serialize(r) for r in rows])

    data = request.get_json(silent=True) or {}
    job_id = data.get("job_id")
    if not job_id:
        return jsonify({"error": "job_id is required."}), 400

    existing = db.query(
        "SELECT id FROM applications WHERE job_id=%s AND user_id=%s",
        (job_id, session["user_id"]), fetchone=True,
    )
    if existing:
        return jsonify({"error": "Already applied to this job."}), 409

    app_id, _ = db.execute(
        "INSERT INTO applications (job_id, user_id, cover_letter) VALUES (%s, %s, %s)",
        (job_id, session["user_id"], data.get("cover_letter", "")),
    )
    return jsonify({"message": "Application submitted.", "application_id": app_id}), 201


def _serialize(row):
    if row is None:
        return None
    out = dict(row)
    for key, value in out.items():
        if isinstance(value, datetime):
            out[key] = value.isoformat()
    return out


if __name__ == "__main__":
    # Disable reloader on Windows — avoids multiple stale processes on port 5000.
    app.run(debug=True, use_reloader=False)
