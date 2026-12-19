# Workshop Registration Portal & Telegram Bot (`Project 8`)

**Author:** Ankit  
**Stack:** Python, Django 6.1, SQLite, Django Forms / ModelForms, Django Templates, HTML5, CSS3

---

## Project Description

A full-stack Django web application where visitors can browse workshops, search by title or workshop code with paginated results, inspect workshop details, submit online registrations without signing in, receive an automatically generated 12-character registration reference (`REG-XXXXXXXX`), and check registration status at any time. Staff manage workshops and review or update registration statuses through a customized Django admin interface.

---

## Project Structure

```text
Project 8/
├── manage.py
├── requirements.txt
├── db.sqlite3                                  # Pre-populated sample database
├── portal/
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
├── static/
│   └── css/
│       └── styles.css                          # Responsive styling
├── templates/
│   ├── base.html
│   ├── 404.html
│   └── workshops/
│       ├── catalog.html
│       ├── workshop_detail.html
│       ├── register.html
│       ├── register_success.html
│       └── registration_status.html
└── workshops/
    ├── admin.py                                # Workshop & Registration admin + inline
    ├── forms.py                                # RegistrationForm & StatusLookupForm
    ├── models.py                               # Workshop & Registration models (PROTECT FK)
    ├── tests.py                                # Automated test suite
    ├── urls.py                                 # Named application routes
    ├── views.py                                # Function-based views
    ├── migrations/
    │   └── 0001_initial.py
    └── management/
        └── commands/
            └── seed_data.py                    # Demonstration data command
```

---

## Setup Instructions

1. Navigate to `Project 8`:
   ```bash
   cd "Project 8"
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run database migrations (if starting from a fresh database):
   ```bash
   python manage.py migrate
   ```
4. Seed demonstration data (8 workshops including 4 "Python" workshops and 1 closed workshop, 3 sample registrations in `Pending`, `Confirmed`, and `Cancelled` states, plus demo staff login):
   ```bash
   python manage.py seed_data
   ```
   - **Sample Staff Admin Credentials**: `admin` / `admin123`
   - **Sample Reference IDs**:
     - `REG-A7C9D2F1` (`Pending` — PY101)
     - `REG-B4E8120C` (`Confirmed` — PY201)
     - `REG-C9F03A55` (`Cancelled` — DEV150 closed workshop)

---

## Run Instructions

### Start the Django Web Portal
```bash
python manage.py runserver
```
Open `http://127.0.0.1:8000/` in your browser.

### Run Automated Tests
```bash
python manage.py test -v 2
```

---

## Application Routes

| Method | Route | Route Name | Purpose |
| :--- | :--- | :--- | :--- |
| `GET` | `/` | `workshops:catalog` | Workshop catalog, case-insensitive title/code search, and pagination (3 per page) |
| `GET` | `/?q=python&page=2` | `workshops:catalog` | Paginated search results preserving query text |
| `GET` | `/workshops/<int:pk>/` | `workshops:workshop_detail` | Detailed workshop view (`404` on unknown ID; Apply link if open) |
| `GET` | `/register/` | `workshops:register` | Empty public registration form |
| `GET` | `/register/?workshop=3` | `workshops:register` | Registration form with workshop `3` preselected |
| `POST` | `/register/` | `workshops:register` | Server-side validation, availability check, and save |
| `GET` | `/register/success/<str:registration_id>/` | `workshops:register_success` | Idempotent confirmation page displaying `REG-XXXXXXXX` |
| `GET` | `/registration-status/` | `workshops:registration_status` | Empty status lookup form |
| `POST` | `/registration-status/` | `workshops:registration_status` | Case-insensitive reference validation and status lookup |
| `GET` | `/admin/` | `admin:index` | Django admin site for staff management |

---

## Request Lifecycle Walkthrough (URL → View → Form → Model → Template)

1. **URL (`portal/urls.py` → `workshops/urls.py`)**: Incoming request matches a named route (e.g., `/register/` routes to `views.register_view`).
2. **View (`workshops/views.py`)**: Reads `request.GET` / `request.POST`, instantiates `RegistrationForm` or queries `Workshop` / `Registration` via Django ORM.
3. **Form (`workshops/forms.py`)**: Validates required fields, email format, phone digits, and confirms the selected workshop still has `registration_open=True`. Invalid submissions re-render the form with bound values preserved.
4. **Model (`workshops/models.py`)**: `Registration.save()` enforces `status="Pending"`, generates a unique `REG-XXXXXXXX` reference via `secrets.token_hex(4).upper()`, and persists to SQLite with `on_delete=models.PROTECT` protecting workshops that have registrations.
5. **Template (`templates/workshops/*.html`)**: Uses `{% extends "base.html" %}` and named `{% url %}` tags to render HTML styled with `static/css/styles.css`. Valid `POST` submissions follow the Post/Redirect/Get (PRG) pattern to `/register/success/<registration_id>/` so refreshing does not create duplicate records.
