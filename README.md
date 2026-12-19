# Local Job and Skill Gap Finder

A complete Flask + SQLite college project that helps students explore Karnataka job listings, compare their current skills with job requirements, and follow free learning resources for missing skills.

## Features

- Student registration, login and logout with Werkzeug password hashing and session-based authentication.
- Secure form submissions with session-backed CSRF tokens, input validation, and parameterized SQLite queries.
- Profile for education, experience, technical skills, preferred Karnataka location and job category.
- Search and filter local job listings by title, company, skill, location and category.
- Real skill comparison with matched skills, missing skills and match percentage for each job.
- Personalized job recommendations; matching skills determine the displayed percentage, while preferred location/category improve recommendation ordering.
- Free learning links for common missing skills and a saved-interest/application tracker.
- Admin overview, user management, and add/edit/delete controls for job listings.
- Responsive Bootstrap 5 interface with mobile sidebar, progress visualizations and icons.
- Seeded sample opportunities in Mysuru, Bengaluru, Shimoga, Mandya, Hassan, Hubballi and Mangaluru.

## Requirements

- Python 3.10 or later
- Visual Studio Code (recommended)
- Internet access for the Bootstrap 5, Bootstrap Icons and font CDN assets. The Flask app, database, matching logic and sample listings run locally without paid APIs or API keys.

## Setup in VS Code (Windows PowerShell)

1. Open this project folder in VS Code.
2. Open **Terminal → New Terminal** and create a virtual environment:

   ```powershell
   py -m venv .venv
   ```

3. Activate the environment:

   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```

   If PowerShell blocks activation, use the one-terminal-session option below or allow scripts for the current user according to your machine's policy.

4. Install dependencies:

   ```powershell
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```

5. (Optional) Set a persistent secret key for signed sessions. For local demos, the app generates a random key automatically when `SECRET_KEY` is not set. A custom key keeps sessions valid across restarts:

   ```powershell
   $env:SECRET_KEY = "replace-this-with-a-long-random-value"
   ```

6. Initialize the database and sample data. Database setup runs automatically when the app starts. To initialize it explicitly without starting the web server:

   ```powershell
   python -c "from app import app; print('Database initialized at:', app.config['DATABASE'])"
   ```

7. Start the Flask application:

   ```powershell
   python app.py
   ```

8. Open **http://127.0.0.1:5000** in a browser.

### One-terminal-session option

If virtual-environment activation is restricted by PowerShell, run commands through the environment's Python executable:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

## Demo accounts

The first run seeds an administrator account:

- **Email:** `admin@localfinder.in`
- **Password:** `Admin@12345`

Change these defaults before using the project beyond a classroom demonstration by setting `ADMIN_EMAIL` and `ADMIN_PASSWORD` before the first database initialization. The administrator credentials are only used to create the initial admin record; changing environment values later does not reset an existing password.

Students can create their own account through **Create account**. Their passwords are stored as secure hashes, never as plain text.

## Database and configuration

- Default SQLite file: `instance/job_finder.sqlite3`
- Set `DATABASE_PATH` to use another database file.
- Set `SECRET_KEY` to a long, random value for a stable session key.
- Set `ADMIN_EMAIL` / `ADMIN_PASSWORD` before first initialization to customize the seeded admin.
- The database schema and seed records are managed by `database.py` and initialized automatically on startup. Existing records are preserved; sample jobs are seeded only when the jobs table is empty.

## How matching works

Each job's comma-separated required skills are normalized case-insensitively and compared with the skills saved in the student's profile. The displayed score is:

`(number of matching required skills / total required skills) × 100`

The job page shows the exact matching and missing skills. Preferred location and category are used only as recommendation tie-breakers, so the percentage remains an honest skill-only score. Update skills in **My profile** to refresh recommendations.

## Run the automated tests

With the virtual environment active:

```powershell
python -m unittest -v
```

Tests use an isolated temporary SQLite database and cover registration, authentication, matching, filtering, applications, and admin listing management.

## Project structure

```text
app.py                 Flask routes, authentication, matching and validation
 database.py           SQLite schema, seed listings and admin initialization
 requirements.txt      Python dependencies
 templates/             Jinja pages (student and admin)
   admin/               Admin dashboard, job form and user management
 static/css/style.css   Responsive application styles
 static/js/app.js       Sidebar, password visibility and confirmation behavior
 tests.py               Automated integration tests
 instance/               Automatically created local SQLite database
```

## Troubleshooting

- **`py` is not recognized:** install Python from python.org and enable the Python launcher, or use `python -m venv .venv`.
- **Port 5000 is already in use:** stop the other local server, or start with `flask --app app run --port 5001` and open `http://127.0.0.1:5001`.
- **Styles or icons are missing:** confirm the browser can access the jsDelivr CDN; the app's Python backend does not depend on a CDN.
- **Forgot the demo admin password:** for a fresh demo database only, stop the app, remove `instance/job_finder.sqlite3`, set new admin environment variables, then start again. This resets all local demo data.
