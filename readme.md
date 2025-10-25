// ...existing code...

# Country & Currency Service (FastAPI)

Lightweight FastAPI service for querying and storing country and currency data. Intended for local development and small deployments backed by PostgreSQL (see .env).

## Purpose
- Provide REST endpoints to list and retrieve countries and currencies.
- Support basic filters (region, currency code, name search).
- Persist data in PostgreSQL using SQLAlchemy (connection from DATABASE_URL).

## Requirements
- Python 3.9+
- Recommended packages:
  - fastapi
  - uvicorn
  - sqlalchemy
  - psycopg2-binary
  - pydantic
  - python-dotenv

Install:
```
```
Configuration
Create a .env in the project root with at least:
DATABASE_URL=postgresql://user:password@host:port/dbname?sslmode=require
PORT=8000

Run (Windows)
From the project folder (where main.py lives):
```
 uvicorn app.main:app --reload --port 8000 
```

Open API docs: http://127.0.0.1:8000/docs

Typical Endpoints
GET /countries — list countries (filters: region, currency, name)
GET /countries/{code} — get country by ISO code
GET /currencies — list currencies
GET /currencies/{code} — get currency by code
POST /import — optional: bulk import/update from source (if implemented)
DELETE /countries/{code} — optional: remove entry (if implemented)
Each response follows JSON models defined by Pydantic in the codebase.

Data persistence & notes
Uses PostgreSQL (connection via DATABASE_URL).
In development you may use an in-memory fallback, but production requires Postgres.
If you see: "Can't load plugin: sqlalchemy.dialects:postgres" — install psycopg2-binary and ensure the URL uses postgresql://.
Testing & development
Use the interactive docs at /docs or /redoc for manual testing.
Add unit tests under tests/ and run them with pytest.
If you want this README to include exact endpoint signatures or example responses from the current code, tell me and I will generate them from the source files. ``````

