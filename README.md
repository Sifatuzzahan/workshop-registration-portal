# Workshop Registration Portal

**A project by:** SIFATUZZAHAN

## About the project

A small Django website for a training centre. Visitors can browse workshops, search them,
open a details page and apply without making an account. After applying they get a reference
like `REG-A7C9D2F1` which they can use later to check the status of their registration.
Staff manage workshops and registrations from the Django admin.

Built with Django, SQLite, ModelForms, Django templates, HTML and CSS.

## Setup

You need Python 3.10 or newer.

```
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # Mac / Linux
pip install -r requirements.txt
```

The repo already contains a `db.sqlite3` with demo data, so the next step is optional.
To build the database from scratch instead (delete `db.sqlite3` first):

```
python manage.py migrate
python manage.py seed_demo
python manage.py createsuperuser
```

`seed_demo` adds 8 workshops (4 with "Python" in the title, 1 with registration closed)
and 3 registrations (Pending, Confirmed, Cancelled). It can be run more than once safely.
The sample `db.sqlite3` also has one extra registration that I made while testing the form.

## Run

```
python manage.py runserver
```

Open http://127.0.0.1:8000/ for the site and http://127.0.0.1:8000/admin/ for the admin.
Admin login in the sample database: `admin` / `admin12345`.

Run the tests with `python manage.py test`.

To see the custom 404 page instead of Django's debug page, turn debug off and start the
server with `--insecure`:

```
set DJANGO_DEBUG=0                       (Windows cmd)
$env:DJANGO_DEBUG="0"                    (Windows PowerShell)
export DJANGO_DEBUG=0                    (Mac / Linux)

python manage.py runserver --insecure
```

## Routes

| Method | URL | Name | What it does |
|---|---|---|---|
| GET | `/` | `workshop_list` | Catalog with search (`?q=`) and pagination (`?page=`) |
| GET | `/workshops/<int:pk>/` | `workshop_detail` | One workshop's details |
| GET | `/register/` | `register` | Empty registration form (`?workshop=3` preselects a workshop) |
| POST | `/register/` | `register` | Validates and saves a registration |
| GET | `/register/success/<registration_id>/` | `registration_success` | Confirmation page |
| GET | `/registration-status/` | `registration_status` | Empty status form |
| POST | `/registration-status/` | `registration_status` | Looks up a registration ID |
| GET | `/admin/` | | Django admin |

## Project structure

```
manage.py
requirements.txt
db.sqlite3                  sample database
portal/                     project settings and root urls
workshops/                  the app
    models.py               Workshop and Registration
    forms.py                registration form and status lookup form
    views.py                catalog, details, register, confirmation, status
    urls.py                 app routes
    admin.py                admin configuration
    tests.py                automated tests
    templates/workshops/    html templates
    static/workshops/       css
    management/commands/    seed_demo command
templates/404.html          custom "Page not found" page
screenshots/                screenshots of the project
```

## Notes

- Registration IDs are `REG-` plus 8 random uppercase hex characters. The model checks
  that the ID is unused before saving, and the database column is unique as a backup.
- A workshop cannot be deleted while it has registrations (`on_delete=PROTECT`).
- Only open workshops are listed in the registration form, and availability is checked
  again when the form is submitted.
- After a successful registration the user is redirected to the confirmation page, so
  refreshing it does not create a second registration.

## Screenshots

### 1. Workshop catalog

Homepage showing three workshops per page, with the search box, registration status and
the Previous / Next navigation.

<img src="screenshots/01_catalog_page1.png" alt="Workshop catalog" width="800">

### 2. Search

Searching for `python` shows matching workshops across several pages.

<img src="screenshots/02_search_python_page1.png" alt="Search results, page 1" width="800">

The search text stays active on page 2.

<img src="screenshots/03_search_python_page2.png" alt="Search results, page 2" width="800">

Searching by workshop code.

<img src="screenshots/04_search_by_code.png" alt="Search by workshop code" width="800">

Message shown when nothing matches.

<img src="screenshots/05_search_no_results.png" alt="No search results" width="800">

### 3. Workshop details

A workshop with registration open, with the "Apply for this workshop" link.

<img src="screenshots/06_workshop_details_opened.png" alt="Workshop details, registration open" width="800">

A workshop with registration closed.

<img src="screenshots/07_workshop_details_closed.png" alt="Workshop details, registration closed" width="800">

### 4. Registration form

Opened from the "Apply" link, with the workshop already selected.

<img src="screenshots/08_register_form_preselected.png" alt="Registration form with workshop preselected" width="800">

Invalid submission: error messages are shown and the entered values are kept.

<img src="screenshots/09_register_form_errors.png" alt="Registration form errors" width="800">

### 5. Confirmation

After a valid submission the generated registration ID, workshop and status are shown.

<img src="screenshots/10_confirmation.png" alt="Registration confirmation" width="800">

### 6. Status lookup

Lookup with a lowercase registration ID.

<img src="screenshots/11_status_lookup_found_with_lowercase_id.png" alt="Status lookup result" width="800">

Empty, badly formatted and unknown IDs.

<img src="screenshots/12_status_lookup_errors.png" alt="Status lookup errors" width="800">

### 7. Django admin

Registrations list.

<img src="screenshots/13_admin_registration_list.png" alt="Admin registration list" width="800">

Workshops list.

<img src="screenshots/14_admin_workshop_list.png" alt="Admin workshop list" width="800">

Workshop edit page with its registrations as an inline.

<img src="screenshots/15_admin_workshop_inline.png" alt="Admin workshop inline registrations" width="800">

### 8. Page not found

An unknown workshop address returns the custom 404 page.

<img src="screenshots/16_404_page.png" alt="Page not found" width="800">