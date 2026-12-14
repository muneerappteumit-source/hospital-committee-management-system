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

- `frontend/` - User interface
- `model/` - Database models
- `repository/` - Database operations and stored procedure calls
- `service/` - Business logic
- `routers/` - API endpoints
- `utils/` - Security, dependencies, and schemas
- `scripts/` - Database setup and utility scripts
- `uploads/` - Uploaded files
- `db.py` - Database configuration
- `main.py` - FastAPI application entry point

## Database

The application uses an existing MySQL 8 database named `committee_management`.

The application ORM uses six tables:

1. `countries`
2. `designations`
3. `districts`
4. `member_attachments`
5. `members`
6. `specialists`

The database schema and required reference data must be prepared before running the application. The application does not automatically create tables or perform database migrations.

### Database Prerequisites

Before installing the stored procedures:

- Create the `committee_management` database.
- Ensure all six application tables exist with the expected schema.
- Populate the required reference data, including countries, designations, districts, and specialists.
- Configure the database connection in `.env`.
- Ensure the database user has permission to create stored procedures.

### Stored Procedures

Five read-only MySQL stored procedures support reporting:

| Stored Procedure | Purpose |
|---|---|
| `sp_member_summary` | Overall member statistics |
| `sp_members_by_designation` | Member counts grouped by designation |
| `sp_members_by_district` | Member counts grouped by district and country |
| `sp_member_gender_summary` | Member counts grouped by gender |
| `sp_member_details` | Detailed member information report |

All five procedures use `SQL SECURITY INVOKER` and `READS SQL DATA`.

### Installing Stored Procedures

After preparing the database, configuring the environment, and installing dependencies, run:

```powershell
python .\scripts\create_stored_procedures.py
```

The installation script:

- Verifies that the selected database is `committee_management`.
- Checks for existing procedures with the same names.
- Stops before creating anything if conflicting procedures already exist.
- Creates and commits each stored procedure individually.

The script does not create or modify application tables, insert reference data, or modify member records.

If procedure creation fails partway through, previously created procedures remain in the database. Resolve the issue and check the existing procedures before attempting installation again.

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

### 4. Install the stored procedures

```powershell
python .\scripts\create_stored_procedures.py
```

### 5. Start the backend

```powershell
python -m uvicorn main:app --reload
```

Backend: http://127.0.0.1:8000

API documentation: http://127.0.0.1:8000/docs

Health check: http://127.0.0.1:8000/health

### 6. Start the frontend

Open another terminal:

```powershell
Set-Location frontend
python -m http.server 5500
```

Frontend: http://127.0.0.1:5500

The frontend currently connects to the backend API at
`http://127.0.0.1:8000/api`. If the backend runs on a different
host or port, update the API URL configuration in `frontend/app.js`.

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
- Stored procedure-based reporting
- Administrator-only reporting APIs

### File Storage

- Profile pictures are stored in `uploads/profile_pictures/`.
- Member documents are stored in `uploads/member_documents/`.
- The application creates the required directories automatically when needed.
- Uploaded files are excluded from Git through `.gitignore`.
- Member documents are accessed through protected API endpoints rather than public static file access.

## Reporting APIs

All reporting endpoints require administrator authentication.

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/reports/member-summary/` | Overall member statistics |
| GET | `/api/reports/by-designation/` | Members grouped by designation |
| GET | `/api/reports/by-district/` | Members grouped by district |
| GET | `/api/reports/gender-summary/` | Gender distribution |
| GET | `/api/reports/member-details/` | Detailed member report |

The reporting APIs return JSON responses.

### PDF Report Downloads

The system also generates downloadable PDF reports using ReportLab.

All five PDF endpoints require administrator authentication:

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/reports/member-summary/pdf/` | Member summary PDF |
| GET | `/api/reports/by-designation/pdf/` | Designation report PDF |
| GET | `/api/reports/by-district/pdf/` | District report PDF |
| GET | `/api/reports/gender-summary/pdf/` | Gender summary PDF |
| GET | `/api/reports/member-details/pdf/` | Detailed member report PDF |

The administrator dashboard provides five corresponding PDF download buttons. Regular members cannot access the Reports card, and the backend independently enforces administrator authorization.

## Reporting Architecture

1. Reports router - Handles HTTP requests and administrator authorization.
2. Report service - Coordinates reporting operations.
3. Report repository - Executes the MySQL stored procedures.
4. MySQL database - Processes reporting queries and returns results.

## Security

- JWT-based authentication
- Argon2 password hashing
- Role-based access control
- Administrator-only reporting endpoints
- File type and size validation
- Protected document access
- Environment-based configuration
- Stored procedures restricted to read-only data access

The detailed member report does not return password or password-hash fields.

## Important

- Keep `.env` private.
- Do not commit virtual environments or private uploads.
- Back up the database before manual schema changes.
- Run the stored procedure installation script against the intended database.

## Running Automated Tests

The project uses pytest and FastAPI TestClient for automated testing.

Install the project dependencies:

```powershell
python -m pip install -r requirements.txt
```

Run the test suite:

```powershell
python -m pytest -v
```

The automated tests cover:

- API root and health endpoints
- Reporting API authentication
- Administrator authorization
- Password hashing and verification
- JWT access token generation and verification
- Invalid JWT rejection
