# Coderr Backend

REST API for Coderr, a freelancer platform where customers find and order services from business users. Built with Django and Django REST Framework. Users register as customer or business, business users publish offers with three packages (basic, standard, premium), and customers order packages and review business users. A public statistics endpoint serves the figures for the start page.

## Quickstart

### Prerequisites

- Python (tested with 3.15.0)
- Git

### Setup

```bash
git clone https://github.com/AnneManthey/Coderr_Backend.git
cd Coderr_Backend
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
SECRET_KEY='your_secret_key_here'
```

Apply migrations, create an admin user and start the server:

```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

The API runs at `http://127.0.0.1:8000/api/`, the admin panel at `http://127.0.0.1:8000/admin/`.

## Usage

Registration and login return a token. Send it with every request that requires a login:

```
Authorization: Token <your_token>
```

All paths start with `/api/`.

| Method | Path | Access | Purpose |
|---|---|---|---|
| POST | `/registration/` | open | Register as customer or business |
| POST | `/login/` | open | Log in and get the token |
| GET, PATCH | `/profile/{id}/` | login, PATCH only own profile | Show or update a profile |
| GET | `/profiles/business/` | login | List business profiles |
| GET | `/profiles/customer/` | login | List customer profiles |
| GET | `/offers/` | open | List offers (paginated, filter, search, sort) |
| POST | `/offers/` | business | Create an offer with exactly three packages |
| GET | `/offers/{id}/` | open | Show an offer |
| PATCH, DELETE | `/offers/{id}/` | owner | Update or delete an offer |
| GET | `/offerdetails/{id}/` | open | Show a single package |
| GET | `/orders/` | login | List your own orders |
| POST | `/orders/` | customer | Order a package with `offer_detail_id` |
| PATCH | `/orders/{id}/` | business of the order | Change the order status |
| GET | `/order-count/{business_user_id}/` | login | Count running orders of a business user |
| GET | `/completed-order-count/{business_user_id}/` | login | Count completed orders of a business user |
| GET | `/reviews/` | open | List reviews (filter, sort) |
| POST | `/reviews/` | customer | Review a business user |
| PATCH, DELETE | `/reviews/{id}/` | author | Update or delete a review |
| GET | `/base-info/` | open | Review count, average rating, business and offer count |

Query parameters:

- `/offers/`: `creator_id`, `min_price`, `max_delivery_time`, `search` (title, description), `ordering` (`updated_at`, `min_price`), `page`, `page_size`
- `/reviews/`: `business_user_id`, `reviewer_id`, `ordering` (`updated_at`, `rating`)

## Demo data

Fill the database with example offers, orders and reviews:

```bash
python manage.py seed_demo
```

| Username | Password | Type |
|---|---|---|
| `demo_customer` | `coderr-demo` | customer |
| `demo_business` | `coderr-demo` | business |

These credentials are public on purpose, the frontend offers a one-click login with them. The accounts have no admin rights.

Running the command again resets the demo accounts: their profiles, offers, orders and reviews are restored, including anything other users did with them. Accounts that do not belong to the demo are kept, but lose orders and reviews they shared with demo accounts. The command stops if such an account uses a demo username or e-mail. The demo logins cannot change their e-mail.

## Notes

- The `SECRET_KEY` is loaded from `.env` via `python-dotenv`. The server does not start if it is missing.
- Profile data lives in the custom user model, there is no separate profile model. E-mail addresses are unique.
- Uploaded profile and offer images are stored in `media/` and served at `/media/` while `DEBUG` is on. Allowed file types: jpg, jpeg, png, gif, webp.
- The offer list returns 6 offers per page by default, up to 100 with `page_size`.
- CORS allows `http://localhost:4200` and `http://127.0.0.1:5500`.
- A user without a customer profile gets 403 when writing a review, a second review for the same business user gets 403.
- Password strength rules are not enforced on registration.
- Offers, packages and reviews can be read without login, because guests browse them in the frontend. This differs from the course documentation; the Git tag `course-submission` holds the submitted state.
- The frontend is not part of this repository.

## Tests

```bash
python manage.py test
```

Measure the test coverage (`coverage` is part of `requirements.txt`):

```bash
coverage run manage.py test
coverage report -m
```

Code style is checked with Flake8, installed once outside the virtual environment:

```bash
python -m pip install flake8
python -m flake8 . --max-line-length=79 --extend-ignore=E203 --exclude=.venv,migrations,__pycache__
```
