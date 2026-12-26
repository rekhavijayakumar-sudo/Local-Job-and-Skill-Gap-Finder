"""Integration tests for the Local Job and Skill Gap Finder."""

import re
import tempfile
import unittest
from pathlib import Path

from app import create_app, learning_courses


class JobFinderIntegrationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.database_path = str(Path(self.temp_dir.name) / "test.sqlite3")
        self.app = create_app({
            "TESTING": True,
            "SECRET_KEY": "test-secret-key",
            "DATABASE": self.database_path,
            "ADMIN_EMAIL": "admin@test.local",
            "ADMIN_PASSWORD": "AdminPassword123",
        })
        self.client = self.app.test_client()

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def test_learning_courses_include_requested_platforms(self) -> None:
        courses = learning_courses("Python", {"title": "Python course", "url": "https://example.com/python"})
        sources = {course["source"] for course in courses}
        self.assertTrue({
            "SWAYAM",
            "NPTEL",
            "Great Learning",
            "Infosys Springboard",
            "Coursera",
            "YouTube",
        }.issubset(sources))
        self.assertIn("youtube.com/results", "\n".join(course["url"] for course in courses))

    def test_real_company_jobs_include_careers_links(self) -> None:
        with self.app.app_context():
            from database import get_connection
            connection = get_connection(self.database_path)
            try:
                infosys = connection.execute(
                    "SELECT application_url FROM jobs WHERE company = ?",
                    ("Infosys",),
                ).fetchone()
            finally:
                connection.close()
        self.assertIsNotNone(infosys)
        self.assertIn("careers.infosys.com", infosys["application_url"])

    def csrf(self, response) -> str:
        match = re.search(rb'name="csrf_token" value="([^"]+)"', response.data)
        self.assertIsNotNone(match, "CSRF token should be present in forms")
        return match.group(1).decode()

    def register_and_login(self) -> None:
        page = self.client.get("/register")
        response = self.client.post("/register", data={
            "csrf_token": self.csrf(page),
            "name": "Asha Student",
            "email": "asha@example.com",
            "password": "StudentPass123",
            "confirm_password": "StudentPass123",
        }, follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"My profile", response.data)

    def test_registration_profile_matching_and_dashboard(self) -> None:
        self.register_and_login()
        page = self.client.get("/profile")
        response = self.client.post("/profile", data={
            "csrf_token": self.csrf(page),
            "education": "Bachelor's degree",
            "experience": "Fresher",
            "preferred_location": "Mysuru",
            "preferred_category": "Software Development",
            "skills": "Python, SQL, python, Git",
        }, follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Profile saved", response.data)
        dashboard = self.client.get("/dashboard")
        self.assertEqual(dashboard.status_code, 200)
        self.assertIn(b"Top job matches", dashboard.data)
        job_page = self.client.get("/jobs")
        self.assertIn(b"Junior Python Developer", job_page.data)
        self.assertIn(b"75%", job_page.data)

    def test_registered_user_can_log_in_with_same_credentials(self) -> None:
        self.register_and_login()
        login_client = self.app.test_client()
        login_page = login_client.get("/login")
        response = login_client.post("/login", data={
            "csrf_token": self.csrf(login_page),
            "email": "asha@example.com",
            "password": "StudentPass123",
        }, follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"My profile", response.data)
        self.assertIn(b"Welcome back, Asha!", response.data)

    def test_job_filters_and_application_are_functional(self) -> None:
        self.register_and_login()
        filtered = self.client.get("/jobs?location=Bengaluru&category=Data+%26+Analytics")
        self.assertEqual(filtered.status_code, 200)
        self.assertIn(b"Business Data Analyst", filtered.data)
        self.assertNotIn(b"Mysuru Digital Labs", filtered.data)
        shimoga_jobs = self.client.get("/jobs?location=Shimoga")
        self.assertEqual(shimoga_jobs.status_code, 200)
        self.assertIn(b"Junior Software Developer", shimoga_jobs.data)
        self.assertIn(b"Shimoga", shimoga_jobs.data)
        with self.app.app_context():
            from database import get_connection
            connection = get_connection(self.database_path)
            try:
                job_id = connection.execute("SELECT id FROM jobs WHERE title = ?", ("Junior Python Developer",)).fetchone()[0]
            finally:
                connection.close()
        detail = self.client.get(f"/jobs/{job_id}")
        applied = self.client.post(f"/jobs/{job_id}/apply", data={"csrf_token": self.csrf(detail)}, follow_redirects=True)
        self.assertEqual(applied.status_code, 200)
        self.assertIn(b"Interest recorded", applied.data)

    def test_shimoga_sample_job_is_added_to_existing_database(self) -> None:
        from database import get_connection, initialize_database

        connection = get_connection(self.database_path)
        try:
            connection.execute("DELETE FROM jobs WHERE location = ?", ("Shimoga",))
            connection.commit()
        finally:
            connection.close()

        initialize_database(self.database_path, "admin@test.local", "AdminPassword123")

        connection = get_connection(self.database_path)
        try:
            shimoga_jobs = connection.execute(
                "SELECT title FROM jobs WHERE location = ?", ("Shimoga",)
            ).fetchall()
        finally:
            connection.close()
        self.assertEqual([job["title"] for job in shimoga_jobs], ["Junior Software Developer"])

    def test_admin_can_manage_jobs_and_users(self) -> None:
        page = self.client.get("/login")
        response = self.client.post("/login", data={
            "csrf_token": self.csrf(page),
            "email": "admin@test.local",
            "password": "AdminPassword123",
        }, follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Project overview", response.data)
        page = self.client.get("/admin/jobs/new")
        response = self.client.post("/admin/jobs/new", data={
            "csrf_token": self.csrf(page),
            "title": "Test Support Engineer", "company": "Example Co", "location": "Mysuru",
            "category": "IT Support", "salary": "₹3–4 LPA", "required_skills": "Networking, Windows",
            "eligibility": "Diploma or degree", "description": "Provide helpful support.", "experience": "Fresher",
        }, follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Test Support Engineer", response.data)
        with self.app.app_context():
            from database import get_connection
            connection = get_connection(self.database_path)
            try:
                job_id = connection.execute("SELECT id FROM jobs WHERE title = ?", ("Test Support Engineer",)).fetchone()[0]
            finally:
                connection.close()
        edit_page = self.client.get(f"/admin/jobs/{job_id}/edit")
        edited = self.client.post(f"/admin/jobs/{job_id}/edit", data={
            "csrf_token": self.csrf(edit_page),
            "title": "Updated Support Engineer", "company": "Example Co", "location": "Mysuru",
            "category": "IT Support", "salary": "₹3–4 LPA", "required_skills": "Networking, Windows",
            "eligibility": "Diploma or degree", "description": "Provide helpful support.", "experience": "Fresher",
        }, follow_redirects=True)
        self.assertIn(b"Updated Support Engineer", edited.data)
        page = self.client.get("/admin")
        deleted = self.client.post(f"/admin/jobs/{job_id}/delete", data={"csrf_token": self.csrf(page)}, follow_redirects=True)
        self.assertIn(b"Job listing deleted", deleted.data)
        self.assertNotIn(b"Updated Support Engineer", deleted.data)

        student = self.app.test_client()
        register_page = student.get("/register")
        student.post("/register", data={
            "csrf_token": self.csrf(register_page), "name": "Managed Student",
            "email": "managed@example.com", "password": "StudentPass123",
            "confirm_password": "StudentPass123",
        })
        users_page = self.client.get("/admin/users")
        self.assertIn(b"managed@example.com", users_page.data)
        with self.app.app_context():
            from database import get_connection
            connection = get_connection(self.database_path)
            try:
                user_id = connection.execute("SELECT id FROM users WHERE email = ?", ("managed@example.com",)).fetchone()[0]
            finally:
                connection.close()
        deleted_user = self.client.post(
            f"/admin/users/{user_id}/delete",
            data={"csrf_token": self.csrf(users_page)},
            follow_redirects=True,
        )
        self.assertIn(b"User account deleted", deleted_user.data)
        self.assertNotIn(b"managed@example.com", deleted_user.data)

    def test_authentication_and_csrf_protection(self) -> None:
        self.assertEqual(self.client.get("/dashboard").status_code, 302)
        self.assertEqual(self.client.post("/login", data={"email": "x", "password": "y"}).status_code, 400)
        page = self.client.get("/login")
        bad_login = self.client.post("/login", data={
            "csrf_token": self.csrf(page), "email": "admin@test.local", "password": "wrong-password",
        })
        self.assertEqual(bad_login.status_code, 200)
        self.assertIn(b"Email or password is incorrect", bad_login.data)


if __name__ == "__main__":
    unittest.main(verbosity=2)
