# Expense Tracker API

A Flask REST API for managing personal expenses with secure user authentication, session management, and user-specific expense records.

## Features

- User registration and login.
- Secure password hashing using Flask-Bcrypt.
- Session-based authentication and logout.
- Retrieve the currently authenticated user.
- Protected API endpoints.
- Create, retrieve, update, and delete expenses.
- User-specific expense ownership and access control.
- Expense pagination.
- Input validation using Marshmallow.
- Database migrations using Flask-Migrate.
- Sample development data using a seed script.

## Technologies Used

- Python 3.8
- Flask
- Flask-RESTful
- Flask-SQLAlchemy
- Flask-Migrate
- Flask-Bcrypt
- Marshmallow
- SQLite
- Pipenv
- python-dotenv

## Project Structure

```text
expense-flask-auth/
├── server/
│   ├── migrations/
│   ├── app.py
│   ├── config.py
│   ├── models.py
│   ├── schemas.py
│   └── seed.py
│
├── Pipfile
├── Pipfile.lock
├── requirements.txt
├── README.md
└── .gitignore
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/felixouma10/expense-flask-auth.git
cd expense-flask-auth
```

### 2. Install dependencies

```bash
pipenv install --dev
```

### 3. Configure environment variables

Navigate into the server directory:

```bash
cd server
```

Generate a secure Flask secret key and save it locally:

```bash
pipenv run python -c "import secrets; from pathlib import Path; Path('.env').write_text('SECRET_KEY=' + secrets.token_hex(32) + '\n')"
```

The `.env` file stores the application's secret key. It is excluded from Git using `.gitignore` and must never be committed or shared.

The application uses `python-dotenv` to load the environment variable. It will not start if `SECRET_KEY` is missing.

### 4. Set up the database

Apply the existing database migrations:

```bash
pipenv run flask --app app db upgrade
```

### 5. Seed the database

Populate the database with sample user and expense records:

```bash
pipenv run python seed.py
```

The seed script checks whether the sample user exists before creating it. It creates the three sample expenses only if that user does not already have any expenses.

### 6. Run the application

```bash
pipenv run python app.py
```

The API runs at:

`http://127.0.0.1:5555`

## API Endpoints

### Authentication

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | API home |
| GET | `/home` | API home |
| POST | `/signup` | Register a new user |
| POST | `/login` | Authenticate a user |
| DELETE | `/logout` | Log out and clear session |
| GET | `/me` | Retrieve current user |

### Expenses

| Method | Endpoint | Description |
|---|---|---|
| GET | `/expenses` | Retrieve expenses |
| POST | `/expenses` | Create an expense |
| GET | `/expenses/<expense_id>` | Retrieve one expense |
| PATCH | `/expenses/<expense_id>` | Update an expense |
| DELETE | `/expenses/<expense_id>` | Delete an expense |

All expense endpoints require authentication. Users can only access and manage their own expenses.

Run the following curl commands from the project root in a separate terminal while the Flask server is running;

## Example Requests

All requests use `http://127.0.0.1:5555`.

### 1. Register a user

```bash
curl -i -X POST http://127.0.0.1:5555/signup \
-H "Content-Type: application/json" \
-d '{
  "username": "ben",
  "email": "ben@moringa.com",
  "password": "SolosecurePass123"
}'
```

### 2. Login

```bash
curl -i -c cookies.txt -X POST http://127.0.0.1:5555/login \
-H "Content-Type: application/json" \
-d '{
  "username": "ben",
  "password": "SolosecurePass123"
}'
```

The `-c cookies.txt` option saves the session cookie for subsequent authenticated requests.

### 3. Retrieve the authenticated user

```bash
curl -i -b cookies.txt http://127.0.0.1:5555/me
```

### 4. Create an expense

```bash
curl -i -b cookies.txt -X POST http://127.0.0.1:5555/expenses \
-H "Content-Type: application/json" \
-d '{
  "title": "Office Supplies",
  "description": "Stationery and office materials",
  "amount": "1200.00",
  "category": "Office",
  "expense_date": "2026-12-14"
}'
```

### 5. Retrieve expenses

```bash
curl -i -b cookies.txt http://127.0.0.1:5555/expenses
```

### 6. Update an expense

Replace `1` with the actual expense ID.

```bash
curl -i -b cookies.txt -X PATCH http://127.0.0.1:5555/expenses/1 \
-H "Content-Type: application/json" \
-d '{
  "amount": "1500.00"
}'
```

### 7. Delete an expense

```bash
curl -i -b cookies.txt -X DELETE http://127.0.0.1:5555/expenses/1
```

### 8. Logout

```bash
curl -i -b cookies.txt -X DELETE http://127.0.0.1:5555/logout
```

### 9. Test unauthorized access

```bash
curl -i http://127.0.0.1:5555/expenses
```

Unauthenticated requests should return `401 Unauthorized`.

### Pagination

The expenses endpoint supports pagination using `page` and `per_page` query parameters.

- Default page: `1`
- Default records per page: `10`
- Maximum records per page: `100`

**Example request:**

```bash
curl -i -b cookies.txt \
"http://127.0.0.1:5555/expenses?page=1&per_page=10"
```

**Request the next page:**

```bash
curl -i -b cookies.txt \
"http://127.0.0.1:5555/expenses?page=2&per_page=10"
```

The response includes the expense records and pagination metadata, including the current page, page size, total expenses, total pages, and navigation indicators (`has_next` and `has_previous`).

A valid login session is required to access this endpoint.

## Sample Seed Account

The seed script creates a development account and three sample expenses for testing the API.

| Field | Value |
|---|---|
| Username | `felix_user` |
| Email | `felix@moringa.com` |
| Password | `FelixPass123` |

These credentials are for testing only.

### Test the Sample Account

**1. Log in and save the session cookie:**

```bash
curl -i -c cookies.txt -X POST http://127.0.0.1:5555/login \
-H "Content-Type: application/json" \
-d '{
    "username": "felix_user",
    "password": "FelixPass123"
}'
```

**2. Retrieve the seeded expenses:**

```bash
curl -i -b cookies.txt http://127.0.0.1:5555/expenses
```

The response should contain the three sample expenses:

- Office Supplies
- Transport
- Internet

**3. Test pagination:**

```bash
curl -i -b cookies.txt \
"http://127.0.0.1:5555/expenses?page=1&per_page=10"
```

### Test User Data Isolation

Create a second account and test that it cannot access another user's expenses.

**1. Register a second user:**

```bash
curl -i -X POST http://127.0.0.1:5555/signup \
-H "Content-Type: application/json" \
-d '{
    "username": "ownership_test",
    "email": "ownership_test@moringa.com",
    "password": "TestPass123"
}'
```

**2. Log in and save a separate session:**

```bash
curl -i -c ownership_cookies.txt -X POST http://127.0.0.1:5555/login \
-H "Content-Type: application/json" \
-d '{
    "username": "ownership_test",
    "password": "TestPass123"
}'
```

**3. Retrieve expenses using the second user's session:**

```bash
curl -i -b ownership_cookies.txt \
http://127.0.0.1:5555/expenses
```

The response should contain an empty expenses list because the second user has no expenses.

**4. Attempt to access another user's expense directly:**

```bash
curl -i -b ownership_cookies.txt \
http://127.0.0.1:5555/expenses/2
```

The expected response is `404 NOT FOUND`.

These credentials are for testing only.

## Security

- Passwords are hashed using Flask-Bcrypt.
- Passwords are never returned in API responses.
- Flask sessions maintain authenticated user state.
- Protected routes reject unauthenticated requests.
- Expense queries enforce user ownership.
- The Flask secret key is loaded from `.env`.
- Missing secret-key configuration prevents application startup.
- Environment files are excluded from Git.

## Author

**Felix Ouma**

GitHub Repository: https://github.com/felixouma10/expense-flask-auth
