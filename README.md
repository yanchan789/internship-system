# internship-system

Lab 05 for DTI412 Special Topic in Application Development (Django Authentication, Access Control and Security).

It is a small Smart Internship Management System built with Django 5.2. What it has so far:

- A custom user model `accounts.CustomUser` based on `AbstractUser`, with two extra fields: `student_id` and `faculty`. `AUTH_USER_MODEL` was set before the first migration.
- Login and logout with Django sessions, and a dashboard that needs a login.
- Three groups: Student, Lecturer and Admin. `/lecturer/` gives 403 Forbidden to anyone who is not a Lecturer or a superuser.
- `SECRET_KEY` and `DEBUG` are read from `.env` using python-dotenv. `.env`, `venv/` and `db.sqlite3` are in `.gitignore`.

Team challenges (A to D):

- A: `/profile/` shows username, email, student ID, faculty and role. Guests are sent to the login page.
- B: `/register/` uses a `UserCreationForm` subclass with student ID and faculty. New users join the Student group and are logged in.
- C: `/dashboard/` changes by role. Students see My Requests, lecturers see a Review Queue, admins see User Controls.
- D: `InternshipRequest` model (student, company_name, position, status). Students send requests, lecturers approve or reject them, and admins manage every record in Django admin.

## How to run

```bash
python3 -m venv venv
source venv/bin/activate            # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                # put your own SECRET_KEY in it
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Make the groups once in `python manage.py shell`:

```python
from django.contrib.auth.models import Group
for name in ("Student", "Lecturer", "Admin"):
    Group.objects.get_or_create(name=name)
```

## Pages

| URL | Who can open it |
| --- | --- |
| `/login/` | everyone |
| `/logout/` | logs the user out and goes back to login |
| `/dashboard/` | any logged-in user |
| `/lecturer/` | Lecturer group or superuser (others get 403) |
| `/profile/` | any logged-in user |
| `/register/` | guests (new student account) |
| `/requests/new/` | Student group |
| `/requests/<id>/review/` | Lecturer or Admin, POST only |
| `/admin/` | staff and superuser |

## Tests

```bash
python manage.py test accounts
```
