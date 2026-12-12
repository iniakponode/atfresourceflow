# Resource Flow To-Do

Resource Flow To-Do is a web app for the ATF AI Challenge warm-up. Each account has its own lists. Users can create, rename and delete lists, then add, edit, complete, reopen or delete items within them. Each list shows how many items are still open.

## Stack and hosting

Python 3.12-3.14, Django 5.2 and SQLite. The current build runs locally. A public demo of the full app is pending.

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
