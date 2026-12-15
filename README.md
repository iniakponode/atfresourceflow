# Resource Flow To-Do

Resource Flow To-Do is a web app for the ATF AI Challenge warm-up. The current build supports account creation with a username and password, sign-in and sign-out. The **Your lists** page requires sign-in.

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

Open [http://127.0.0.1:8000/](http://127.0.0.1:8000/) and choose **Create an account**. After registering, you’ll land on **Your lists**. To check the sign-in flow, sign out and sign back in with the same username and password. Both are case-sensitive.

## Known limitations

The **Your lists** page is a placeholder. List and item management are still in development.
