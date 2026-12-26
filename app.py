"""Local Job and Skill Gap Finder — Flask application."""

from __future__ import annotations

import os
import re
import secrets
import sqlite3
from datetime import datetime
from functools import wraps
from pathlib import Path
from typing import Any, Callable

from flask import Flask, abort, flash, g, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

from database import get_connection, initialize_database

BASE_DIR = Path(__file__).resolve().parent
LOCATIONS = ["Mysuru", "Bengaluru", "Shimoga", "Mandya", "Hassan", "Hubballi", "Mangaluru"]
CATEGORIES = [
    "Software Development", "Data & Analytics", "IT Support", "Marketing",
    "Cloud & DevOps", "Quality Assurance", "Finance & Operations", "Electronics",
    "Customer Support",
]
EDUCATION_OPTIONS = ["High school", "Diploma", "Bachelor's degree", "Master's degree", "Other"]
EXPERIENCE_OPTIONS = ["Fresher", "Internship", "0–1 year", "0–2 years", "1–2 years", "2+ years"]

LEARNING_RESOURCES: dict[str, dict[str, str]] = {
    "python": {"title": "Python for Everybody", "url": "https://www.freecodecamp.org/learn/scientific-computing-with-python/"},
    "sql": {"title": "SQLBolt interactive lessons", "url": "https://sqlbolt.com/"},
    "excel": {"title": "Excel video training", "url": "https://support.microsoft.com/en-us/excel"},
    "javascript": {"title": "JavaScript Guide", "url": "https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide"},
    "html": {"title": "HTML learning area", "url": "https://developer.mozilla.org/en-US/docs/Learn/HTML"},
    "css": {"title": "CSS learning area", "url": "https://developer.mozilla.org/en-US/docs/Learn/CSS"},
    "bootstrap": {"title": "Bootstrap documentation", "url": "https://getbootstrap.com/docs/5.3/getting-started/introduction/"},
    "git": {"title": "Git and GitHub learning resources", "url": "https://docs.github.com/en/get-started"},
    "flask": {"title": "Flask tutorial", "url": "https://flask.palletsprojects.com/en/stable/tutorial/"},
    "react": {"title": "React Learn", "url": "https://react.dev/learn"},
    "java": {"title": "Java tutorials", "url": "https://dev.java/learn/"},
    "spring boot": {"title": "Spring Boot guides", "url": "https://spring.io/guides"},
    "power bi": {"title": "Microsoft Learn: Power BI", "url": "https://learn.microsoft.com/en-us/training/powerplatform/power-bi/"},
    "aws": {"title": "AWS Skill Builder", "url": "https://skillbuilder.aws/"},
    "linux": {"title": "Linux Journey", "url": "https://linuxjourney.com/"},
    "networking": {"title": "Cisco Networking Basics", "url": "https://skillsforall.com/course/networking-basics"},
    "selenium": {"title": "Selenium documentation", "url": "https://www.selenium.dev/documentation/"},
    "seo": {"title": "Google SEO Starter Guide", "url": "https://developers.google.com/search/docs/fundamentals/seo-starter-guide"},
    "google analytics": {"title": "Google Analytics learning", "url": "https://skillshop.withgoogle.com/"},
    "communication": {"title": "Improve communication skills", "url": "https://www.open.edu/openlearn/money-business/leadership-management/communication-skills/content-section-overview"},
    "c": {"title": "Learn C programming", "url": "https://www.learn-c.org/"},
    "testing": {"title": "Software testing fundamentals", "url": "https://www.guru99.com/software-testing.html"},
    "oop": {"title": "Object-oriented programming concepts", "url": "https://realpython.com/python3-object-oriented-programming/"},
    "data visualization": {"title": "Data visualization with Python", "url": "https://www.freecodecamp.org/learn/data-analysis-with-python/"},
    "windows": {"title": "Windows learning resources", "url": "https://learn.microsoft.com/en-us/training/windows/"},
    "troubleshooting": {"title": "IT troubleshooting fundamentals", "url": "https://www.coursera.org/learn/technical-support-fundamentals"},
    "rest api": {"title": "REST API concepts", "url": "https://developer.mozilla.org/en-US/docs/Glossary/REST"},
    "content writing": {"title": "Content writing fundamentals", "url": "https://www.open.edu/openlearn/money-business/starting-your-small-business/content-marketing/content-section-overview"},
    "social media": {"title": "HubSpot Academy social media course", "url": "https://academy.hubspot.com/courses/social-media"},
    "problem solving": {"title": "Problem-solving skills", "url": "https://www.open.edu/openlearn/education-development/learning-how-learn"},
    "customer service": {"title": "Customer service essentials", "url": "https://www.open.edu/openlearn/money-business/customer-service/content-section-overview"},
    "accounting": {"title": "Introduction to bookkeeping and accounting", "url": "https://www.open.edu/openlearn/money-business/introduction-bookkeeping-and-accounting/content-section-overview"},
    "tally": {"title": "Tally learning resources", "url": "https://tallyeducation.com/"},
    "data entry": {"title": "Excel data management basics", "url": "https://support.microsoft.com/en-us/excel"},
    "embedded c": {"title": "Embedded C programming", "url": "https://www.microchip.com/en-us/tools-resources/learn"},
    "microcontrollers": {"title": "Microcontroller fundamentals", "url": "https://learn.sparkfun.com/"},
    "electronics": {"title": "Electronics tutorials", "url": "https://www.allaboutcircuits.com/textbook/"},
    "php": {"title": "PHP manual and tutorials", "url": "https://www.php.net/manual/en/tutorial.php"},
}


def learning_courses(skill: str, primary: dict[str, str]) -> list[dict[str, str]]:
    """Build a varied, searchable list of learning options for a skill."""
    query = skill.replace(" ", "+")
    courses = [{"title": primary["title"], "source": "Primary resource", "url": primary["url"]}]
    courses.extend([
        {"title": f"{skill} courses", "source": "SWAYAM", "url": "https://swayam.gov.in/explorer"},
        {"title": f"{skill} courses", "source": "NPTEL", "url": "https://nptel.ac.in/courses"},
        {"title": f"Learn {skill}", "source": "Great Learning", "url": f"https://www.mygreatlearning.com/academy/search?query={query}"},
        {"title": f"Learn {skill}", "source": "Infosys Springboard", "url": "https://infyspringboard.onwingspan.com/web/en/page/home"},
        {"title": f"{skill} courses", "source": "Coursera", "url": f"https://www.coursera.org/search?query={query}"},
        {"title": f"{skill} video tutorials", "source": "YouTube", "url": f"https://www.youtube.com/results?search_query={query}"},
    ])
    return courses


def create_app(test_config: dict[str, Any] | None = None) -> Flask:
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        SECRET_KEY=os.environ.get("SECRET_KEY") or secrets.token_hex(32),
        DATABASE=os.environ.get("DATABASE_PATH") or str(Path(app.instance_path) / "job_finder.sqlite3"),
        ADMIN_EMAIL=os.environ.get("ADMIN_EMAIL", "admin@localfinder.in").strip().lower(),
        ADMIN_PASSWORD=os.environ.get("ADMIN_PASSWORD", "Admin@12345"),
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
    )
    if test_config:
        app.config.update(test_config)

    Path(app.instance_path).mkdir(parents=True, exist_ok=True)
    initialize_database(app.config["DATABASE"], app.config["ADMIN_EMAIL"], app.config["ADMIN_PASSWORD"])

    def db() -> sqlite3.Connection:
        if "db" not in g:
            g.db = get_connection(app.config["DATABASE"])
        return g.db

    @app.teardown_appcontext
    def close_db(_error: BaseException | None = None) -> None:
        connection = g.pop("db", None)
        if connection is not None:
            connection.close()

    def current_user() -> sqlite3.Row | None:
        user_id = session.get("user_id")
        if not user_id:
            return None
        return db().execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()

    def require_login(view: Callable[..., Any]) -> Callable[..., Any]:
        @wraps(view)
        def wrapped(*args: Any, **kwargs: Any) -> Any:
            if current_user() is None:
                flash("Please sign in to continue.", "info")
                return redirect(url_for("login", next=request.path))
            return view(*args, **kwargs)
        return wrapped

    def require_admin(view: Callable[..., Any]) -> Callable[..., Any]:
        @wraps(view)
        def wrapped(*args: Any, **kwargs: Any) -> Any:
            user = current_user()
            if user is None:
                flash("Please sign in with an administrator account.", "info")
                return redirect(url_for("login"))
            if not user["is_admin"]:
                abort(403)
            return view(*args, **kwargs)
        return wrapped

    @app.before_request
    def validate_csrf() -> None:
        if request.method == "POST":
            submitted = request.form.get("csrf_token", "")
            expected = session.get("csrf_token", "")
            if not expected or not secrets.compare_digest(submitted, expected):
                abort(400, description="Your form session expired. Please reload the page and try again.")

    @app.context_processor
    def template_context() -> dict[str, Any]:
        if "csrf_token" not in session:
            session["csrf_token"] = secrets.token_urlsafe(32)
        return {
            "csrf_token": session["csrf_token"],
            "current_user": current_user(),
            "locations": LOCATIONS,
            "categories": CATEGORIES,
        }

    def parse_skills(text: str) -> list[str]:
        """Normalize comma-separated skill values while preserving display spelling."""
        values: dict[str, str] = {}
        for part in text.split(","):
            skill = re.sub(r"\s+", " ", part).strip()
            if skill and len(skill) <= 60:
                values.setdefault(skill.casefold(), skill)
        return list(values.values())[:40]

    def get_user_skills(user_id: int) -> list[str]:
        rows = db().execute("SELECT skill FROM user_skills WHERE user_id = ? ORDER BY skill COLLATE NOCASE", (user_id,)).fetchall()
        return [row["skill"] for row in rows]

    def match_job(job: sqlite3.Row | dict[str, Any], skills: list[str]) -> dict[str, Any]:
        required = parse_skills(job["required_skills"])
        existing = {skill.casefold() for skill in skills}
        matched = [skill for skill in required if skill.casefold() in existing]
        missing = [skill for skill in required if skill.casefold() not in existing]
        percentage = round(len(matched) / len(required) * 100) if required else 0
        return {"required": required, "matched": matched, "missing": missing, "percentage": percentage}

    def recommend_jobs(user: sqlite3.Row, skills: list[str], limit: int | None = None) -> list[dict[str, Any]]:
        rows = db().execute("SELECT * FROM jobs").fetchall()
        ranked: list[dict[str, Any]] = []
        for row in rows:
            job = dict(row)
            match = match_job(job, skills)
            location_bonus = 1 if job["location"].casefold() == user["preferred_location"].casefold() else 0
            category_bonus = 1 if user["preferred_category"] == "Any" or job["category"] == user["preferred_category"] else 0
            job.update(match)
            job["recommendation_score"] = match["percentage"] * 100 + location_bonus * 8 + category_bonus * 4
            ranked.append(job)
        ranked.sort(key=lambda item: (-item["recommendation_score"], item["title"].casefold()))
        return ranked[:limit] if limit else ranked

    def resource_for(skill: str) -> dict[str, str]:
        resource = LEARNING_RESOURCES.get(skill.casefold())
        if resource:
            primary = resource
        else:
            primary = {
                "title": f"Free {skill} learning resources",
                "url": f"https://www.google.com/search?q={skill.replace(' ', '+')}+free+course",
            }
        return {"skill": skill, "title": primary["title"], "url": primary["url"], "courses": learning_courses(skill, primary)}

    @app.get("/")
    def home() -> Any:
        if current_user():
            return redirect(url_for("dashboard"))
        job_count = db().execute("SELECT COUNT(*) FROM jobs").fetchone()[0]
        return render_template("home.html", job_count=job_count)

    @app.route("/register", methods=["GET", "POST"])
    def register() -> Any:
        if request.method == "POST":
            name = re.sub(r"\s+", " ", request.form.get("name", "")).strip()
            email = request.form.get("email", "").strip().lower()
            password = request.form.get("password", "")
            confirm = request.form.get("confirm_password", "")
            if not name or len(name) > 80:
                flash("Enter a name between 1 and 80 characters.", "danger")
            elif not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", email) or len(email) > 254:
                flash("Enter a valid email address.", "danger")
            elif len(password) < 8 or len(password) > 128:
                flash("Password must be between 8 and 128 characters.", "danger")
            elif password != confirm:
                flash("The passwords do not match.", "danger")
            else:
                try:
                    cursor = db().execute(
                        "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
                        (name, email, generate_password_hash(password)),
                    )
                    db().commit()
                    session.clear()
                    session["user_id"] = cursor.lastrowid
                    flash("Your account is ready. Tell us about your skills to get better matches.", "success")
                    return redirect(url_for("profile"))
                except sqlite3.IntegrityError:
                    flash("An account with that email already exists.", "danger")
        return render_template("auth.html", mode="register")

    @app.route("/login", methods=["GET", "POST"])
    def login() -> Any:
        if request.method == "POST":
            email = request.form.get("email", "").strip().lower()
            password = request.form.get("password", "")
            user = db().execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
            if user is None or not check_password_hash(user["password_hash"], password):
                flash("Email or password is incorrect.", "danger")
            else:
                session.clear()
                session["user_id"] = user["id"]
                flash(f"Welcome back, {user['name'].split()[0]}!", "success")
                destination = request.args.get("next", "")
                if destination.startswith("/") and not destination.startswith("//"):
                    return redirect(destination)
                return redirect(url_for("admin_dashboard" if user["is_admin"] else "dashboard"))
        return render_template("auth.html", mode="login")

    @app.post("/logout")
    @require_login
    def logout() -> Any:
        session.clear()
        flash("You have been signed out.", "info")
        return redirect(url_for("home"))

    @app.get("/dashboard")
    @require_login
    def dashboard() -> Any:
        user = current_user()
        skills = get_user_skills(user["id"])
        recommendations = recommend_jobs(user, skills, limit=5)
        jobs_count = db().execute("SELECT COUNT(*) FROM jobs").fetchone()[0]
        applications = db().execute("SELECT COUNT(*) FROM applications WHERE user_id = ?", (user["id"],)).fetchone()[0]
        best_match = recommendations[0]["percentage"] if recommendations else 0
        gap_counts: dict[str, int] = {}
        for job in recommendations[:5]:
            for skill in job["missing"]:
                gap_counts[skill] = gap_counts.get(skill, 0) + 1
        top_gaps = sorted(gap_counts, key=lambda skill: (-gap_counts[skill], skill.casefold()))[:6]
        return render_template(
            "dashboard.html", user=user, skills=skills, recommendations=recommendations,
            jobs_count=jobs_count, applications=applications, best_match=best_match,
            top_gaps=top_gaps, resources=[resource_for(skill) for skill in top_gaps[:3]],
            now_hour=datetime.now().hour,
        )

    @app.route("/profile", methods=["GET", "POST"])
    @require_login
    def profile() -> Any:
        user = current_user()
        skills = get_user_skills(user["id"])
        if request.method == "POST":
            education = request.form.get("education", "").strip()
            experience = request.form.get("experience", "")
            location = request.form.get("preferred_location", "")
            category = request.form.get("preferred_category", "")
            submitted_skills = parse_skills(request.form.get("skills", ""))
            if len(education) > 100:
                flash("Education must be 100 characters or fewer.", "danger")
            elif experience not in EXPERIENCE_OPTIONS:
                flash("Select a valid experience level.", "danger")
            elif location not in LOCATIONS:
                flash("Select a valid preferred location.", "danger")
            elif category not in ["Any", *CATEGORIES]:
                flash("Select a valid job category.", "danger")
            else:
                connection = db()
                connection.execute(
                    "UPDATE users SET education = ?, experience = ?, preferred_location = ?, preferred_category = ? WHERE id = ?",
                    (education, experience, location, category, user["id"]),
                )
                connection.execute("DELETE FROM user_skills WHERE user_id = ?", (user["id"],))
                connection.executemany(
                    "INSERT INTO user_skills (user_id, skill) VALUES (?, ?)",
                    [(user["id"], skill) for skill in submitted_skills],
                )
                connection.commit()
                flash("Profile saved. Your recommendations have been updated.", "success")
                return redirect(url_for("profile"))
        return render_template("profile.html", user=user, skills=skills, education_options=EDUCATION_OPTIONS, experience_options=EXPERIENCE_OPTIONS)

    @app.get("/jobs")
    @require_login
    def jobs() -> Any:
        search = request.args.get("q", "").strip()[:100]
        location = request.args.get("location", "")
        category = request.args.get("category", "")
        conditions: list[str] = []
        parameters: list[Any] = []
        if search:
            conditions.append("(title LIKE ? OR company LIKE ? OR required_skills LIKE ? OR description LIKE ?)")
            parameters.extend([f"%{search}%"] * 4)
        if location in LOCATIONS:
            conditions.append("location = ?")
            parameters.append(location)
        else:
            location = ""
        if category in CATEGORIES:
            conditions.append("category = ?")
            parameters.append(category)
        else:
            category = ""
        where = f"WHERE {' AND '.join(conditions)}" if conditions else ""
        rows = db().execute(f"SELECT * FROM jobs {where} ORDER BY created_at DESC, title COLLATE NOCASE", parameters).fetchall()
        skills = get_user_skills(current_user()["id"])
        job_list = []
        for row in rows:
            item = dict(row)
            item.update(match_job(item, skills))
            job_list.append(item)
        return render_template("jobs.html", jobs=job_list, search=search, selected_location=location, selected_category=category)

    @app.get("/jobs/<int:job_id>")
    @require_login
    def job_detail(job_id: int) -> Any:
        job = db().execute("SELECT * FROM jobs WHERE id = ?", (job_id,)).fetchone()
        if job is None:
            abort(404)
        match = match_job(job, get_user_skills(current_user()["id"]))
        applied = db().execute("SELECT 1 FROM applications WHERE user_id = ? AND job_id = ?", (current_user()["id"], job_id)).fetchone() is not None
        resources = [resource_for(skill) for skill in match["missing"]]
        return render_template("job_detail.html", job=job, match=match, resources=resources, applied=applied)

    @app.post("/jobs/<int:job_id>/apply")
    @require_login
    def apply(job_id: int) -> Any:
        if db().execute("SELECT 1 FROM jobs WHERE id = ?", (job_id,)).fetchone() is None:
            abort(404)
        try:
            db().execute("INSERT INTO applications (user_id, job_id) VALUES (?, ?)", (current_user()["id"], job_id))
            db().commit()
            flash("Your interest has been recorded. Good luck!", "success")
        except sqlite3.IntegrityError:
            flash("You have already saved an application for this job.", "info")
        return redirect(url_for("job_detail", job_id=job_id))

    @app.get("/admin")
    @require_admin
    def admin_dashboard() -> Any:
        counts = {
            "jobs": db().execute("SELECT COUNT(*) FROM jobs").fetchone()[0],
            "users": db().execute("SELECT COUNT(*) FROM users WHERE is_admin = 0").fetchone()[0],
            "applications": db().execute("SELECT COUNT(*) FROM applications").fetchone()[0],
        }
        recent_jobs = db().execute("SELECT * FROM jobs ORDER BY created_at DESC, id DESC").fetchall()
        return render_template("admin/dashboard.html", counts=counts, recent_jobs=recent_jobs)

    @app.route("/admin/jobs/new", methods=["GET", "POST"])
    @require_admin
    def admin_job_new() -> Any:
        if request.method == "POST":
            values = job_form_values(request.form)
            error = validate_job(values)
            if error:
                flash(error, "danger")
                return render_template("admin/job_form.html", mode="Add", job=values)
            db().execute(
                """INSERT INTO jobs (title, company, location, category, salary, required_skills,
                   eligibility, description, experience, application_url) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                tuple(values[key] for key in ("title", "company", "location", "category", "salary", "required_skills", "eligibility", "description", "experience", "application_url")),
            )
            db().commit()
            flash("Job listing added.", "success")
            return redirect(url_for("admin_dashboard"))
        return render_template("admin/job_form.html", mode="Add", job={})

    @app.route("/admin/jobs/<int:job_id>/edit", methods=["GET", "POST"])
    @require_admin
    def admin_job_edit(job_id: int) -> Any:
        existing = db().execute("SELECT * FROM jobs WHERE id = ?", (job_id,)).fetchone()
        if existing is None:
            abort(404)
        if request.method == "POST":
            values = job_form_values(request.form)
            error = validate_job(values)
            if error:
                flash(error, "danger")
                return render_template("admin/job_form.html", mode="Edit", job=values)
            db().execute(
                """UPDATE jobs SET title=?, company=?, location=?, category=?, salary=?, required_skills=?,
                   eligibility=?, description=?, experience=?, application_url=? WHERE id=?""",
                (*[values[key] for key in ("title", "company", "location", "category", "salary", "required_skills", "eligibility", "description", "experience", "application_url")], job_id),
            )
            db().commit()
            flash("Job listing updated.", "success")
            return redirect(url_for("admin_dashboard"))
        return render_template("admin/job_form.html", mode="Edit", job=dict(existing))

    @app.post("/admin/jobs/<int:job_id>/delete")
    @require_admin
    def admin_job_delete(job_id: int) -> Any:
        cursor = db().execute("DELETE FROM jobs WHERE id = ?", (job_id,))
        db().commit()
        flash("Job listing deleted." if cursor.rowcount else "Job listing was not found.", "info")
        return redirect(url_for("admin_dashboard"))

    @app.get("/admin/users")
    @require_admin
    def admin_users() -> Any:
        users = db().execute(
            """SELECT u.id, u.name, u.email, u.education, u.preferred_location, u.created_at,
                      COUNT(DISTINCT a.id) AS application_count
               FROM users u LEFT JOIN applications a ON a.user_id = u.id
               WHERE u.is_admin = 0 GROUP BY u.id ORDER BY u.created_at DESC"""
        ).fetchall()
        return render_template("admin/users.html", users=users)

    @app.post("/admin/users/<int:user_id>/delete")
    @require_admin
    def admin_user_delete(user_id: int) -> Any:
        cursor = db().execute("DELETE FROM users WHERE id = ? AND is_admin = 0", (user_id,))
        db().commit()
        flash("User account deleted." if cursor.rowcount else "User not found or cannot be deleted.", "info")
        return redirect(url_for("admin_users"))

    def job_form_values(form: Any) -> dict[str, str]:
        keys = ("title", "company", "location", "category", "salary", "required_skills", "eligibility", "description", "experience", "application_url")
        return {key: form.get(key, "").strip() for key in keys}

    def validate_job(values: dict[str, str]) -> str | None:
        limits = {"title": 120, "company": 120, "salary": 80, "required_skills": 500, "eligibility": 500, "description": 2000, "experience": 80}
        for key, limit in limits.items():
            if not values[key] or len(values[key]) > limit:
                return f"{key.replace('_', ' ').capitalize()} is required and must be at most {limit} characters."
        if values["location"] not in LOCATIONS:
            return "Choose a supported Karnataka location."
        if values["category"] not in CATEGORIES:
            return "Choose a valid job category."
        if values["application_url"] and len(values["application_url"]) > 500:
            return "Application URL must be at most 500 characters."
        if values["application_url"] and not (values["application_url"].startswith("https://") or values["application_url"].startswith("http://")):
            return "Application URL must begin with http:// or https://."
        return None

    @app.errorhandler(400)
    @app.errorhandler(403)
    @app.errorhandler(404)
    def handle_http_error(error: Any) -> Any:
        status = error.code
        messages = {
            400: getattr(error, "description", "The request could not be processed."),
            403: "You do not have permission to view this page.",
            404: "We couldn't find the page or job listing you requested.",
        }
        return render_template("error.html", status=status, message=messages[status]), status

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG", "1") == "1")
