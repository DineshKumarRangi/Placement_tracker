# 🚀 PrepTrack – Smart Placement Preparation Tracker

PrepTrack is a full-stack, role-based Django web application designed to help college students organize, manage, and track their placement preparation in one place.

It provides dedicated trackers for Data Structures & Algorithms (DSA), SQL, Core Computer Science subjects, and Aptitude, along with company applications, mock interviews, study planning, learning resources, and placement analytics.

The goal of PrepTrack is to make placement preparation more structured, measurable, and manageable for students.

---

## ✨ Key Features

### 👨‍🎓 1. Student Dashboard
- Personalized student dashboard.
- Overview of placement preparation progress.
- Track completed and pending activities.
- View upcoming tasks and announcements.
- Monitor overall placement readiness.

### 💻 2. DSA Tracker
- Track Data Structures and Algorithms topics.
- Maintain coding problem completion status.
- Organize problems by difficulty.
- Monitor topic-wise progress.
- Identify weak areas.

### 🗄️ 3. SQL Tracker
- Track SQL concepts and topics.
- Monitor practice progress.
- Maintain topic-wise completion status.
- Improve database query preparation.

### 📚 4. Core CS Subject Tracker
Track important computer science subjects:

- Database Management Systems (DBMS)
- Operating Systems (OS)
- Computer Networks (CN)
- Object-Oriented Programming (OOP)
- Software Engineering

Features include topic mastery tracking, confidence ratings, and weak-area identification.

### 🧠 5. Aptitude Tracker
- Quantitative aptitude preparation.
- Logical reasoning.
- Verbal ability.
- Topic-wise progress tracking.
- Performance monitoring.

### 🏢 6. Company Application Management
- Maintain company information.
- Track job applications.
- Manage recruitment stages.
- Monitor application status.
- Record interview rounds and results.

### 🎯 7. Mock Interview Management
- Record mock interview sessions.
- Track interview performance.
- Maintain feedback and scores.
- Identify areas for improvement.

### 📅 8. Study Planner
- Create study plans.
- Set preparation goals.
- Record study sessions.
- Monitor completed activities.
- Organize daily preparation tasks.

### 📊 9. Analytics & Reports
- Visualize preparation progress.
- Monitor topic-wise performance.
- Track company application statistics.
- Analyze interview performance.
- Export reports in CSV format.

### 🔐 10. Admin Dashboard
- Separate administrator access.
- Manage registered students.
- Manage preparation topics.
- Manage curated coding problems.
- Manage companies.
- Manage learning resources.
- Publish announcements.
- View administrative reports.

---

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Django | Backend framework |
| SQLite3 | Database |
| Django ORM | Database operations |
| HTML5 | Page structure |
| CSS3 | Styling |
| Tailwind CSS | Utility-based styling |
| JavaScript | Frontend interactions |
| Chart.js | Data visualization |
| Lucide Icons | UI icons |

---

## 🏗️ System Architecture

PrepTrack follows Django's Model-View-Template (MVT) architecture.

### 1. Overall System Architecture

```mermaid
flowchart TD
    A["User"] --> B["Django URL Router"]
    B --> C["Authentication & Authorization"]
    C --> D{"User Role"}

    D -->|Student| E["Student Dashboard"]
    D -->|Admin| F["Admin Dashboard"]

    E --> G["Preparation Trackers"]
    E --> H["Company Applications"]
    E --> I["Study Planner"]
    E --> J["Mock Interviews"]
    E --> K["Analytics"]

    F --> L["Student Management"]
    F --> M["Topic Management"]
    F --> N["Company Management"]
    F --> O["Resource Management"]
    F --> P["Announcements & Reports"]

    G --> Q["Django ORM"]
    H --> Q
    I --> Q
    J --> Q
    K --> Q
    L --> Q
    M --> Q
    N --> Q
    O --> Q
    P --> Q

    Q --> R[("SQLite Database")]
```

### 2. Django MVT Architecture

```mermaid
flowchart LR
    A["Browser"] -->|"HTTP Request"| B["URL Dispatcher"]
    B --> C["Django View"]
    C --> D["Model"]
    D <-->|"Database Operations"| E[("SQLite Database")]
    C --> F["Django Template"]
    F -->|"HTML Response"| A
```

**Architecture Components:**

- **Model:** Handles database structure and data operations.
- **View:** Handles application logic and processes requests.
- **Template:** Displays dynamic HTML pages.
- **URL Dispatcher:** Maps incoming requests to appropriate views.
- **Django ORM:** Connects application logic with the database.

### 3. Application Workflow

```mermaid
flowchart TD
    A(["Start"]) --> B["Open PrepTrack"]
    B --> C{"Registered User?"}

    C -->|No| D["Create Account"]
    C -->|Yes| E["Login"]

    D --> E
    E --> F{"Validate Credentials"}

    F -->|Invalid| G["Display Error"]
    G --> E

    F -->|Valid| H{"Check User Role"}

    H -->|Student| I["Student Dashboard"]
    H -->|Admin| J["Admin Dashboard"]

    I --> K["Track DSA, SQL, Core CS & Aptitude"]
    I --> L["Manage Company Applications"]
    I --> M["Manage Study Goals"]
    I --> N["Record Mock Interviews"]
    I --> O["View Analytics"]

    J --> P["Manage Students"]
    J --> Q["Manage Topics & Problems"]
    J --> R["Manage Companies"]
    J --> S["Manage Resources & Announcements"]
    J --> T["View Reports"]

    K --> U[("Database")]
    L --> U
    M --> U
    N --> U
    O --> U
    P --> U
    Q --> U
    R --> U
    S --> U
    T --> U
```

### 4. Database Entity Relationship Diagram

The following diagram represents the conceptual relationships between major entities in the application. Actual relationships and fields should be verified against the Django models.

```mermaid
erDiagram
    USER ||--o{ COMPANY_APPLICATION : submits
    USER ||--o{ MOCK_INTERVIEW : attends
    USER ||--o{ STUDY_SESSION : records
    USER ||--o{ STUDY_GOAL : creates
    USER ||--o{ TOPIC_PROGRESS : tracks

    COMPANY ||--o{ COMPANY_APPLICATION : receives
    COMPANY_APPLICATION ||--o{ INTERVIEW_ROUND : contains

    TOPIC ||--o{ TOPIC_PROGRESS : tracks

    USER {
        int id PK
        string username
        string email
        string role
    }

    COMPANY {
        int id PK
        string name
        string website
    }

    COMPANY_APPLICATION {
        int id PK
        int user_id FK
        int company_id FK
        string status
        date applied_date
    }

    MOCK_INTERVIEW {
        int id PK
        int user_id FK
        string interview_type
        int score
        text feedback
    }

    STUDY_SESSION {
        int id PK
        int user_id FK
        string subject
        int duration
        date session_date
    }

    STUDY_GOAL {
        int id PK
        int user_id FK
        string title
        boolean completed
    }

    TOPIC {
        int id PK
        string name
        string category
    }

    TOPIC_PROGRESS {
        int id PK
        int user_id FK
        int topic_id FK
        string status
    }

    INTERVIEW_ROUND {
        int id PK
        int application_id FK
        string round_name
        string result
    }
```

---

## 📁 Project Structure

```text
Placement_tracker/
│
├── accounts/
│   ├── models.py
│   ├── views.py
│   ├── forms.py
│   └── urls.py
│
├── analytics/
│
├── companies/
│
├── core/
│
├── dashboard/
│
├── interviews/
│
├── planner/
│
├── preparation/
│
├── resources/
│
├── preptrack/
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
│
├── templates/
│
├── static/
│
├── media/
│
├── manage.py
├── requirements.txt
└── README.md
```

---

## ⚙️ Installation & Setup

Follow these steps to run PrepTrack locally.

### 1. Clone the Repository

```bash
git clone <YOUR_REPOSITORY_URL>
cd Placement_tracker
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

### 3. Activate Virtual Environment

**Linux / macOS**

```bash
source venv/bin/activate
```

**Windows**

```bash
venv\Scripts\activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Apply Database Migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### 6. Create an Administrator Account

```bash
python manage.py createsuperuser
```

Follow the terminal instructions to create administrator credentials.

### 7. Run the Development Server

```bash
python manage.py runserver
```

### 8. Open the Application

Visit:

```text
http://127.0.0.1:8000/
```

---

## 🔗 Important Application Routes

| Module | URL |
|---|---|
| Home | `/` |
| Student Dashboard | `/dashboard/` |
| Admin Dashboard | `/dashboard/admin-portal/` |
| Admin Student Management | `/resources/admin/students/` |
| Admin Topic Management | `/resources/admin/topics/` |
| Admin Curated Problems | `/resources/admin/curated-problems/` |
| Admin Company Management | `/resources/admin/companies/` |
| Admin Resource Management | `/resources/admin/resources/` |
| Admin Announcements | `/resources/admin/announcements/` |
| Admin Reports | `/resources/admin/reports/` |
| Django Admin | `/django-admin/` |

**Note:** Administrative routes require an authorized administrator account.

---

## 🗄️ Database

PrepTrack uses SQLite3 as its development database and Django ORM for database operations.

The application manages information related to:

- User accounts and roles.
- Preparation topics and problems.
- DSA, SQL, Core CS, and Aptitude progress.
- Company applications.
- Interview rounds and mock interviews.
- Study plans and goals.
- Learning resources.
- Announcements.
