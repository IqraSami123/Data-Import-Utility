# Data Import Utility

A production-oriented FastAPI utility for validating and importing employee CSV and Excel files. Valid rows are inserted atomically; invalid rows are returned with their source row and reason.

## Features

- Async FastAPI and SQLAlchemy 2.0 architecture with repository/service separation
- CSV, XLSX, and XLS uploads; file, schema, field, duplicate, and salary validation
- Duplicate checks within the upload and against SQLite
- Responsive Jinja2/vanilla JavaScript interface
- Rotating application logs at `logs/app.log`
- Alembic migration and Docker Compose support

## Quick start with Docker

```bash
docker compose up --build
```

Open `http://localhost:8000`. The SQLite database is persisted in the `sqlite_data` Docker volume.

## Local setup

```bash
python -m venv .venv
.venv\\Scripts\\activate
pip install -r requirements.txt
copy .env.example .env
python -m alembic upgrade head
uvicorn app.main:app --reload
```

Run migrations before starting the application. Docker Compose performs this automatically on every startup.

## API

`POST /employees/import` accepts multipart field `file` (`.csv`, `.xlsx`, `.xls`). Required columns are `name,email,department,salary` (case-insensitive). It returns record counts, `valid_data`, and `invalid_data`.

Example:

```bash
curl -F "file=@employees.csv" http://localhost:8000/employees/import
```

## Project structure

```
app/
  api/          # HTTP boundary and dependencies
  core/         # configuration and logging
  database/     # async engine and base model
  models/       # ORM models
  repositories/ # persistence operations
  schemas/      # API and validation contracts
  services/     # import workflow
  validators/   # row-level validation
  templates/ static/ # lightweight frontend
alembic/        # migration environment and revisions
```

## Screenshots

_Screenshot placeholder: upload page and import result summary._
