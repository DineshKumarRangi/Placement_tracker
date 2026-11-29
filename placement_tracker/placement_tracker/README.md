# Placement Tracker (Django)

Track prep tasks, practice problems and company applications. Each user sees only their own data.

## Run
    python -m venv venv && source venv/bin/activate   # Windows: venv\Scripts\activate
    pip install -r requirements.txt
    python manage.py makemigrations tracker
    python manage.py migrate
    python manage.py runserver
Open http://127.0.0.1:8000 and sign up. Admin: `python manage.py createsuperuser`, then /admin/.
