# PriceWatch

Track groceries and everyday products across stores and get notified (in-app + email)
when prices drop. See [PLAN.md](PLAN.md) for architecture, data model, and roadmap.

## Quick start

```bash
cp .env.example .env
docker compose up --build
```

| What | URL |
|------|-----|
| App | http://localhost:5173 |
| API docs (Swagger) | http://localhost:8000/docs |
| Dev email inbox (Mailpit) | http://localhost:8025 |

Uses the `mock` price provider by default, so it works with no API keys. Add
`SERPAPI_KEY` and set `ENABLED_PROVIDERS=mock,serpapi_google_shopping` for real
Google Shopping prices.

## Stack
- **Backend:** Python 3.12, FastAPI, SQLAlchemy 2, Alembic, APScheduler worker
  (routes → services → DAO → models)
- **Frontend:** React 19 + TypeScript, Vite, Tailwind CSS v4 + CSS Modules
- **DB:** PostgreSQL 16
