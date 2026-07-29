# Juggernaut Capital Partners — AI Agent

AI-powered investment research platform for **WNBA** and **NWSL** opportunities.
Identifies and scores target investors, demonstrates market returns with live data,
and generates personalized outreach materials — all backed by GPT-4o.

## Problem Statement

Women's sports are experiencing rapid growth, but investors face challenges identifying different opportunities, evaluating the market potential, and connecting with the right stakeholders. Investment research is often fragmented across different sources, requiring significant manual analysis of market trends, financial data, and investor networks. 

Juggernaut addresses this challenge by automating the investment research process with AI agents. 

## Solution Description

Juggernaut AI provides an end-to-end investment itelligence platform that:

-Analyzes women's sports market trends and growth opportunities
-Evaluates potential investment returns using financial projections
-Identifies and scores relevant investors based on strategic fit
-Generates personalized investor outreach materials

##Solution Description

Juggernnaut AI provides an end-to-end investment intelligence platform that:

- Analyzes women's sports market trends and growth opportunities
- Evaluates potential investment returns using financial projections
- Identifies and scores relevant investors based on strategic fit
- Generates personalized investor outreach materials

The platform transforms complex market data into actionable investment insights.

**## AI Approach & Architecture**

Juggernaut uses a multi-agent AI architecture powered by GPT-4o:

### Market Analysis Agent
Analyzes league trends, market growth, and investment opportunities using collected sports and market data.

### Return Prediction Agent
Evaluates investment scenarios and generates projected financial outcomes including ROI, IRR, and MOIC analysis.

### Investor Discovery Agent
Identifies and ranks potential investors based on investment profile, relevance, and strategic alignment.

### Outreach Agent
Creates personalized investor communications and materials based on discovered opportunities.

The agents operate through a FastAPI backend connected to PostgreSQL, Redis, Celery, and a React dashboard.

## IBM Bob Development

IBM Bob was used as the primary development tool throughout the project.

Bob supported:
- AI agent architecture design
- Backend and frontend development
- Debugging and system improvements
- Security enhancements
- Testing and validation
- Production deployment preparation

## Selected Challenge Theme

**Wildcard Challenge**

Juggernaut AI demonstrates how AI agents can transform complex research workflows by combining market analysis, financial intelligence, investor discovery, and automated communication into one integrated platform.

---

## Architecture

| Layer | Technology | Port |
|---|---|---|
| Backend API | FastAPI + Python 3.11 | 8000 |
| Frontend | React + TypeScript + Vite | 5173 |
| Database | PostgreSQL 15 | 5432 |
| Cache / Queue | Redis 7 | 6379 |
| Worker | Celery | internal |
| AI | OpenAI GPT-4o (4 agents) | — |

---

## Local Setup

### Prerequisites

- Docker Desktop ≥ 4.x (with Compose v2)
- An OpenAI API key (`gpt-4o` access)

### 1 — Configure environment

```bash
cp backend/.env.example backend/.env
```

Edit `backend/.env` and set the required values:

```ini
OPENAI_API_KEY=sk-proj-...          # required
SECRET_KEY=<run: python -c "import secrets; print(secrets.token_hex(32))">
APP_ENV=production
DEBUG=False
ENABLE_AUTHENTICATION=True
```

### 2 — Build and start

```bash
docker compose build --no-cache
docker compose up -d
```

Wait ~40 s for the backend health check to pass:

```bash
docker compose ps   # juggernaut-backend should show "(healthy)"
```

### 3 — Run database migrations

On a **fresh database** (first run, or after `docker volume rm juggernaut-ai-agent_postgres_data`):

```bash
docker compose exec backend alembic upgrade head
```

Verify all 8 tables were created:

```bash
docker compose exec postgres psql -U juggernaut -d juggernaut_db -c "\dt"
```

Expected output: `alembic_version`, `data_sources`, `investors`, `market_analyses`,
`outreach_materials`, `reports`, `return_predictions`, `users`.

### 4 — Run the test suite

```bash
docker compose exec backend python -m pytest tests/ -v
# Expected: 70 passed, 3 warnings
```

### 5 — Open the app

| URL | Description |
|---|---|
| `http://localhost:5173` | Frontend (React dashboard) |
| `http://localhost:8000/health` | Backend health check |

> **Note:** `/docs`, `/redoc`, and `/openapi.json` are **intentionally hidden** in
> production mode. Set `APP_ENV=development` in `.env` to re-enable them for local
> exploration, then restart the backend.

---

## API Overview

All routes require JWT authentication except `GET /health` and `POST /api/v1/auth/register`.

```
POST /api/v1/auth/register          # Create account
POST /api/v1/auth/login             # Obtain JWT (form-encoded)
GET  /api/v1/auth/me                # Current user profile

POST /api/v1/investors/discover     # AI investor discovery (WNBA/NWSL focus)
GET  /api/v1/investors/             # List investors with filters
POST /api/v1/investors/score/{id}   # Score a specific investor

POST /api/v1/analysis/market        # Market analysis (WNBA or NWSL)
POST /api/v1/analysis/returns       # IRR/ROI return prediction

POST /api/v1/reports/generate       # Generate market/investment report
GET  /api/v1/reports/               # List reports
GET  /api/v1/reports/{id}           # Get report by ID

GET  /api/v1/dashboard/metrics      # Executive dashboard KPIs
GET  /api/v1/dashboard/market-trends
GET  /api/v1/dashboard/investor-stats

POST /api/v1/outreach/generate      # Generate personalised pitch materials
```

---

## AI Agents

| Agent | Purpose |
|---|---|
| **InvestorDiscoveryAgent** | Identifies and scores investors aligned with women's sports |
| **MarketAnalysisAgent** | Analyses viewership, attendance, sponsorship, media rights, sentiment |
| **ReturnPredictionAgent** | Models IRR/ROI across bull / base / bear scenarios |
| **OutreachAgent** | Writes emails, pitch decks, executive summaries, meeting briefs |

---

## Curated Investor Pipeline

The system ships with 8 pre-seeded investor profiles scored for WNBA/NWSL fit:

| Investor | Type | Score |
|---|---|---|
| Michele Kang / Kynisca Sports | Family Office | 91–95 |
| Sixth Street Partners | Private Equity | 88 |
| Arctos Partners | Private Equity | 85 |
| Serena Ventures | Venture Capital | 82 |
| ... 4 more | Various | 70–80 |

---

## Deployment Notes

### Production checklist

- [ ] `APP_ENV=production` (disables `/docs`, `/redoc`, `/openapi.json`)
- [ ] `SECRET_KEY` generated with `secrets.token_hex(32)` (≥ 32 chars)
- [ ] `DEBUG=False`
- [ ] `ENABLE_AUTHENTICATION=True`
- [ ] `CORS_ORIGINS` updated to include your production domain
- [ ] `OPENAI_API_KEY` scoped to a production key with spend limits
- [ ] Database password rotated and stored in a secrets manager
- [ ] `SENTRY_DSN` set for error monitoring (optional)

### Restart without data loss

PostgreSQL data is stored in a named Docker volume (`juggernaut-ai-agent_postgres_data`).
Restarting or rebuilding containers does **not** destroy data:

```bash
docker compose restart backend   # safe — volume persists
docker compose down && docker compose up -d  # also safe
```

To wipe the database (destructive):

```bash
docker compose down
docker volume rm juggernaut-ai-agent_postgres_data
docker compose up -d
docker compose exec backend alembic upgrade head
```

---

## Operations

Full operational procedures live in [`RUNBOOK.md`](RUNBOOK.md).
Quick reference below.

### Start / Stop / Restart

```bash
# Start all services (detached)
docker compose up -d

# Stop all services (data preserved)
docker compose down

# Restart a single service
docker compose restart backend
docker compose restart celery-worker

# View live logs
docker compose logs -f backend
docker compose logs -f celery-worker
```

### Update (new code, no schema change)

```bash
# Pull / copy new source into backend/
docker compose restart backend celery-worker   # bind-mount picks up changes immediately
```

### Update (with schema migration)

```bash
docker compose restart backend celery-worker
docker compose exec backend alembic upgrade head
```

### Health check

```bash
curl -s http://localhost:8000/health | python3 -m json.tool
docker compose ps                              # all services should show "Up" or "(healthy)"
```

### Run tests

```bash
docker compose exec backend python -m pytest tests/ -v
# Expected: 70 passed, 3 warnings
```

### Recover from a backup

See [`RUNBOOK.md §4`](RUNBOOK.md#4-backup--data-recovery) for full backup and restore procedures.

```bash
# Restore a pg_dump backup
docker compose exec -T postgres psql -U juggernaut juggernaut_db < backup_YYYYMMDD.sql
```

### Wipe and rebuild (destructive)

```bash
docker compose down
docker volume rm juggernaut-ai-agent_postgres_data
docker compose up -d
docker compose exec backend alembic upgrade head
```

---

## Made with IBM Bob
