# internship-system

Smart Internship Management System for DTI412 Special Topic in Application Development. It started in Lab 05 (Django authentication and access control) and Lab 06 adds a REST API with Django REST Framework.

## Lab 05: login and roles

- A custom user model `accounts.CustomUser` based on `AbstractUser`, with two extra fields: `student_id` and `faculty`. `AUTH_USER_MODEL` was set before the first migration.
- Login and logout with Django sessions, and a dashboard that needs a login.
- Three groups: Student, Lecturer and Admin. `/lecturer/` gives 403 Forbidden to anyone who is not a Lecturer or a superuser.
- `SECRET_KEY` and `DEBUG` are read from `.env` using python-dotenv. `.env`, `venv/` and `db.sqlite3` are in `.gitignore`.
- Team challenges A to D: profile page, registration, a dashboard that changes by role, and the `InternshipRequest` model that students send and lecturers approve or reject.

## Lab 06: REST API

- `rest_framework` is installed and added to `INSTALLED_APPS`.
- `InternshipRequest` now has `start_date` and `end_date`.
- `internships/serializers.py` has `InternshipRequestSerializer` (a `ModelSerializer`).
- `internships/views_apiview.py` has the list endpoint written by hand with `APIView` (`get()` and `post()`).
- `internships/views.py` has the same thing with generic views: `ListCreateAPIView` and `RetrieveUpdateDestroyAPIView`.
- `/api-auth/` gives the login for the DRF Browsable API.

| Method | URL | What it does | Status |
| --- | --- | --- | --- |
| GET | `/api/v1/internships/` | list requests | 200 |
| POST | `/api/v1/internships/` | make a new request | 201, or 400 if the data is wrong |
| GET | `/api/v1/internships/<id>/` | one request | 200, or 404 |
| PUT / PATCH | `/api/v1/internships/<id>/` | update a request | 200 |
| DELETE | `/api/v1/internships/<id>/` | delete a request | 204 |

The API needs a logged-in user, because a new request is saved with `student=request.user`. In Postman use Basic Auth. A student only gets their own requests. Lecturers and admins can read the requests they review, and only the owner or an admin can change or delete one.

Advanced challenges:

- A: `student` is a nested object with `username`, `email` and `role` instead of the raw id.
- B: `/api/v1/internships/?status=APPROVED` filters the list by status.
- C: `validate()` in the serializer gives 400 when `start_date` is not earlier than `end_date`.

`postman/DTI412-Lab06.postman_collection.json` has all the requests. After importing it, set the collection variables `username` and `password` to a user from your own database.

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
| `/api/v1/internships/` | any logged-in user (JSON API) |
| `/api-auth/login/` | login for the Browsable API |

## Tests

```bash
python manage.py test
```
