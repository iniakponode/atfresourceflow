# Resource Flow To-Do

Resource Flow To-Do is a web app for the ATF AI Challenge warm-up. Each account has its own lists. Users can create, rename and delete lists, then add, edit, complete, reopen or delete items within them. Each list shows how many items are still open.

## Stack and hosting

- **Stack:** Python 3.12–3.14, Django 5.2, and SQLite (server-rendered HTML/CSS, no frontend build step).
- **Hosting:** Deployed on **PythonAnywhere** over HTTPS with `DJANGO_DEBUG=0`, secure session/CSRF cookies, and a persistent SQLite database configured via `DJANGO_DB_PATH`.
- **Live URL:** [https://atfresourceflow.pythonanywhere.com/](https://atfresourceflow.pythonanywhere.com/)
- **Repository:** [https://github.com/iniakponode/atfresourceflow](https://github.com/iniakponode/atfresourceflow)

## Test account

A dedicated demo account is seeded on the live site with a list containing both open and completed items so reviewers can sign in right away (both fields are case-sensitive):

- **Username:** `UrScientificHR`
- **Password:** `9Ucm3wei3WAk3Vh`

## Run locally

From the project directory, follow the commands for your operating system.

### Windows (PowerShell)

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
$env:DJANGO_SECRET_KEY = (.venv\Scripts\python.exe -c "import secrets; print(secrets.token_urlsafe(50))")
$env:DJANGO_DEBUG = '1'
.venv\Scripts\python.exe manage.py migrate
.venv\Scripts\python.exe manage.py runserver
```

### macOS and Linux

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
export DJANGO_SECRET_KEY="$(.venv/bin/python -c 'import secrets; print(secrets.token_urlsafe(50))')"
export DJANGO_DEBUG=1
.venv/bin/python manage.py migrate
.venv/bin/python manage.py runserver
```

Open [http://127.0.0.1:8000/](http://127.0.0.1:8000/) and choose **Create an account**. On **Your lists**, create a list, then select its name to open it. Add an item and use **Mark done** or **Reopen** to see the open-item count change. Use **Edit** to update an item or **Delete** to open its confirmation page. Sign out and create a second account to check that each account sees its own lists.

## Test the app

Run these commands from the project directory with the development environment variables set as above. The tests create a separate database.

```powershell
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py makemigrations --check --dry-run
.\.venv\Scripts\python.exe manage.py test
```

On macOS and Linux, use `.venv/bin/python` in place of `.\.venv\Scripts\python.exe`.

| Checks | Coverage |
| --- | --- |
| Unit tests | Validate list names and item text, including required values, length limits and which fields a form can set. |
| Integration tests | Exercise registration, sign-in, list and item actions, account isolation, cross-site request forgery (CSRF) protection and recovery, and saved data after sign-out and sign-in. |
| Manual browser check | Follow the walkthrough above. Sign back in with the original account to check that its lists and item statuses persist. On the hosted site, check that the sign-in page loads over HTTPS and that completed items are visually distinct. |

## Known issues and notes

- **Case-sensitive usernames:** On the current Django + SQLite setup, both usernames and passwords are case-sensitive when signing in.
- **Single-instance SQLite database:** Production persistence uses a single SQLite file on PythonAnywhere (`DJANGO_DB_PATH`), which is suitable for this single-instance deployment rather than multi-node horizontal scaling.
- **No self-service password reset:** Password reset by email is not implemented in this warm-up release.
