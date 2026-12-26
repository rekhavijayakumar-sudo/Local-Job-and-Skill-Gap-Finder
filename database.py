"""SQLite schema and seed data for Local Job and Skill Gap Finder."""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any

from werkzeug.security import generate_password_hash


SAMPLE_JOBS: list[dict[str, Any]] = [
    {"title": "Junior Python Developer", "company": "Mysuru Digital Labs", "location": "Mysuru", "category": "Software Development", "salary": "₹3.2–5.0 LPA", "skills": "Python, SQL, Git, Flask", "eligibility": "Any degree; freshers with project experience welcome.", "description": "Build and maintain internal web applications with a supportive product team. You will work on Python APIs, SQLite and code reviews.", "experience": "Fresher"},
    {"title": "Data Analyst Intern", "company": "Kaveri Insights", "location": "Mysuru", "category": "Data & Analytics", "salary": "₹12,000–18,000/month", "skills": "Excel, SQL, Python, Data Visualization", "eligibility": "Undergraduate or graduate in any discipline with analytical interest.", "description": "Help the analytics team clean datasets, prepare reports and communicate business trends.", "experience": "Internship"},
    {"title": "Frontend Developer", "company": "PixelCraft Studio", "location": "Mysuru", "category": "Software Development", "salary": "₹3.0–4.8 LPA", "skills": "HTML, CSS, JavaScript, Bootstrap, Git", "eligibility": "Degree or equivalent portfolio; a responsive web project is preferred.", "description": "Create accessible, responsive interfaces for customer-facing products and collaborate with designers.", "experience": "Fresher"},
    {"title": "IT Support Associate", "company": "Mysuru Systems Care", "location": "Mysuru", "category": "IT Support", "salary": "₹2.4–3.6 LPA", "skills": "Networking, Windows, Troubleshooting, Communication", "eligibility": "Diploma or degree; foundational computer and communication skills.", "description": "Provide first-line technical support, document solutions and help maintain office systems.", "experience": "0–1 year"},
    {"title": "Java Developer Trainee", "company": "Infoserve Karnataka", "location": "Bengaluru", "category": "Software Development", "salary": "₹3.5–5.5 LPA", "skills": "Java, OOP, SQL, Git, Spring Boot", "eligibility": "B.E./B.Tech, BCA or MCA; foundational programming knowledge.", "description": "Join a training cohort building business services with Java and Spring Boot.", "experience": "Fresher"},
    {"title": "Business Data Analyst", "company": "Northstar Analytics", "location": "Bengaluru", "category": "Data & Analytics", "salary": "₹5.0–8.0 LPA", "skills": "SQL, Excel, Power BI, Python, Communication", "eligibility": "Bachelor's degree; internship or project experience in analytics is an advantage.", "description": "Translate operational data into dashboards and concise recommendations for stakeholders.", "experience": "1–2 years"},
    {"title": "React UI Developer", "company": "BlueOrbit Technologies", "location": "Bengaluru", "category": "Software Development", "salary": "₹4.5–7.0 LPA", "skills": "JavaScript, React, HTML, CSS, REST API, Git", "eligibility": "Degree or equivalent practical experience; portfolio required.", "description": "Deliver polished React experiences and integrate frontends with REST services.", "experience": "1–2 years"},
    {"title": "Digital Marketing Associate", "company": "Namma Growth Co.", "location": "Bengaluru", "category": "Marketing", "salary": "₹3.0–4.5 LPA", "skills": "SEO, Content Writing, Google Analytics, Social Media, Communication", "eligibility": "Any degree; writing samples or campaign projects preferred.", "description": "Plan content and campaigns, track engagement and share practical growth insights.", "experience": "Fresher"},
    {"title": "Cloud Operations Associate", "company": "Deccan Cloud Services", "location": "Bengaluru", "category": "Cloud & DevOps", "salary": "₹4.0–6.0 LPA", "skills": "Linux, AWS, Networking, Python, Git", "eligibility": "Bachelor's degree or diploma in a computing-related field.", "description": "Support cloud infrastructure, investigate alerts and automate routine operations.", "experience": "0–2 years"},
    {"title": "QA Automation Trainee", "company": "TestBridge India", "location": "Bengaluru", "category": "Quality Assurance", "salary": "₹3.2–4.8 LPA", "skills": "Python, Selenium, Testing, SQL, Git", "eligibility": "Any technical degree; testing fundamentals and attention to detail.", "description": "Write test cases and automate browser workflows while learning modern QA practices.", "experience": "Fresher"},
    {"title": "Junior Web Developer", "company": "Mandya Web Works", "location": "Mandya", "category": "Software Development", "salary": "₹2.8–4.2 LPA", "skills": "HTML, CSS, JavaScript, PHP, SQL", "eligibility": "Diploma or degree; practical project work is valued.", "description": "Maintain small-business websites and build straightforward web features.", "experience": "Fresher"},
    {"title": "Accounts & MIS Executive", "company": "Hassan AgroTech", "location": "Hassan", "category": "Finance & Operations", "salary": "₹2.7–4.0 LPA", "skills": "Excel, Accounting, Tally, Data Entry, Communication", "eligibility": "B.Com or related qualification; Tally knowledge preferred.", "description": "Maintain daily records, prepare MIS reports and assist with monthly reconciliation.", "experience": "0–2 years"},
    {"title": "Embedded Systems Trainee", "company": "CircuitLeaf Innovations", "location": "Hubballi", "category": "Electronics", "salary": "₹3.0–4.5 LPA", "skills": "C, Embedded C, Microcontrollers, Electronics, Linux", "eligibility": "Diploma/B.E. in Electronics, Electrical or a related discipline.", "description": "Assist with firmware testing and prototype development for connected devices.", "experience": "Fresher"},
    {"title": "Customer Success Associate", "company": "Sahyadri SaaS", "location": "Mangaluru", "category": "Customer Support", "salary": "₹3.0–4.2 LPA", "skills": "Communication, Problem Solving, Excel, Customer Service", "eligibility": "Any bachelor's degree; strong written and spoken communication.", "description": "Guide customers through onboarding, resolve common issues and share product feedback.", "experience": "Fresher"},
    {"title": "Python Backend Intern", "company": "Coastal Codeworks", "location": "Mangaluru", "category": "Software Development", "salary": "₹10,000–16,000/month", "skills": "Python, Flask, REST API, SQL, Git", "eligibility": "Current student or recent graduate with a Python project.", "description": "Contribute to API endpoints, tests and database-backed features under mentorship.", "experience": "Internship"},
    {"title": "Junior Software Developer", "company": "Malnad Tech Solutions", "location": "Shimoga", "category": "Software Development", "salary": "₹3.0–4.5 LPA", "skills": "Python, SQL, Git, Communication", "eligibility": "Any technical degree; freshers with project experience welcome.", "description": "Support local product development by building and testing practical software features.", "experience": "Fresher"},
    {"title": "Systems Engineer", "company": "Infosys", "location": "Bengaluru", "category": "Software Development", "salary": "₹3.6–6.5 LPA", "skills": "Java, SQL, OOP, Git, Communication", "eligibility": "Degree in computer science or related discipline.", "description": "Develop, test and maintain enterprise applications for Infosys clients.", "experience": "Fresher", "application_url": "https://careers.infosys.com/"},
    {"title": "Assistant System Engineer", "company": "Tata Consultancy Services", "location": "Bengaluru", "category": "Software Development", "salary": "₹3.5–7.0 LPA", "skills": "Python, Java, SQL, Git, Communication", "eligibility": "Engineering, MCA or relevant postgraduate degree.", "description": "Build and support digital solutions across TCS customer projects.", "experience": "Fresher", "application_url": "https://www.tcs.com/careers/india"},
    {"title": "Project Engineer", "company": "Wipro", "location": "Bengaluru", "category": "Software Development", "salary": "₹3.5–6.0 LPA", "skills": "Java, SQL, Testing, Git, Communication", "eligibility": "B.E./B.Tech, MCA or equivalent technical degree.", "description": "Join software engineering teams delivering scalable client applications.", "experience": "Fresher", "application_url": "https://careers.wipro.com/"},
    {"title": "Technology Associate", "company": "Accenture", "location": "Bengaluru", "category": "Software Development", "salary": "₹4.0–7.5 LPA", "skills": "Java, SQL, REST API, Git, OOP", "eligibility": "Bachelor's degree in a technical or analytical discipline.", "description": "Help enterprise clients design, develop and modernize digital services.", "experience": "Fresher", "application_url": "https://www.accenture.com/in-en/careers"},
    {"title": "Associate Software Developer", "company": "IBM", "location": "Bengaluru", "category": "Software Development", "salary": "₹4.5–8.0 LPA", "skills": "Python, Java, SQL, Linux, Git", "eligibility": "B.E./B.Tech or equivalent degree with programming fundamentals.", "description": "Create secure cloud and software solutions with global IBM engineering teams.", "experience": "Fresher", "application_url": "https://www.ibm.com/careers"},
    {"title": "ML Data Associate", "company": "Amazon", "location": "Bengaluru", "category": "Data & Analytics", "salary": "₹4.0–6.5 LPA", "skills": "Excel, Python, Data Visualization, SQL, Communication", "eligibility": "Graduate with strong analytical and written communication skills.", "description": "Evaluate and improve training data used by Amazon machine-learning systems.", "experience": "0–2 years", "application_url": "https://www.amazon.jobs/"},
    {"title": "Software Development Engineer I", "company": "Flipkart", "location": "Bengaluru", "category": "Software Development", "salary": "₹8.0–18.0 LPA", "skills": "Java, Python, SQL, REST API, Data Structures", "eligibility": "B.E./B.Tech or equivalent with strong coding fundamentals.", "description": "Build high-scale commerce services and customer-facing product features.", "experience": "0–2 years", "application_url": "https://www.flipkartcareers.com/"},
    {"title": "Associate Software Engineer", "company": "Bosch", "location": "Bengaluru", "category": "Embedded Systems", "salary": "₹4.5–8.0 LPA", "skills": "C, Embedded C, Microcontrollers, Linux, Electronics", "eligibility": "Degree or diploma in electronics, electrical or computer engineering.", "description": "Develop embedded software and validate connected mobility solutions.", "experience": "Fresher", "application_url": "https://careers.smartrecruiters.com/BoschGroup"},
    {"title": "Programmer Analyst Trainee", "company": "Cognizant", "location": "Bengaluru", "category": "Software Development", "salary": "₹3.5–6.0 LPA", "skills": "Java, SQL, Testing, OOP, Communication", "eligibility": "Degree in computer science or related field.", "description": "Learn and deliver application development and quality services for clients.", "experience": "Fresher", "application_url": "https://careers.cognizant.com/"},
    {"title": "Software Analyst", "company": "Capgemini", "location": "Bengaluru", "category": "Software Development", "salary": "₹3.8–6.5 LPA", "skills": "Python, SQL, Java, Testing, Git", "eligibility": "Engineering or computer applications graduate.", "description": "Work in agile teams on software development and digital transformation projects.", "experience": "Fresher", "application_url": "https://www.capgemini.com/careers/"},
]

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE COLLATE NOCASE,
    password_hash TEXT NOT NULL,
    education TEXT NOT NULL DEFAULT '',
    experience TEXT NOT NULL DEFAULT 'Fresher',
    application_url TEXT NOT NULL DEFAULT '',
    preferred_location TEXT NOT NULL DEFAULT 'Mysuru',
    preferred_category TEXT NOT NULL DEFAULT 'Any',
    is_admin INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS user_skills (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    skill TEXT NOT NULL COLLATE NOCASE,
    UNIQUE(user_id, skill)
);
CREATE TABLE IF NOT EXISTS jobs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    company TEXT NOT NULL,
    location TEXT NOT NULL,
    category TEXT NOT NULL,
    salary TEXT NOT NULL,
    required_skills TEXT NOT NULL,
    eligibility TEXT NOT NULL,
    description TEXT NOT NULL,
    experience TEXT NOT NULL DEFAULT 'Fresher',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS applications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    job_id INTEGER NOT NULL REFERENCES jobs(id) ON DELETE CASCADE,
    applied_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(user_id, job_id)
);
CREATE INDEX IF NOT EXISTS idx_jobs_location ON jobs(location);
CREATE INDEX IF NOT EXISTS idx_jobs_category ON jobs(category);
CREATE INDEX IF NOT EXISTS idx_skills_user ON user_skills(user_id);
"""


def get_connection(database_path: str | Path) -> sqlite3.Connection:
    """Return a configured SQLite connection with row mapping and FK support."""
    connection = sqlite3.connect(str(database_path))
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialize_database(database_path: str | Path, admin_email: str, admin_password: str) -> None:
    """Create schema and seed sample records plus a demonstrator admin account."""
    path = Path(database_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    connection = get_connection(path)
    try:
        with connection:
            connection.executescript(SCHEMA)
            job_columns = {row["name"] for row in connection.execute("PRAGMA table_info(jobs)").fetchall()}
            if "application_url" not in job_columns:
                connection.execute("ALTER TABLE jobs ADD COLUMN application_url TEXT NOT NULL DEFAULT ''")
            insert_job = """INSERT INTO jobs
                            (title, company, location, category, salary, required_skills,
                             eligibility, description, experience, application_url)
                            VALUES (:title, :company, :location, :category, :salary, :skills,
                                    :eligibility, :description, :experience, :application_url)"""
            if connection.execute("SELECT COUNT(*) FROM jobs").fetchone()[0] == 0:
                connection.executemany(insert_job, [dict(job, application_url=job.get("application_url", "")) for job in SAMPLE_JOBS])
            else:
                for job in SAMPLE_JOBS:
                    if job.get("application_url") and connection.execute(
                        "SELECT 1 FROM jobs WHERE company = ? AND title = ?",
                        (job["company"], job["title"]),
                    ).fetchone() is None:
                        connection.execute(insert_job, dict(job, application_url=job.get("application_url", "")))
            shimoga_job = next(job for job in SAMPLE_JOBS if job["location"] == "Shimoga")
            if connection.execute("SELECT 1 FROM jobs WHERE location = ? LIMIT 1", ("Shimoga",)).fetchone() is None:
                connection.execute(insert_job, dict(shimoga_job, application_url=shimoga_job.get("application_url", "")))
            admin = connection.execute("SELECT id FROM users WHERE email = ?", (admin_email,)).fetchone()
            if admin is None:
                connection.execute(
                    "INSERT INTO users (name, email, password_hash, is_admin) VALUES (?, ?, ?, 1)",
                    ("Project Administrator", admin_email, generate_password_hash(admin_password)),
                )
            else:
                connection.execute("UPDATE users SET is_admin = 1 WHERE id = ?", (admin["id"],))
    finally:
        connection.close()
 