# OOP Final Project — Student Portal

A responsive Django student portal for managing student accounts, subjects, grades, and assessments. The design is inspired by the supplied portal references while using an original, polished interface.

## Run locally

1. Install Python 3.11+ from [python.org](https://www.python.org/downloads/), ensuring **Add Python to PATH** is selected.
2. Open a terminal in `C:\student_portal` and run:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
py manage.py migrate
py manage.py seed_portal
py manage.py runserver
```

Open `http://127.0.0.1:8000`.

## Included accounts

| Role | Sign-in | Password |
|---|---|---|
| Administrator | `admin` | `Admin@12345` |
| Sample student | `2026-0001` | `Student@123` |

Go to `/admin/` to manage students, courses, enrollments, and assessments. Change the default administrator password as soon as you deploy.

## Publish

This project is production-oriented: it uses WhiteNoise for static files and Gunicorn through the included `Procfile`.

Before deploying, set `SECRET_KEY`, `DEBUG=False`, and `ALLOWED_HOSTS` based on `.env.example`, then run:

```powershell
py manage.py migrate
py manage.py seed_portal
py manage.py collectstatic --noinput
```

SQLite is configured for simplicity and school-project deployments. For a high-traffic deployment, swap `DATABASES` in `oop_portal/settings.py` for MySQL or PostgreSQL.

### PythonAnywhere

1. Push this folder to GitHub, then clone it in a PythonAnywhere Bash console.
2. Create a Python 3.11 virtual environment and run `pip install -r requirements.txt`.
3. Run `python manage.py migrate`, `python manage.py seed_portal`, and `python manage.py collectstatic --noinput`.
4. Create a **Manual Configuration** web app, set its virtualenv, and configure `/static/` to point to the `staticfiles` folder.
5. Copy and customize `pythonanywhere_wsgi.py.example` into the WSGI file linked on the PythonAnywhere Web tab, then reload the app.
