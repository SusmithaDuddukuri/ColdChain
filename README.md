# FrostLine - Cold-chain logistics platform (Django)

Tracks the transport and storage of vaccines, medicines and food.
20 modules, 240 record types.

## Run it
Needs Python 3.12 or newer. The first install needs internet.

    cd coldchain
    python -m venv venv
    venv\Scripts\activate          (Windows)
    source venv/bin/activate       (Mac / Linux)
    pip install -r requirements.txt
    python run.py

Open http://127.0.0.1:8000 and sign in with `demo` / `ColdChain@2026`, or create an account.
The first start takes longer while the database is created.

## Features
- Sign up, sign in, sign out, change password
- Account menu, profile page with photo and recent activity, About page
- Side menu grouped into 5 sections; the three-line button shows or hides it
- Dashboard, module pages, search across all records
- For every record type: add, view, edit, delete, clone, status steps, history
- Search, status / yes-no / range filters, sorting, paging
- Bulk advance, delete and compare
- Report page, status board, CSV import and export, print pages, JSON API
- Light and dark mode, mobile menu

## Updating from the earlier version
Unzip into a new folder. To keep your accounts and records, copy `db.sqlite3` and `.secret_key`
from the old folder into the new one. Then run `pip install -r requirements.txt` again (Pillow is new).

## Tests
    python manage.py test --parallel 2

## About the code size
About 5.15 lakh lines of Python, HTML, CSS and JavaScript including blank lines
(about 4.86 lakh without). This counts tests and database migrations.
The 240 record types follow one pattern and were produced by a code generator,
so much of the code is similar from one record type to the next.

## Before using it for real
- Every signed-in user can view and change every record. There are no roles yet.
- There is no limit on repeated sign-in attempts and no password reset by email.
- Remove the `demo` account, set DEBUG=0, SECRET_KEY and ALLOWED_HOSTS,
  and serve static files with a web server over HTTPS.
- It does not read physical temperature sensors; readings are typed in, imported or sent to the API.

## JSON API
Under each record type: `api/`, `api/create/`, `api/<id>/` (GET, PATCH, DELETE).
It uses the signed-in browser session, so writes need Django's CSRF token.
