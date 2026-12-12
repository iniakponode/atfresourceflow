# Resource Flow To-Do

This is a to-do list web app developed as part of the warm-up stage of the African Technology Forum AI Challenge. The project is compatible with Python 3.12 or newer (through 3.14), Django 5.2 and SQLite for local development. The initial page confirms the development server is running. User-facing features are pending implementing, and will be implemented in the subsequetly.

## Run locally

Run these commands from the project directory in PowerShell.

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
$env:DJANGO_SECRET_KEY = (.venv\Scripts\python.exe -c "import secrets; print(secrets.token_urlsafe(50))")
$env:DJANGO_DEBUG = '1'
.venv\Scripts\python.exe manage.py migrate
.venv\Scripts\python.exe manage.py check
.venv\Scripts\python.exe manage.py runserver
```

On macOS or Linux, use `.venv/bin/python` in place of `.venv\Scripts\python.exe`. Set the two environment variables in the shell where you will run Django.

```sh
export DJANGO_SECRET_KEY="$(.venv/bin/python -c 'import secrets; print(secrets.token_urlsafe(50))')"
export DJANGO_DEBUG=1
```

Open [http://127.0.0.1:8000/](http://127.0.0.1:8000/). The development server is for local use. Hosting and the persistent production database will be configured during deployment. Keep the production signing key in the host's environment settings.

## Feature reviews

| Review | Acceptance criteria |
| --- | --- |
| Accounts | Sign up, sign in and sign out. Sessions survive refresh until expiry or sign-out. Signed-out requests to list pages redirect to sign-in. Missing fields, duplicate accounts and invalid credentials produce clear feedback. |
| Lists | Create, rename and delete named lists. Ask for confirmation before deletion. Each account can see and change only its own lists. |
| Items | Add, edit, delete and toggle items in either direction. Completed items are visibly distinct. Every list shows its open item count. |
| Deployment | Verify the complete flow on mobile and desktop at the public HTTPS URL. Verify persistence across devices and isolation between two accounts, including direct requests for another user's lists or items. |

The team agree on each expected featur behaviour before implementation. The team also reviews the working feature and its checks before committing it as well as complete the required features before considering stretch goals.

## Submission

The github repo is at https://github.com/iniakponode/atfresourceflow.git 
The public HTTPS URL will be added when the app is completed and deployment read.
This README will be updated with the actual hosting and any known issues, and a test account with a list containing both open and done items.
