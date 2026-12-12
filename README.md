# Resource Flow To-Do

Resource Flow To-Do is a web app for the ATF AI Challenge warm-up. Users can register with a username and password, sign in and sign out. On **Your lists**, each user can create, rename and delete their own lists.

## Stack and hosting

Python 3.12–3.14, Django 5.2 and SQLite. The current build runs locally. A public demo is pending.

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

Open [http://127.0.0.1:8000/](http://127.0.0.1:8000/) and choose **Create an account**. On **Your lists**, choose **Create list** to add a named list. Use **Rename** to change its name or **Delete** to open the confirmation page. To check that accounts have separate lists, sign out and create a second account.

## Known limitations

Managing individual items within lists is still in development.
