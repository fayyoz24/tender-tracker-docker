# Task 6 — Tender Status Tracking Microservice

Chosen task: **Задание 6** (backend service that tracks a tender's status
and logs every status change: who changed it, when, and why).

Stack: Django + Django REST Framework. This matches a real backend job
better than a one-off FastAPI script, and it gives us the admin panel,
the ORM, and migrations for free.

## Data model

Two tables, one relationship:

```
Tender (1) ──< TenderStatusHistory (many)
```

**Tender**
- `title`, `description`, `contract_amount`
- `status`: one of `draft`, `active`, `won`, `lost`
- `created_at`, `updated_at`

**TenderStatusHistory** — one row per status change, append-only:
- `tender` (FK)
- `old_status`, `new_status`
- `changed_by` — who made the change
- `reason` — why
- `changed_at`

We never update or delete history rows. The history table is a log,
not editable state — that's what makes it trustworthy as an audit trail.

## Algorithm: changing a tender's status

This is the core logic of the task, in `TenderViewSet.status()`:

1. Load the tender.
2. Validate the requested `new_status`:
   - must be a real choice (`draft` / `active` / `won` / `lost`)
   - must be different from the current status (no-op changes are rejected
     with `400`, so the history table never fills up with noise)
3. Inside **one database transaction**:
   - update `tender.status`
   - insert a new `TenderStatusHistory` row with the old status, the new
     status, `changed_by`, and `reason`
4. Return the created history row (`201 Created`).

The transaction matters: if step 3 fails halfway, Django rolls back both
writes. We should never end up with a tender whose status changed but has
no matching history row, or a history row that doesn't match the tender's
real status.

Note: the plain `PATCH /api/tenders/{id}/` endpoint does **not** allow
changing `status` — it's marked read-only on the main serializer. Status
can only change through `/status/`, which is the one place that also
writes history. This closes the obvious hole where someone edits the
status directly and the audit trail goes out of sync.

## API endpoints

| Method | Path                          | Purpose                              |
|--------|-------------------------------|---------------------------------------|
| GET    | `/api/tenders/`               | list tenders                          |
| POST   | `/api/tenders/`                | create a tender (status = `draft`)   |
| GET    | `/api/tenders/{id}/`          | tender detail                         |
| PATCH  | `/api/tenders/{id}/`          | edit title/description/amount        |
| DELETE | `/api/tenders/{id}/`          | delete a tender                       |
| POST   | `/api/tenders/{id}/status/`   | change status + log why               |
| GET    | `/api/tenders/{id}/history/`  | full status history, newest first     |

Example — moving a tender from `draft` to `active`:

```bash
curl -X POST http://localhost:8000/api/tenders/1/status/ \
  -H "Content-Type: application/json" \
  -d '{"new_status": "active", "changed_by": "aziz@example.com", "reason": "Commission approved the tender."}'
```

## Why this design, and what I'd add next

- Kept it framework-native (DRF `ModelViewSet` + `@action`) instead of a
  custom router — less code, same result, and it's what a Django team
  already knows how to maintain.
- `changed_by` is a plain string here, on purpose, so the endpoint is
  testable without wiring up auth first. In production this would be
  `request.user`, taken from a real auth token, not a client-supplied
  field.
- Next things I'd add for production: authentication on the endpoints,
  a stricter status state machine (e.g. `won`/`lost` should be terminal
  — no further changes allowed), and pagination tuning for the history
  endpoint once a tender accumulates a lot of changes.
