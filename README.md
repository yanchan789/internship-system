# Smart Internship Management System

DTI412 Special Topic in Application Development — **Lab 05: Django Authentication, Access Control & Security**.

A Django 5.2 project that demonstrates:

- **Custom User Model** — `accounts.CustomUser` (extends `AbstractUser`, adds `student_id` and `faculty`), set as `AUTH_USER_MODEL` before the first migration.
- **Session authentication** — login, logout and a `@login_required` dashboard.
- **Role-Based Access Control** — Django Groups `Student`, `Lecturer`, `Admin`; `/lecturer/` raises `PermissionDenied` (HTTP 403) for anyone who is not a Lecturer or superuser.
- **Secret protection** — `SECRET_KEY` and `DEBUG` are loaded from `.env` with `python-dotenv`; `.env`, `venv/` and `db.sqlite3` are git-ignored.

## Setup

```bash
python3 -m venv venv
source venv/bin/activate            # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                # then set your own SECRET_KEY
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Create the role groups once (Django shell):

```python
from django.contrib.auth.models import Group
for name in ("Student", "Lecturer", "Admin"):
    Group.objects.get_or_create(name=name)
```

## URLs

| URL | Access |
| --- | --- |
| `/login/` | Public login form (Django `AuthenticationForm`) |
| `/logout/` | Ends the session, redirects to login |
| `/dashboard/` | Any authenticated user |
| `/lecturer/` | `Lecturer` group or superuser — others get **403 Forbidden** |
| `/admin/` | Staff / superuser (manage users, groups, roles) |

## Tests

```bash
python manage.py test accounts
```
