# PriceWatch — Plan

Track everyday products (beef, chicken, milk, …) across online retailers and get
notified **in the app** and **by email** when a price drops to a good level.

---

## 1. Goals

| # | Goal | How we know it works |
|---|------|----------------------|
| 1 | Search a product by name and see current prices from several sources | Typing "milk" shows offers with price and unit price (per gallon / lb) |
| 2 | Track a product ("watch") with optional target price and zip code | Item appears in Watchlist, worker checks it on a schedule |
| 3 | Detect when a price is *actually* low, not just different | Alerts fire on target hit, drop vs 30‑day baseline, or all‑time low |
| 4 | Notify in‑app and by email, without spamming | One alert per real drop, cooldown respected |
| 5 | See price history per tracked item | Simple chart of best unit price over time |

Non‑goals for v1: checkout/purchasing, coupons, loyalty prices, mobile native app.

---

## 2. Where prices come from (important constraint)

Scraping Amazon, Instacart or Google results directly breaks their Terms of
Service and breaks often (bot detection, layout changes). We use **official or
licensed APIs** behind a common `PriceProvider` interface so sources can be
added or swapped without touching business logic.

| Provider | Covers | Access | Status |
|----------|--------|--------|--------|
| `mock` | Fake but realistic grocery data | none | **v1, default for local dev** |
| `serpapi_google_shopping` | Google Shopping results (includes Walmart, Target, Amazon listings, many grocers) | SerpApi key (free tier ~100 searches/mo) | v1 skeleton |
| `kroger` | Kroger family stores, real per‑store grocery prices by zip | Free Kroger developer account (OAuth client credentials) | v1 skeleton |
| `amazon` | Amazon catalog | Amazon Associates account + product API approval | later |
| `instacart` | — | No public consumer price API today; Instacart Developer Platform only creates shopping links | not planned; Google Shopping covers many of the same stores |

Each provider returns normalized `Offer` objects:
`source, retailer, title, url, image_url, price, quantity, unit, unit_price`.

**Unit price normalization** matters for groceries: a 3 lb pack of chicken at
$9 is cheaper than 1 lb at $4. Deal detection compares `unit_price`
(per lb, per gallon, per each) whenever it can be parsed, else falls back to `price`.

---

## 3. Architecture

```
┌──────────────┐   REST/JSON   ┌───────────────────┐      ┌──────────────┐
│  React + TS  │ ────────────▶ │  FastAPI (api)    │ ───▶ │  PostgreSQL  │
│  Tailwind +  │ ◀──────────── │  routes→services  │ ◀─── │              │
│  CSS Modules │   poll /notif │  →dao→models      │      └──────────────┘
└──────────────┘               └───────────────────┘             ▲
                                        ▲                        │
                               shares app package                │
                                        │                        │
                               ┌───────────────────┐             │
                               │  worker           │ ────────────┘
                               │  APScheduler:     │
                               │  check prices,    │ ───▶ providers (SerpApi, Kroger, mock)
                               │  detect deals,    │ ───▶ SMTP (Mailpit in dev)
                               │  send alerts      │
                               └───────────────────┘
```

Docker Compose services:

| Service | Image | Port | Purpose |
|---------|-------|------|---------|
| `db` | postgres:16-alpine | 5432 | Data |
| `backend` | ./backend | 8000 | FastAPI API (runs Alembic migrations on start) |
| `worker` | ./backend | — | Scheduled price checks + notifications |
| `frontend` | ./frontend | 5173 | Vite dev server |
| `mailpit` | axllent/mailpit | 8025 (UI), 1025 (SMTP) | Catches dev emails so you can view them |

### Backend layering (service + DAO)

```
api/routes/*      HTTP only: parse request, call a service, return schema
services/*        Business logic; no SQL, no HTTP details
dao/*             All database access; one DAO per aggregate
models/*          SQLAlchemy ORM tables
schemas/*         Pydantic request/response models
providers/*       External price sources behind PriceProvider
worker/*          Scheduler entry point; calls services
core/*            Settings, DB session, logging
```

Rules: routes never import DAOs; services never import FastAPI; DAOs never
call providers. `deal_detector.py` is a pure function so it is easy to unit test.

### Frontend structure

```
src/
  api/            fetch client + typed endpoint functions
  hooks/          useTrackedItems, useNotifications (polling), useSearch
  components/
    ui/           Button, Input, Card, Badge, Spinner (tiny, reusable)
    layout/       Header, NavBar, PageContainer
    search/       SearchBar, OfferCard, OfferList
    watchlist/    TrackForm, WatchItemCard, WatchList
    notifications/NotificationBell, NotificationItem
    charts/       PriceSparkline
  pages/          SearchPage, WatchlistPage, NotificationsPage
  types/          shared TS types
```

Each component lives in its own folder with `Component.tsx` +
`Component.module.css`. Layout/spacing uses Tailwind utilities; component‑specific
styles live in the CSS Module and use `@apply` with Tailwind tokens. Mobile‑first:
single column on phones, grids from `sm:`/`lg:` breakpoints.

---

## 4. Data model

```
users            id, email, display_name, created_at
tracked_items    id, user_id → users, query, category, preferred_unit,
                 target_price, drop_percent (default 15), zip_code,
                 sources (text[]), is_active, last_checked_at,
                 last_alerted_price, last_alerted_at, created_at
price_snapshots  id, tracked_item_id → tracked_items, source, retailer,
                 title, url, image_url, price, unit, unit_price, captured_at
                 INDEX (tracked_item_id, captured_at)
notifications    id, user_id, tracked_item_id, snapshot_id, reason,
                 title, message, channels (text[]), is_read, emailed_at, created_at
```

---

## 5. Deal detection rules

Run after each price check, using the **best (lowest) unit price** in that check:

1. **TARGET_HIT** — `best ≤ target_price` (if user set one).
2. **BELOW_BASELINE** — `best ≤ median(last 30 days of daily bests) × (1 − drop_percent/100)`,
   needs ≥ 5 days of history.
3. **ALL_TIME_LOW** — `best < min(all history)`, needs ≥ 7 days of history.

Anti‑spam:
- Skip if we already alerted within the cooldown (default 24h) **unless** the new
  price is lower than `last_alerted_price` by ≥ 2%.
- Max one email per item per day; in‑app notification always recorded.

---

## 6. API (v1)

| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/health` | Liveness + DB check |
| GET | `/api/search?q=milk&zip=02115` | Live search across enabled providers |
| GET | `/api/tracked-items` | List my watches with latest best price |
| POST | `/api/tracked-items` | Create a watch |
| PATCH | `/api/tracked-items/{id}` | Update target / pause |
| DELETE | `/api/tracked-items/{id}` | Remove |
| POST | `/api/tracked-items/{id}/check` | Check price now (manual) |
| GET | `/api/tracked-items/{id}/history` | Price history |
| GET | `/api/notifications?unread=true` | Notifications |
| POST | `/api/notifications/{id}/read` | Mark read |
| POST | `/api/notifications/read-all` | Mark all read |

v1 uses a single seeded demo user (`DEMO_USER_EMAIL`). Auth arrives in Phase 3.

---

## 7. Phases

### Phase 1 — Foundation (this branch: `init`)
- [x] Repo layout, Docker Compose (db, backend, worker, frontend, mailpit)
- [x] FastAPI app with layered routes → services → DAO → models
- [x] Alembic initial migration
- [x] Provider interface + mock provider + SerpApi/Kroger skeletons
- [x] Deal detector (pure) + unit tests
- [x] Notification service (in‑app + SMTP email)
- [x] Worker with APScheduler
- [x] React + Vite + TS + Tailwind v4 + CSS Modules, small components, 3 pages
- [ ] `docker compose up` smoke test on a machine with Docker

### Phase 2 — Real data
- [ ] Finish SerpApi Google Shopping provider (pagination, unit parsing from titles)
- [ ] Finish Kroger provider (OAuth token caching, location lookup by zip)
- [ ] Unit parser: "3 lb", "1 gal", "64 fl oz", "12 ct" → normalized unit price
- [ ] Provider rate limits + response caching (per query/zip, ~1h)
- [ ] Price history chart

### Phase 3 — Users & polish
- [ ] Auth (email + password or magic link, JWT)
- [ ] Per‑user notification settings (email on/off, quiet hours, digest)
- [ ] Web Push notifications (service worker) for "on app" alerts when tab is closed
- [ ] Server‑Sent Events instead of polling for in‑app notifications

### Phase 4 — Production
- [ ] Production Dockerfiles (gunicorn/uvicorn workers, nginx for static frontend)
- [ ] Real email provider (SES / Postmark / SendGrid) with SPF/DKIM
- [ ] CI: lint, type‑check, tests on every PR
- [ ] Observability: structured logs, error tracking

---

## 8. Running locally

```bash
cp .env.example .env          # add SERPAPI_KEY / KROGER_* later if you have them
docker compose up --build
```

- App: http://localhost:5173
- API docs: http://localhost:8000/docs
- Dev inbox (emails): http://localhost:8025

Backend tests without Docker:

```bash
cd backend && python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt && pytest
```

---

## 9. Open questions
- Which zip code(s) / stores matter most? (Drives Kroger vs Google Shopping priority.)
- How often to check? Default every 6h; SerpApi free tier limits this for many items.
- Should "cheap" include multi‑buy deals (e.g. 2 for $5)? Not in v1.
