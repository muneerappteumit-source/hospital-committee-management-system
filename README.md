# Hospital Committee Management System

A web-based Hospital Committee Management System built with FastAPI, MySQL, SQLAlchemy, Bootstrap 5, jQuery, and JavaScript.

## Technology Stack

- Python 3.14
- FastAPI
- MySQL 8
- SQLAlchemy
- PyMySQL
- JWT Authentication
- Argon2 Password Hashing
- Bootstrap 5
- jQuery
- JavaScript

## Project Structure

- `frontend/` — User interface
- `model/` — Database models
- `repository/` — Database operations
- `service/` — Business logic
- `routers/` — API endpoints
- `utils/` — Security, dependencies, and schemas
- `tests/` — Application tests
- `uploads/` — Uploaded files
- `db.py` — Database configuration
- `main.py` — FastAPI application entry point

## Database

The application ORM uses six tables:

1. countries
2. designations
3. districts
4. member_attachments
5. members
6. specialists

The existing MySQL database is used without automatic schema creation or migration.

## Installation

### 1. Create a virtual environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 2. Install dependencies

```powershell
pip install -r requirements.txt
```

### 3. Configure environment variables

Copy `.env.example` to `.env` and configure your database and JWT settings.

Never commit your real `.env` file.

### 4. Start the backend

```powershell
python -m uvicorn main:app --reload
```

Backend: http://127.0.0.1:8000

API documentation: http://127.0.0.1:8000/docs

Health check: http://127.0.0.1:8000/health

### 5. Start the frontend

Open another terminal:

```powershell
Set-Location frontend
python -m http.server 5500
```

Frontend: http://127.0.0.1:5500

## Main Features

- Administrator authentication
- Role-based access control
- Member management
- Member directory and search
- Pagination and CSV export
- Profile picture uploads
- Member document uploads and management
- Reference data management
- Protected API endpoints

## Security

- JWT-based authentication
- Argon2 password hashing
- Role-based access control
- File type and size validation
- Protected document access
- Environment-based configuration

## Important

- Keep `.env` private.
- Do not commit virtual environments or private uploads.
- Back up the database before manual schema changes.