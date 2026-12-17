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
│   ├── seed.py
│   └── .env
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

The seed script can be run repeatedly without creating duplicate sample records.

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

## Pagination

The expense listing endpoint supports pagination through query parameters.

Example:

```text
GET /expenses?page=1&per_page=10
```

- `page`: Page number (default: 1).
- `per_page`: Number of records per page (default: 10, maximum: 100).

The response includes expense records and pagination metadata.

## Sample Seed Account

The seed script creates the following development account:

| Field | Value |
|---|---|
| Username | `felix_user` |
| Email | `felix@moringa.com` |
| Password | `FelixPass123` |

These credentials are for development and testing only.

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
