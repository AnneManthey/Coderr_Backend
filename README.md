# Coderr Backend

REST API for Coderr, a freelancer platform where customers find and order services from business users. Built with Django and Django REST Framework. The project is in an early setup stage; endpoints for authentication, profiles, offers, orders and reviews will follow.

## Quickstart

### Prerequisites

- Python (tested with 3.15.0)
- Git

### Setup

```bash
git clone <repository-url>
cd "Coderr Backend"
```

Create and activate a virtual environment:

```powershell
# Windows (PowerShell)
python -m venv .venv
.venv\Scripts\Activate.ps1
```

```bash
# macOS / Linux
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create the `.env` file from the template and set your own secret key:

```powershell
# Windows (PowerShell)
Copy-Item .env.template .env
```

```bash
# macOS / Linux
cp .env.template .env
```

```
SECRET_KEY=your_secret_key_here
```

Apply migrations, create an admin user and start the server:

```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

The admin panel is available at `http://127.0.0.1:8000/admin/`.

## Notes

- The `SECRET_KEY` is loaded from `.env` via `python-dotenv`. The server does not start if it is missing.
- The frontend is not part of this repository.
