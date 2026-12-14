# Expense Tracker API

## Description

A Flask REST API productivity tool that allows users to manage personal expenses.

The application uses session-based authentication to protect user accounts and expense resources. Each user can only access and manage their own expenses.

## Features

- User registration and login
- Password hashing using Flask-Bcrypt
- Session-based authentication and logout
- Current user endpoint
- Create, retrieve, update, and delete expenses
- Expense listing with pagination
- User-specific expense ownership
- Database migrations
- Seed data for development

## Technologies

- Python 3.8
- Flask
- Flask-RESTful
- Flask-SQLAlchemy
- Flask-Migrate
- Flask-Bcrypt
- Marshmallow
- SQLite

## Installation

Clone the repository:

```bash
git clone https://github.com/felixouma10/expense-flask-auth.git
cd expense-flask-auth
```

Install dependencies:

```bash
pipenv install --dev
```

## Database Setup

Navigate into the server directory:

```bash
cd server
```

Apply database migrations:

```bash
pipenv run flask --app app db upgrade
```

Populate the database with starter data:

```bash
pipenv run python seed.py
```

## Running the Application

From the `server` directory, run:

```bash
pipenv run python app.py
```

The API runs at:

http://127.0.0.1:5555

## Authentication Routes

| Method | Endpoint | Description |
|---|---|---|
| POST | `/signup` | Register a user |
| POST | `/login` | Log in |
| DELETE | `/logout` | Log out |
| GET | `/me` | Get the current user |

## Expense Routes

| Method | Endpoint | Description |
|---|---|---|
| GET | `/expenses` | List expenses with pagination |
| POST | `/expenses` | Create an expense |
| GET | `/expenses/<id>` | Retrieve an expense |
| PATCH | `/expenses/<id>` | Update an expense |
| DELETE | `/expenses/<id>` | Delete an expense |

All expense routes require authentication. Users can only access and manage their own expenses.

## Pagination

The expense listing endpoint accepts:

- `page`: Page number (default: 1)
- `per_page`: Number of expenses per page (default: 10, maximum: 100)

Example:

```text
GET /expenses?page=1&per_page=10
```

## Sample Seed Account

The seed script creates a development account:

- Username: `felix_user`
- Password: `felix@moringa.com`

Use this account for local development after running the seed script.

## Author

Felix Ouma