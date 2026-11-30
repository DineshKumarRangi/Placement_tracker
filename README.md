# PrepTrack – Smart Placement Preparation Tracker

PrepTrack is a full-stack, role-based Django web application designed to help college students organize their placement preparation, track DSA & Core CS progress, manage company applications, log mock interviews, and monitor placement readiness with real-time analytics.

## Tech Stack

- **Backend:** Python, Django 6.1 (MVT architecture)
- **Database:** SQLite3 (Django ORM)
- **Frontend:** Django Templates, HTML5, Tailwind CSS, Vanilla JavaScript
- **Charts & Icons:** Chart.js 4, Lucide Icons
- **Authentication:** Django Session Authentication with Role-Based Access Control (`Student` & `Admin`)

## Project Architecture

```text
Placement_tracker/
├── preptrack/      # Project settings, root URLs, WSGI/ASGI
├── core/           # Shared TimeStampedModel, RBAC decorators, readiness & streak services, seed_data
├── accounts/       # Custom User, StudentProfile, Goal CRUD, Auth views
├── dashboard/      # Student & Admin dashboards with live Chart.js metrics
├── preparation/    # DSA Problem Tracker, Core CS Subjects, Aptitude Log
├── companies/      # Company drives, Kanban Application board, Interview rounds
├── interviews/     # Mock Interviews & PDF Resume Readiness Tracker
├── planner/        # Daily/Weekly Study Planner, In-app & Email reminders
├── analytics/      # Date-filtered Analytics & CSV/Print reports
├── resources/      # Student Resources/Notices + Full Admin Portal
├── templates/      # Reusable base layouts, sidebar, partials, app templates
└── static/         # Custom CSS and JavaScript helpers
```

## Quick Start

1. **Activate virtual environment** (or create one and install dependencies):
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

2. **Apply database migrations:**
   ```bash
   python manage.py migrate
   ```

3. **Seed sample development data (optional):**
   ```bash
   python manage.py seed_data
   ```
   This creates:
   - **Admin:** `admin` / `admin1234`
   - **Students:** `aarav` / `student1234`, `priya` / `student1234`

4. **Run the development server:**
   ```bash
   python manage.py runserver
   ```
   Open [http://127.0.0.1:8000/](http://127.0.0.1:8000/) in your browser.

5. **Run the full test suite:**
   ```bash
   python manage.py test
   ```

## Application Routes

| App | Route | Description | Access |
| :--- | :--- | :--- | :--- |
| `core` | `/` | Landing page or role-based dashboard redirect | Public |
| `accounts` | `/accounts/register/` | Student registration | Public |
| `accounts` | `/accounts/login/` | Login (Student & Admin) | Public |
| `accounts` | `/accounts/logout/` | Sign out (POST) | Authenticated |
| `accounts` | `/accounts/profile/` | Student academic & placement profile | Student |
| `accounts` | `/accounts/password/` | Change password | Authenticated |
| `accounts` | `/accounts/password-reset/` | Request password reset email | Public |
| `accounts` | `/accounts/goals/` | Preparation goals CRUD | Student |
| `accounts` | `/accounts/projects/` | Student project portfolio CRUD | Student |
| `dashboard` | `/dashboard/` | Student dashboard & Chart.js overview | Student |
| `dashboard` | `/dashboard/admin-portal/` | Admin portal overview | Admin |
| `preparation` | `/prep/dsa/` | DSA problem tracker (search, filter, sort, paginate) | Student |
| `preparation` | `/prep/sql/` | SQL preparation tracker & query notes | Student |
| `preparation` | `/prep/subjects/` | Core CS subject progress & weak-topic detection | Student |
| `preparation` | `/prep/aptitude/` | Aptitude practice logs & accuracy chart | Student |
| `preparation` | `/prep/weak-topics/` | Weak topics, revision queues & revision history | Student |
| `companies` | `/companies/` | 7-stage Kanban application board & deadline calendar | Student |
| `companies` | `/companies/<id>/` | Application details, stage history & interview rounds | Student |
| `interviews` | `/interviews/mocks/` | Mock interview tracker & score analytics | Student |
| `interviews` | `/interviews/resumes/` | PDF resume versions & 9-point readiness checklist | Student |
| `interviews` | `/interviews/resumes/<id>/download/` | Ownership-checked PDF download | Owner / Admin |
| `planner` | `/planner/` | Weekly study planner, recurring tasks & reminders | Student |
| `planner` | `/planner/sessions/` | Focused study sessions & time tracking | Student |
| `planner` | `/planner/send-reminders/` | Send email reminder digest | Student |
| `analytics` | `/analytics/` | Date-filtered analytics & print-friendly report | Student |
| `analytics` | `/analytics/export/csv/` | Downloadable CSV preparation report | Student |
| `resources` | `/resources/` | Curated resources & placement announcements | Student |
| `resources` | `/resources/admin/students/` | Manage students & activate/deactivate | Admin |
| `resources` | `/resources/admin/topics/` | Manage DSA, subject topics & aptitude categories | Admin |
| `resources` | `/resources/admin/curated-problems/` | Curate coding problem sets | Admin |
| `resources` | `/resources/admin/companies/` | Publish official company drives & eligibility | Admin |
| `resources` | `/resources/admin/resources/` | Manage learning resources | Admin |
| `resources` | `/resources/admin/announcements/` | Post targeted announcements | Admin |
| `resources` | `/resources/admin/reports/` | Batch/branch placement reports & CSV export | Admin |
| `resources` | `/resources/admin/settings/` | Admin profile & secure admin provisioning | Admin |

