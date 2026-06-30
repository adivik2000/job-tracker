# Job Tracker

A full-stack application for tracking job applications, companies, and interview progress. Users can log applications, attach companies, record interview rounds, and review analytics about their search.

---

## Tech Stack

| Layer     | Technology |
|-----------|------------|
| Backend   | Flask, Flask-RESTful, Flask-Security-Too |
| Auth      | JWT (Flask-JWT-Extended) with access + refresh tokens |
| Database  | SQLAlchemy ORM, SQLite |
| Tasks     | Celery + Redis (follow-up reminders and cold-application digests) |
| Mail      | Flask-Mail |
| Frontend  | Vue 3, Pinia, Vue Router |
| Styling   | Tailwind CSS v4 |

---

## Project Structure

```
job-tracker/
├── backend/
│   ├── app.py              # Flask app factory and extension setup
│   ├── config.py           # Local config for Flask, JWT, Redis, Mail
│   ├── database.py         # Shared SQLAlchemy instance
│   ├── workers.py          # Celery instance + ContextTask
│   ├── tasks.py            # Reminder and digest email jobs
│   ├── seed.py             # Seeds the demo role and account
│   ├── openapi.yml         # OpenAPI 3.0 spec for the backend API
│   ├── models/             # User, Role, Company, Application, InterviewRound
│   ├── resources/          # Flask-RESTful API resources
│   │   ├── auth.py         # /apiregister, /apilogin, /api/refresh
│   │   ├── applications.py # Application CRUD and filtering
│   │   ├── companies.py    # Company CRUD
│   │   ├── interviews.py   # Interview round CRUD
│   │   └── analytics.py    # Funnel, source, and cold-application analytics
│   └── local_run.sh        # Starts Redis, Celery, and Flask in one command
└── frontend/
    ├── src/
    │   ├── api/            # Axios instance with JWT interceptor
    │   ├── stores/         # Pinia stores for auth, applications, companies, toast
    │   ├── router/         # Route guards for auth-protected pages
    │   ├── components/     # Shared UI pieces
    │   └── views/          # Page-level screens
    └── local_run.sh        # npm run dev
```

---

## Setup

### Backend

```bash
cd backend

# Create a virtual environment and install dependencies
uv venv
uv pip install -r requirements.txt

# Seed the demo user and sample data
python seed.py

# Start Redis, Celery worker, and Flask in one command
./local_run.sh
```

Flask runs on **http://localhost:8000**

Default demo account: `demo@jobtracker.local` / `demo123`

### Frontend

```bash
cd frontend
npm install
./local_run.sh
```

Vue dev server runs on **http://localhost:5173**

### Mail catcher

The backend sends reminder emails to a local SMTP server on port **1025**. Use MailPit, MailHog, or any local SMTP catcher if you want to inspect emails during development.

---

## API Reference

Import `backend/openapi.yml` into Postman, Swagger UI, or ReDoc to browse the API.

The backend uses JWT access and refresh tokens. After login, send the access token as:

```http
Authorization: Bearer <access_token>
```

---

## Features

### Application Tracking

- [x] Register and login with JWT
- [x] Log job applications with company, role, source, stage, dates, and notes
- [x] View and filter applications by stage or source
- [x] Edit and delete applications
- [x] Track cold applications that have not been updated for 7+ days

### Company and Interview Tracking

- [x] Create and manage companies separately from applications
- [x] Add multiple interview rounds to one application
- [x] Update interview round type, date, notes, and outcome
- [x] Delete interview rounds when needed

### Analytics and Automation

- [x] View stage funnel analytics
- [x] See source breakdowns and response rates
- [x] Flag applications that are going cold
- [x] Receive daily follow-up reminder emails
- [x] Receive weekly cold-application digest emails

### Technical

- [x] JWT access + refresh token flow
- [x] Axios interceptor for attaching the bearer token
- [x] Route guards for authenticated pages
- [x] Celery background jobs for reminders and digests
- [x] OpenAPI spec for the backend API
- [x] Structured logging and SQLAlchemy-based data access