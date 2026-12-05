# internship-system

Lab 05 for DTI412 Special Topic in Application Development (Django Authentication, Access Control and Security).

It is a small Smart Internship Management System built with Django 5.2. What it has so far:

- A custom user model `accounts.CustomUser` based on `AbstractUser`, with two extra fields: `student_id` and `faculty`. `AUTH_USER_MODEL` was set before the first migration.
- Login and logout with Django sessions, and a dashboard that needs a login.
- Three groups: Student, Lecturer and Admin. `/lecturer/` gives 403 Forbidden to anyone who is not a Lecturer or a superuser.
- `SECRET_KEY` and `DEBUG` are read from `.env` using python-dotenv. `.env`, `venv/` and `db.sqlite3` are in `.gitignore`.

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
| `/admin/` | staff and superuser |

## Tests

```bash
python manage.py test accounts
```
