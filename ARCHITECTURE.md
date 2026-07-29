# Juggernaut Capital Partners — AI Agent: Architecture Document

**Version:** 1.0.0-production  
**Released:** 2026-07-22  
**Status:** Production (GO decision confirmed)

---

## 1. System Overview

Juggernaut AI Agent is a multi-agent AI platform that identifies and engages investors
for WNBA and NWSL opportunities. It combines live market data collection, GPT-4o
reasoning, and a full-stack web application into a single deployable Docker Compose stack.

### Primary Capabilities

| Capability | Description |
|---|---|
| **Investor Discovery** | Identifies, scores, and ranks investors by women's sports fit using 8 curated profiles and AI scoring |
| **Market Analysis** | Analyses WNBA/NWSL viewership, attendance, sponsorship, media rights, and social sentiment |
| **Return Prediction** | Models IRR/ROI across bull/base/bear scenarios with comparable transaction benchmarks |
| **Outreach Generation** | Produces personalised pitch emails, decks, executive summaries, and meeting briefs |
| **Reporting** | Generates and persists structured investment reports to PostgreSQL |

---

## 2. High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        Docker Compose Network                   │
│                                                                 │
│  ┌──────────────┐    HTTP/REST     ┌──────────────────────────┐ │
│  │   Frontend   │ ────────────────▶│      Backend API         │ │
│  │  React/Vite  │ ◀────────────────│      FastAPI 0.109       │ │
│  │  :5173       │   JSON responses │      Python 3.11 :8000   │ │
│  └──────────────┘                  └──────────┬───────────────┘ │
│                                               │                 │
│                          ┌────────────────────┼────────────────┐│
│                          │                    │                ││
│                    ┌─────▼──────┐   ┌─────────▼──────┐        ││
│                    │ PostgreSQL │   │     Redis       │        ││
│                    │ 15-alpine  │   │   7-alpine      │        ││
│                    │   :5432    │   │     :6379       │        ││
│                    └────────────┘   └────────┬────────┘        ││
│                                              │                 ││
│                                   ┌──────────▼──────┐          ││
│                                   │  Celery Worker  │          ││
│                                   │  Background     │          ││
│                                   │  Tasks          │          ││
│                                   └─────────────────┘          ││
│                                                                 ││
└─────────────────────────────────────────────────────────────────┘│
                                  │ HTTPS
                              ┌───▼────┐
                              │OpenAI  │
                              │GPT-4o  │
                              └────────┘
```

---

## 3. Component Inventory

### 3.1 Backend — `juggernaut-ai-agent-backend`

| Item | Value |
|---|---|
| Base image | `python:3.11-slim` |
| Framework | FastAPI 0.109.0 |
| Runtime | Uvicorn 0.27.0, 2 workers |
| ORM | SQLAlchemy 2.0.25 |
| Auth | JWT (python-jose HS256), passlib bcrypt |
| Validation | Pydantic 2.5.3 |
| Rate limiting | slowapi 0.1.9 (60 req/min default) |
| Logging | loguru 0.7.2 |
| Monitoring | sentry-sdk 1.40.0 (optional) |
| Vector DB | ChromaDB 0.4.22 (RAG) |

**Process lifecycle:** Managed by uvicorn `--workers 2`. On startup,
`lifespan()` calls `init_db()` which verifies DB connectivity in production
(schema managed by alembic). On shutdown, the SQLAlchemy engine pool is disposed.

### 3.2 Frontend — `juggernaut-ai-agent-frontend`

| Item | Value |
|---|---|
| Base image | `node:18-alpine` |
| Framework | React 18 + TypeScript + Vite 5 |
| State / fetching | TanStack Query v5 |
| Routing | React Router v6 |
| Styling | Tailwind CSS |
| Charts | Recharts |
| Auth | JWT stored in `localStorage`, 401 interceptors redirect to `/login` |
| API service | `src/services/api.ts` — 60 s timeout, base URL `VITE_API_URL` |

### 3.3 PostgreSQL — `postgres:15-alpine`

| Item | Value |
|---|---|
| Version | PostgreSQL 15 |
| Database | `juggernaut_db` |
| User | `juggernaut` |
| Migration tool | Alembic 1.13.1 |
| Current head | `003` |
| Data volume | `juggernaut-ai-agent_postgres_data` (Docker named volume) |

#### Database Schema

| Table | Purpose | Key Columns |
|---|---|---|
| `users` | Authentication & RBAC | id, email, username, hashed_password, role (admin/analyst/viewer), is_active, last_login |
| `market_analyses` | Stored market analysis results | id, league, investment_score, recommendation, full_analysis (JSON) |
| `return_predictions` | Stored IRR/ROI predictions | id, irr, roi, full_prediction (JSON), market_analysis_id (FK) |
| `investors` | Discovered investor profiles | id, external_id (UNIQUE), name, investor_type, overall_score, fit_analysis (JSON) |
| `outreach_materials` | Generated pitch materials | id, investor_id (FK), material_type, content, subject_line |
| `reports` | Generated investment reports | id, report_type, title, executive_summary, created_at |
| `data_sources` | External data source registry | id, name, url, last_fetched |
| `alembic_version` | Migration state | version_num |

#### Migration History

| Revision | Description |
|---|---|
| `001` | Initial schema — 6 core tables |
| `002` | Add `users` table with RBAC roles, bcrypt password, unique email/username indexes, `updated_at` trigger |
| `003` | Add `last_login` column to `users` |

### 3.4 Redis — `redis:7-alpine`

| Purpose | Database index |
|---|---|
| Application cache | `redis://redis:6379/0` |
| Celery broker | `redis://redis:6379/1` |
| Celery results | `redis://redis:6379/2` |

Data volume: `juggernaut-ai-agent_redis_data`

### 3.5 Celery Worker — `juggernaut-ai-agent-celery-worker`

Same image as the backend. Runs `celery -A utils.celery_app worker --loglevel=info`.
Currently processes background investor persistence tasks. Connects to Redis broker.

---

## 4. AI Agent Architecture

All agents extend `BaseAgent` in [`backend/agents/base_agent.py`](backend/agents/base_agent.py),
which provides:
- OpenAI GPT-4o client initialisation from `OPENAI_API_KEY`
- Retry logic with exponential backoff (3 attempts, `tenacity`)
- Shared JSON extraction from markdown-wrapped or plain GPT responses
- Trailing-comma JSON cleanup before `json.loads`
- Timezone-aware timestamps

### Agent Registry

```
backend/agents/
├── __init__.py               — exports all 4 agents
├── base_agent.py             — BaseAgent: retry, JSON parse, shared client
├── market_analysis.py        — MarketAnalysisAgent
├── investor_discovery.py     — InvestorDiscoveryAgent
├── return_prediction.py      — ReturnPredictionAgent
└── outreach.py               — OutreachAgent
```

### Data Flow — Investor Discovery Request

```
POST /api/v1/investors/discover
        │
        ▼
InvestorCollector.collect()   ← reads 8 curated profiles
        │
        ▼
InvestorDiscoveryAgent.process()
        │  ┌─────────────────────────────────────┐
        │  │  GPT-4o prompt:                     │
        │  │  "Score these investors for WNBA/   │
        │  │   NWSL fit based on portfolio,      │
        │  │   AUM, womens_sports_focus..."       │
        │  └─────────────────────────────────────┘
        │
        ▼
InvestorDiscoveryResponse (scored + ranked)
        │
        ▼ (BackgroundTask)
save_investors() → PostgreSQL investors table
```

---

## 5. API Design

### Authentication Flow

```
1. POST /api/v1/auth/register  → 201 Created (UserResponse)
2. POST /api/v1/auth/login     → 200 OK { access_token, token_type, expires_in }
3. All protected routes        → Authorization: Bearer <jwt>
4. Token expiry                → 30 minutes (ACCESS_TOKEN_EXPIRE_MINUTES)
5. 401 Unauthorized            → redirect to /login (frontend interceptor)
```

### Route Groups

| Prefix | Router file | Auth |
|---|---|---|
| `/api/v1/auth` | `routes/auth.py` | Mixed (register/login public) |
| `/api/v1/analysis` | `routes/analysis.py` | Required |
| `/api/v1/investors` | `routes/investors.py` | Required |
| `/api/v1/outreach` | `routes/outreach.py` | Required |
| `/api/v1/reports` | `routes/reports.py` | Required |
| `/api/v1/dashboard` | `routes/dashboard.py` | Required |
| `/api/v1/rag` | `routes/rag.py` | Required |
| `/api/v1` | `routes/metrics.py` | Required |
| `/health` | `main.py` | Public |

### Security Controls

| Control | Implementation |
|---|---|
| JWT signing | HS256, `SECRET_KEY` (64-char hex), 30-min expiry |
| Password storage | bcrypt via passlib |
| CORS | Whitelist only — `CORS_ORIGINS` env var, no wildcard |
| Rate limiting | slowapi, 60 req/min per IP |
| Input validation | Pydantic v2 strict enums — invalid values → 422 |
| Error responses | Global handler strips exception detail — only generic 500 message |
| Docs | `/docs`, `/redoc`, `/openapi.json` disabled in `APP_ENV=production` |
| SQL injection | SQLAlchemy ORM parameterized queries throughout |
| Secret scrubbing | Sentry `before_send` hook strips headers, query params, stack locals |

---

## 6. Data Collectors

```
backend/collectors/
├── __init__.py
├── base_collector.py          — BaseCollector: aiohttp session, timeout, retry
├── sports_data_collector.py   — WNBA/NWSL attendance, viewership, sponsorship
│                                Fallback baseline data always returned
│                                Blocks 403/429/503 status codes
│                                aiohttp.ClientTimeout(total=30)
├── trends_collector.py        — Google Trends via pytrends
│                                collect(List[str]) → trend scores per keyword
└── investor_collector.py      — 8 curated investor profiles
                                 Filter by preferred_leagues, womens_sports_focus
```

---

## 7. Configuration

All configuration is loaded from environment variables via
[`backend/config/settings.py`](backend/config/settings.py) using `pydantic-settings`.
The `Settings` object is cached with `@lru_cache(maxsize=1)` — parsed once per process.

### Required Variables

| Variable | Description |
|---|---|
| `DATABASE_URL` | PostgreSQL DSN — set by docker-compose, overrides `.env` |
| `SECRET_KEY` | JWT signing key — min 32 chars, generate with `secrets.token_hex(32)` |
| `OPENAI_API_KEY` | GPT-4o access — required for all AI agent endpoints |

### Production-Critical Variables

| Variable | Production Value | Effect if Wrong |
|---|---|---|
| `APP_ENV` | `production` | `development` exposes `/docs` and `/redoc` |
| `DEBUG` | `False` | `True` enables uvicorn reload (dev only) |
| `ENABLE_AUTHENTICATION` | `True` | `False` disables auth guards application-wide |

---

## 8. Frontend Architecture

```
frontend/src/
├── App.tsx                    — Router, ProtectedRoute, ErrorBoundary, nav
├── components/
│   └── ErrorBoundary.tsx      — React error boundary (catches render errors)
├── pages/
│   ├── Login.tsx              — JWT login form
│   ├── Dashboard.tsx          — Executive KPIs, market health, insights
│   ├── MarketAnalysis.tsx     — WNBA/NWSL analysis form + results
│   ├── ReturnPrediction.tsx   — Investment scenario form + IRR/ROI results
│   └── InvestorDiscovery.tsx  — Discovery form + scored investor table
└── services/
    └── api.ts                 — Axios instance, JWT interceptors, 60 s timeout
                                 401 → clear localStorage → redirect /login
```

---

## 9. Deployment Topology (Docker Compose)

```
Host machine
├── Port 5173  →  juggernaut-frontend
├── Port 8000  →  juggernaut-backend
├── Port 5432  →  juggernaut-postgres   (internal: also :5432)
└── Port 6379  →  juggernaut-redis      (internal: also :6379)

Named volumes (host-managed, survive container restarts):
├── juggernaut-ai-agent_postgres_data   → /var/lib/postgresql/data
├── juggernaut-ai-agent_redis_data      → /data
└── juggernaut-ai-agent_juggernaut_data → /data  (ChromaDB + misc)

Source bind-mounts (host code → container):
├── ./backend  → /app   (backend + celery-worker)
└── ./frontend → /app   (frontend; node_modules excluded)
```

> **Note for cloud/CI deployment:** Remove bind-mounts and bake code into the
> image by removing the `volumes: - ./backend:/app` line in `docker-compose.yml`.
> This creates immutable, re-deployable image artifacts.

---

## 10. Known Limitations

| Limitation | Detail | Priority |
|---|---|---|
| Source bind-mounts | Code changes take effect immediately but images are not immutable | Medium — acceptable for current deployment model |
| `alembic upgrade head` requires version clear | On fresh DB, must `DELETE FROM alembic_version` before `upgrade head` if a stale stamp exists | Medium — add startup auto-migration to fix permanently |
| No HTTPS | Running HTTP on localhost ports — needs reverse proxy (nginx/Caddy) for public exposure | High before public launch |
| Celery has no healthcheck | Worker crash-loops silently; background investor save jobs may be lost | Medium |
| CORS limited to localhost | `CORS_ORIGINS` must be updated with production domain before public deployment | High before public launch |
| Sentry DSN not set | Error monitoring disabled until `SENTRY_DSN` is configured | Low — cosmetic |
| pyarrow not installed | DeprecationWarning from pandas/pytrends — no functional impact | Low |

---

*Made with IBM Bob*
