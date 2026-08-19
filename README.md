# Tender Status Tracking Service

A small Django + DRF backend that tracks tenders and logs every status
change (who changed it, when, and why). Built for the test assignment
— covers **Task 6** (the service itself) and **Task 9** (Docker +
docker-compose + CI lint).

See [DESIGN.md](DESIGN.md) for the data model and the status-change
algorithm.

## Run locally (no Docker)

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Uses SQLite by default — no extra setup needed.

## Run with Docker (Task 9)

```bash
docker compose up --build
```

This starts three containers:
- `web` — the Django app (gunicorn, port 8000)
- `db` — PostgreSQL 16
- `redis` — Redis 7 (used as the cache backend)

The app waits for Postgres to report healthy, then runs migrations on
startup and serves on `http://localhost:8000`.

## API

| Method | Path                         | Purpose                          |
|--------|------------------------------|-----------------------------------|
| GET    | `/api/tenders/`              | list tenders                      |
| POST   | `/api/tenders/`              | create a tender                   |
| GET    | `/api/tenders/{id}/`         | tender detail                     |
| POST   | `/api/tenders/{id}/status/`  | change status, log who/why        |
| GET    | `/api/tenders/{id}/history/` | full status history                |

## Tests

```bash
python manage.py test
```

## CI

`.github/workflows/lint.yml` runs `flake8` and `black --check` on every
push and pull request.
