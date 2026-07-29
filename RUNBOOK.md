# Juggernaut Capital Partners — AI Agent: Production Runbook

**Version:** 1.0.0-production  
**Released:** 2026-07-22  
**Environment:** Docker Compose on a single host

---

## Table of Contents

1. [Environment Variables Reference](#1-environment-variables-reference)
2. [Docker Deployment Procedure](#2-docker-deployment-procedure)
3. [Database Migration & Rollback](#3-database-migration--rollback)
4. [Backup & Data Recovery](#4-backup--data-recovery)
5. [Monitoring](#5-monitoring)
6. [Troubleshooting](#6-troubleshooting)
7. [Production Launch Checklist](#7-production-launch-checklist)
8. [Disaster Recovery Checklist](#8-disaster-recovery-checklist)
9. [Day-to-Day Operations](#9-day-to-day-operations)

---

## 1. Environment Variables Reference

The file `backend/.env` is the single source of truth for runtime configuration.
It is **gitignored** — never commit it. Use `backend/.env.example` as the template.

### Full Variable Reference (no secret values)

```ini
# ── Application ───────────────────────────────────────────────────────────────
APP_NAME=Juggernaut AI Agent
APP_ENV=production            # MUST be "production" in prod. "development" exposes /docs
DEBUG=False                   # MUST be False in prod. True enables uvicorn --reload
API_VERSION=v1

# ── Server ────────────────────────────────────────────────────────────────────
HOST=0.0.0.0
PORT=8000

# ── Database ──────────────────────────────────────────────────────────────────
DATABASE_URL=postgresql://juggernaut:<password>@postgres:5432/juggernaut_db
# docker-compose environment block overrides this value at runtime
DATABASE_POOL_SIZE=10
DATABASE_MAX_OVERFLOW=20

# ── Redis ─────────────────────────────────────────────────────────────────────
REDIS_URL=redis://redis:6379/0
REDIS_CACHE_TTL=3600

# ── AI Models ─────────────────────────────────────────────────────────────────
OPENAI_API_KEY=<sk-proj-...>  # Required — gpt-4o access
ANTHROPIC_API_KEY=<sk-ant-...># Legacy — not used but kept for config compat
USE_OPENAI=True
DEFAULT_MODEL=gpt-4o
MODEL_TEMPERATURE=0.7
MAX_TOKENS=4096

# ── Vector Database ───────────────────────────────────────────────────────────
CHROMA_PERSIST_DIRECTORY=./data/chroma
CHROMA_COLLECTION_NAME=juggernaut_knowledge

# ── External Data Sources (optional — fallback data used if blank) ─────────────
ESPN_API_KEY=
SPORTS_REFERENCE_API_KEY=
CRUNCHBASE_API_KEY=
PITCHBOOK_API_KEY=

# ── Social Media APIs (optional) ──────────────────────────────────────────────
TWITTER_API_KEY=
TWITTER_API_SECRET=
TWITTER_BEARER_TOKEN=

# ── Email (required for Outreach Agent to send) ───────────────────────────────
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=<your-email>
SMTP_PASSWORD=<app-password>
EMAIL_FROM=noreply@juggernautcapital.com

# ── Security ──────────────────────────────────────────────────────────────────
SECRET_KEY=<64-char hex — generate: python -c "import secrets; print(secrets.token_hex(32))">
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# ── CORS ──────────────────────────────────────────────────────────────────────
CORS_ORIGINS=["http://localhost:3000","http://localhost:5173"]
# Add production domain: ["https://app.juggernautcapital.com","http://localhost:5173"]

# ── Celery ────────────────────────────────────────────────────────────────────
CELERY_BROKER_URL=redis://redis:6379/1
CELERY_RESULT_BACKEND=redis://redis:6379/2

# ── Monitoring ────────────────────────────────────────────────────────────────
SENTRY_DSN=               # Optional — set when Sentry project is provisioned
LOG_LEVEL=INFO

# ── Rate Limiting ─────────────────────────────────────────────────────────────
RATE_LIMIT_PER_MINUTE=60
RATE_LIMIT_PER_HOUR=1000

# ── Feature Flags ─────────────────────────────────────────────────────────────
ENABLE_OUTREACH_AGENT=True
ENABLE_RAG_SYSTEM=True
ENABLE_AUTHENTICATION=True    # MUST be True in production
```

### Security Notes

- `SECRET_KEY` must be ≥ 32 characters — validated on startup by Pydantic
- `OPENAI_API_KEY` — set spend limits on the OpenAI dashboard for the production key
- `DATABASE_URL` password should be rotated before public deployment and stored in a secrets manager
- Never log, print, or commit any of these values

---

## 2. Docker Deployment Procedure

### 2.1 First-time deployment (clean host)

```bash
# 1. Clone / copy project to host
cd /opt/juggernaut-ai-agent   # or wherever you deploy

# 2. Create production environment file
cp backend/.env.example backend/.env
# Edit backend/.env — fill in OPENAI_API_KEY, SECRET_KEY, and CORS_ORIGINS

# 3. Build all images from source (no cache)
docker compose build --no-cache

# 4. Start all services
docker compose up -d

# 5. Wait for backend to be healthy (~40 seconds)
docker compose ps

# 6. Run database migrations (required on first run)
docker compose exec backend alembic upgrade head

# 7. Verify tables were created
docker compose exec postgres psql -U juggernaut -d juggernaut_db -c "\dt"
# Expected: 8 tables including users, investors, market_analyses, etc.

# 8. Verify health
curl http://localhost:8000/health
# Expected: {"status":"healthy","service":"Juggernaut AI Agent","version":"v1"}
```

### 2.2 Standard re-deployment (code update)

```bash
# 1. Stop services (data volumes are preserved)
docker compose down

# 2. Pull latest code (if using git)
# git pull origin main

# 3. Rebuild changed images
docker compose build --no-cache

# 4. Start services
docker compose up -d

# 5. Run any new migrations
docker compose exec backend alembic upgrade head

# 6. Smoke check
curl http://localhost:8000/health
```

### 2.3 Container management

```bash
# View all containers and their health
docker compose ps

# View real-time logs (all services)
docker compose logs -f

# View logs for one service
docker compose logs -f backend
docker compose logs -f celery-worker
docker compose logs --tail=50 postgres

# Restart a single service (e.g., after .env change)
docker compose restart backend

# Stop everything without removing volumes
docker compose stop

# Start stopped stack
docker compose start

# Full teardown (KEEPS named volumes / data)
docker compose down

# Full teardown INCLUDING all data (DESTRUCTIVE)
docker compose down -v
```

### 2.4 Updating environment variables

```bash
# 1. Edit backend/.env
# 2. Restart backend (and celery if needed) to pick up changes
docker compose restart backend celery-worker
```

---

## 3. Database Migration & Rollback

### 3.1 Normal upgrade

```bash
# Apply all pending migrations to head
docker compose exec backend alembic upgrade head

# Check current revision
docker compose exec backend alembic current

# Show full migration history
docker compose exec backend alembic history --verbose
```

### 3.2 Fresh database migration (IMPORTANT)

If the database volume was just created (or wiped), the alembic version table
may be empty. Run a clean migration:

```bash
# Check current state
docker compose exec postgres psql -U juggernaut -d juggernaut_db \
  -c "SELECT * FROM alembic_version;" 2>/dev/null || echo "Table does not exist yet"

# If the version table exists but tables are missing (stale stamp), clear it first:
docker compose exec postgres psql -U juggernaut -d juggernaut_db \
  -c "DELETE FROM alembic_version;"

# Then run migrations
docker compose exec backend alembic upgrade head
```

### 3.3 Rolling back one revision

```bash
# Roll back to previous revision
docker compose exec backend alembic downgrade -1

# Roll back to a specific revision
docker compose exec backend alembic downgrade 002

# Roll back to empty database (DESTRUCTIVE — drops all tables)
docker compose exec backend alembic downgrade base
```

### 3.4 Creating a new migration

```bash
# Auto-generate from model changes
docker compose exec backend alembic revision --autogenerate -m "describe_the_change"

# Create empty migration shell
docker compose exec backend alembic revision -m "describe_the_change"

# The new file appears in backend/alembic/versions/
# Review it before applying — autogenerate is not always complete
```

### 3.5 Migration file location

```
backend/alembic/
├── env.py                           — SQLAlchemy 2.0 engine.begin() setup
├── alembic.ini                      — placeholder sqlalchemy.url (env.py overrides)
└── versions/
    ├── 001_initial_schema.py        — 6 core tables
    ├── 002_add_users_table.py       — users table + RBAC enum + indexes + trigger
    └── 003_add_last_login_to_users.py — last_login column
```

---

## 4. Backup & Data Recovery

### 4.1 PostgreSQL backup

#### Manual backup

```bash
# Dump to SQL file (timestamped)
docker compose exec postgres pg_dump \
  -U juggernaut juggernaut_db \
  > backup_$(date +%Y%m%d_%H%M%S).sql

# Dump compressed
docker compose exec postgres pg_dump \
  -U juggernaut -Fc juggernaut_db \
  > backup_$(date +%Y%m%d_%H%M%S).dump
```

#### Automated daily backup (cron example)

```bash
# Add to crontab: crontab -e
# Run at 02:00 daily, keep 30 days
0 2 * * * cd /opt/juggernaut-ai-agent && \
  docker compose exec -T postgres pg_dump -U juggernaut juggernaut_db \
  | gzip > /backups/juggernaut_$(date +\%Y\%m\%d).sql.gz && \
  find /backups -name "juggernaut_*.sql.gz" -mtime +30 -delete
```

#### Restore from backup

```bash
# Stop the backend so no writes occur during restore
docker compose stop backend celery-worker

# Drop and recreate the database
docker compose exec postgres psql -U juggernaut \
  -c "DROP DATABASE IF EXISTS juggernaut_db;"
docker compose exec postgres psql -U juggernaut \
  -c "CREATE DATABASE juggernaut_db;"

# Restore from SQL file
docker compose exec -T postgres psql -U juggernaut juggernaut_db \
  < backup_20260722_120000.sql

# Or restore from compressed dump
docker compose exec -T postgres pg_restore \
  -U juggernaut -d juggernaut_db < backup_20260722_120000.dump

# Restart services
docker compose start backend celery-worker

# Verify
docker compose exec postgres psql -U juggernaut -d juggernaut_db -c "\dt"
```

### 4.2 Redis backup

Redis data is ephemeral cache and queue state — no business data is stored there.
If Redis data is lost, the system recovers automatically when containers restart.
PostgreSQL is the system of record.

If you need to back up Redis state (e.g., Celery task queue):

```bash
# Copy RDB snapshot
docker compose exec redis redis-cli BGSAVE
docker compose cp redis:/data/dump.rdb ./redis_backup_$(date +%Y%m%d).rdb
```

### 4.3 ChromaDB (vector store) backup

```bash
# ChromaDB persists to ./backend/data/chroma/
# Back up the entire directory
tar -czf chroma_backup_$(date +%Y%m%d).tar.gz \
  juggernaut-ai-agent/backend/data/chroma/
```

### 4.4 Source code

The source tree under `juggernaut-ai-agent/` is the canonical artifact.
Back up or version-control the entire directory excluding:
- `backend/.env` (secrets — manage separately)
- `backend/data/chroma/` (rebuildable)
- `node_modules/`, `__pycache__/`, `*.pyc`

---

## 5. Monitoring

### 5.1 Container health

```bash
# One-line status of all containers
docker compose ps

# Container resource usage (CPU/memory/network)
docker stats

# Filter to just Juggernaut containers
docker stats $(docker compose ps -q)
```

#### Expected healthy state

```
juggernaut-backend         Up (healthy)    — health check: curl /health every 30s
juggernaut-postgres        Up (healthy)    — health check: pg_isready every 10s
juggernaut-redis           Up (healthy)    — health check: redis-cli ping every 10s
juggernaut-frontend        Up              — no health check (Vite dev server)
juggernaut-celery-worker   Up              — no health check (connected to Redis)
```

### 5.2 Backend API monitoring

```bash
# Health endpoint (no auth required)
curl http://localhost:8000/health
# {"status":"healthy","service":"Juggernaut AI Agent","version":"v1"}

# Check recent backend logs for errors
docker compose logs backend --tail=100 | grep -i "error\|exception\|critical"

# Count 5xx responses in logs (last 5 minutes)
docker compose logs backend --since=5m | grep "HTTP/1.1\" 5"

# Live log stream — watch for errors
docker compose logs -f backend | grep --line-buffered -i "ERROR\|CRITICAL"
```

### 5.3 PostgreSQL monitoring

```bash
# Active connections
docker compose exec postgres psql -U juggernaut -d juggernaut_db \
  -c "SELECT count(*) FROM pg_stat_activity WHERE state='active';"

# Database size
docker compose exec postgres psql -U juggernaut -d juggernaut_db \
  -c "SELECT pg_size_pretty(pg_database_size('juggernaut_db'));"

# Row counts per table
docker compose exec postgres psql -U juggernaut -d juggernaut_db -c "
  SELECT relname AS table, n_live_tup AS rows
  FROM pg_stat_user_tables ORDER BY n_live_tup DESC;"

# Slow query log (requires pg_stat_statements)
docker compose exec postgres psql -U juggernaut -d juggernaut_db \
  -c "SELECT query, calls, mean_exec_time FROM pg_stat_statements ORDER BY mean_exec_time DESC LIMIT 10;"
```

### 5.4 Redis monitoring

```bash
# Redis info summary
docker compose exec redis redis-cli info | grep -E "used_memory_human|connected_clients|keyspace"

# List all keys (use with caution in production)
docker compose exec redis redis-cli keys "*"

# Monitor live commands
docker compose exec redis redis-cli monitor
```

### 5.5 Celery monitoring

```bash
# Check worker is alive
docker compose exec celery-worker celery -A utils.celery_app inspect ping

# List active tasks
docker compose exec celery-worker celery -A utils.celery_app inspect active

# Worker logs
docker compose logs celery-worker --tail=50
```

### 5.6 Sentry (when configured)

Set `SENTRY_DSN` in `backend/.env` and restart the backend. All unhandled exceptions
will be forwarded to Sentry with:
- Request URL and method (no query params — scrubbed)
- HTTP headers (Authorization scrubbed)
- Stack trace (local variables scrubbed)
- Environment tag (`APP_ENV`)
- Sample rate: 10% traces in production, 100% in development

---

## 6. Troubleshooting

### 6.1 Backend fails to start

**Symptom:** `juggernaut-backend` shows `Up (unhealthy)` or `Exit 1`

```bash
docker compose logs backend --tail=50
```

| Error message | Cause | Fix |
|---|---|---|
| `Database initialization failed` | Postgres not ready or wrong `DATABASE_URL` | Check postgres is healthy: `docker compose ps` |
| `secret_key must be at least 32 characters` | `SECRET_KEY` in `.env` is too short | Regenerate: `python -c "import secrets; print(secrets.token_hex(32))"` |
| `ModuleNotFoundError` | Missing dependency | Rebuild: `docker compose build --no-cache backend` |
| `address already in use :8000` | Port conflict on host | `lsof -i :8000` then stop conflicting process |
| `ENABLE_AUTHENTICATION` missing | Stale `.env` | Copy from `.env.example`, fill required values |

### 6.2 Register/login returns 500

**Symptom:** `POST /api/v1/auth/register` → `{"status":"error","message":"Internal server error"}`

```bash
docker compose logs backend --tail=20 | grep -v "GET\|POST\|HEAD"
```

| Log error | Cause | Fix |
|---|---|---|
| `relation "users" does not exist` | Migrations not run (stale alembic_version) | See §3.2 above — clear version then `alembic upgrade head` |
| `invalid input value for enum userrole` | ORM enum mismatch (should not occur in v1.0.0) | Rebuild image |
| `null value in column "updated_at"` | ORM model mismatch (fixed in v1.0.0) | Pull latest source, rebuild |
| `Illegal header value b'Bearer '` | Empty token in request — login failed before authenticated call | Fix login step first |

### 6.3 Migrations produce no tables

**Symptom:** `alembic upgrade head` reports success but `\dt` shows only `alembic_version`

**Root cause:** Stale version stamp in `alembic_version` prevents DDL from running.

```bash
# Fix procedure
docker compose exec postgres psql -U juggernaut -d juggernaut_db \
  -c "DELETE FROM alembic_version;"
docker compose exec backend alembic upgrade head
docker compose exec postgres psql -U juggernaut -d juggernaut_db -c "\dt"
# Now shows all 8 tables
```

### 6.4 Celery worker crash-loops

**Symptom:** `juggernaut-celery-worker` restarts repeatedly

```bash
docker compose logs celery-worker --tail=20
```

| Error | Cause | Fix |
|---|---|---|
| `The module utils.celery_app was not found` | `celery_app.py` missing (fixed in v1.0.0) | Pull latest source, rebuild |
| `Error connecting to Redis` | Redis not ready | Ensure Redis is healthy, restart worker |
| `Import error in task module` | Code error in task | Check logs, fix code, rebuild |

### 6.5 Frontend shows blank page or login loop

```bash
docker compose logs frontend --tail=20
```

| Symptom | Cause | Fix |
|---|---|---|
| Blank page | Vite build error | Check frontend logs for TypeScript errors |
| Login loop (keeps redirecting to /login) | `access_token` not being stored in localStorage | Check browser console for CORS errors — verify `CORS_ORIGINS` includes frontend origin |
| API calls fail with CORS error | Wrong or missing origin in `CORS_ORIGINS` | Add frontend URL to `CORS_ORIGINS` in `.env`, restart backend |
| 401 on all requests | Token expired or invalid `SECRET_KEY` | Log out, log back in; or rotate `SECRET_KEY` and re-register |

### 6.6 OpenAI API errors

```bash
docker compose logs backend | grep -i "openai\|gpt\|api_key"
```

| Error | Cause | Fix |
|---|---|---|
| `AuthenticationError` | Invalid `OPENAI_API_KEY` | Update key in `.env`, restart backend |
| `RateLimitError` | API quota exceeded | Check OpenAI dashboard, increase limits or reduce request rate |
| `APIConnectionError` | No outbound internet from container | Check Docker networking, firewall rules |
| Agent returns fallback data | GPT call failed, BaseAgent returned baseline | Inspect logs for the specific error; check API key validity |

### 6.7 PostgreSQL won't accept connections

```bash
docker compose logs postgres --tail=20
```

| Error | Cause | Fix |
|---|---|---|
| `FATAL: database "juggernaut" does not exist` | pg_isready healthcheck probe (benign) | Ignore — this is the healthcheck using default db name |
| `FATAL: password authentication failed` | Wrong password in `DATABASE_URL` | Verify password matches `POSTGRES_PASSWORD` in docker-compose.yml |
| `could not connect to server` | Postgres container not running | `docker compose start postgres`, then restart backend |

---

## 7. Production Launch Checklist

Complete this checklist before each production deployment.

### Environment

- [ ] `APP_ENV=production` in `backend/.env`
- [ ] `DEBUG=False` in `backend/.env`
- [ ] `ENABLE_AUTHENTICATION=True` in `backend/.env`
- [ ] `SECRET_KEY` is a cryptographically random 32+ character string
- [ ] `OPENAI_API_KEY` is a valid production-scoped key with spend limits set
- [ ] `CORS_ORIGINS` includes the correct production frontend domain
- [ ] `backend/.env` is NOT tracked in git / source control
- [ ] No placeholder values remain (grep for `your_` or `CHANGE_ME`)

### Docker & Infrastructure

- [ ] `docker compose build --no-cache` completed without errors
- [ ] `docker compose up -d` — all 5 containers running
- [ ] `juggernaut-backend` shows `(healthy)` in `docker compose ps`
- [ ] `juggernaut-postgres` shows `(healthy)`
- [ ] `juggernaut-redis` shows `(healthy)`

### Database

- [ ] `alembic upgrade head` completed successfully
- [ ] `\dt` shows all 8 expected tables
- [ ] `alembic current` shows `003 (head)`

### Functional Verification

- [ ] `GET /health` → `{"status":"healthy"}`
- [ ] `GET /docs` → `404` (docs hidden in production)
- [ ] `POST /api/v1/auth/register` → `201` (new user created)
- [ ] `POST /api/v1/auth/login` → `200` with `access_token`
- [ ] `GET /api/v1/dashboard/metrics` → `200` with `market_health`
- [ ] `POST /api/v1/investors/discover` → `200` with investors
- [ ] Unauthenticated `GET /api/v1/dashboard/metrics` → `401`
- [ ] `POST /api/v1/analysis/market` with `league=NBA` → `422`

### Test Suite

- [ ] `docker compose exec backend python -m pytest tests/ -v` → 70/70 passed

### Security

- [ ] Confirmed: no API keys, passwords, or tokens in any committed file
- [ ] Confirmed: CORS does not allow wildcard origins
- [ ] Confirmed: `/docs` and `/openapi.json` return 404

### Backup

- [ ] Initial database backup taken before go-live
- [ ] Backup restore procedure tested against a copy
- [ ] Backup schedule configured (cron or equivalent)

---

## 8. Disaster Recovery Checklist

Use this checklist when the production system is fully down or data is corrupted.

### Assess severity

- [ ] Are containers running? → `docker compose ps`
- [ ] Are volumes intact? → `docker volume ls | grep juggernaut`
- [ ] Is the host machine reachable?
- [ ] When was the last known-good backup?

### Container failure (no data loss)

- [ ] `docker compose down`
- [ ] `docker compose up -d`
- [ ] Wait for health checks to pass
- [ ] `docker compose exec backend alembic current` — verify migration state
- [ ] If migration state is wrong, see §3.2 (stale stamp fix)
- [ ] Run smoke check: `curl http://localhost:8000/health`

### Database corruption or accidental deletion

- [ ] `docker compose stop backend celery-worker`
- [ ] Identify last good backup file
- [ ] Drop and recreate the database (§4.1 restore procedure)
- [ ] Restart backend: `docker compose start backend celery-worker`
- [ ] Verify tables: `docker compose exec postgres psql -U juggernaut -d juggernaut_db -c "\dt"`
- [ ] Run smoke check
- [ ] Document the incident: time of failure, data loss window, cause

### Host machine failure (full rebuild)

- [ ] Provision new host with Docker Engine + Compose v2
- [ ] Transfer source code to new host
- [ ] Transfer latest backup file to new host
- [ ] Copy `backend/.env` from secure secrets store (never store in git)
- [ ] `docker compose build --no-cache`
- [ ] `docker compose up -d`
- [ ] Restore database from backup (§4.1)
- [ ] `docker compose exec backend alembic current` — verify `003 (head)`
- [ ] Run full smoke check
- [ ] Update DNS/load balancer to point to new host IP

### Secret key rotation (suspected compromise)

> **WARNING:** Rotating `SECRET_KEY` invalidates ALL existing JWT tokens.
> All users will be logged out immediately.

- [ ] Generate new key: `python -c "import secrets; print(secrets.token_hex(32))"`
- [ ] Update `SECRET_KEY` in `backend/.env`
- [ ] `docker compose restart backend`
- [ ] Notify users to log in again
- [ ] Rotate `OPENAI_API_KEY` on the OpenAI dashboard if also suspected

---

## 9. Day-to-Day Operations

### Start the system

```bash
cd /opt/juggernaut-ai-agent
docker compose up -d
# Wait ~40s for backend health check
docker compose ps
```

### Stop the system (preserve all data)

```bash
docker compose stop
# Data volumes are not affected
```

### Restart the system

```bash
docker compose restart
# or restart just the backend:
docker compose restart backend
```

### Restart after a code change

```bash
# If using volume-mount deployment (source code on host):
docker compose restart backend celery-worker
# Changes take effect immediately — no rebuild needed

# If using immutable image deployment:
docker compose build --no-cache backend celery-worker
docker compose up -d --no-deps backend celery-worker
docker compose exec backend alembic upgrade head
```

### Apply a configuration change (`.env` edit)

```bash
# 1. Edit backend/.env
# 2. Restart the affected services
docker compose restart backend celery-worker
```

### Update to a new version

```bash
# 1. Backup current database
docker compose exec -T postgres pg_dump -U juggernaut juggernaut_db \
  > backup_pre_upgrade_$(date +%Y%m%d_%H%M%S).sql

# 2. Stop services
docker compose down

# 3. Update source code
# (copy new files or git pull)

# 4. Rebuild images
docker compose build --no-cache

# 5. Start
docker compose up -d

# 6. Run any new migrations
docker compose exec backend alembic upgrade head

# 7. Verify
curl http://localhost:8000/health
docker compose exec backend python -m pytest tests/ -v
```

### Wipe and rebuild from scratch (DESTRUCTIVE)

```bash
# Take a backup first if you need to preserve data
docker compose exec -T postgres pg_dump -U juggernaut juggernaut_db \
  > backup_$(date +%Y%m%d).sql

# Tear down everything including volumes
docker compose down -v

# Rebuild
docker compose build --no-cache
docker compose up -d

# Fresh migration
docker compose exec backend alembic upgrade head
```

### Add a new user via API

```bash
# Register
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "newuser@juggernautcapital.com",
    "username": "newuser",
    "password": "SecurePass123!",
    "full_name": "New User",
    "role": "analyst"
  }'
```

Available roles: `admin`, `analyst`, `viewer`

### Check the current release version

```bash
# From the health endpoint
curl http://localhost:8000/health

# From alembic migration head (database schema version)
docker compose exec backend alembic current

# From Docker image creation time
docker inspect juggernaut-ai-agent-backend | grep Created
```

---

## Appendix: Quick Reference Commands

```bash
# ─── Status ───────────────────────────────────────────────────────────────────
docker compose ps                          # container status
docker stats                               # resource usage
docker compose logs -f backend             # live backend logs
docker compose exec backend alembic current # migration state

# ─── Health ───────────────────────────────────────────────────────────────────
curl http://localhost:8000/health

# ─── Tests ────────────────────────────────────────────────────────────────────
docker compose exec backend python -m pytest tests/ -v

# ─── Database ─────────────────────────────────────────────────────────────────
docker compose exec postgres psql -U juggernaut -d juggernaut_db
docker compose exec backend alembic upgrade head
docker compose exec backend alembic downgrade -1

# ─── Backup ───────────────────────────────────────────────────────────────────
docker compose exec -T postgres pg_dump -U juggernaut juggernaut_db > backup.sql

# ─── Restart ──────────────────────────────────────────────────────────────────
docker compose restart backend
docker compose restart                     # all containers

# ─── Rebuild ──────────────────────────────────────────────────────────────────
docker compose build --no-cache
docker compose up -d
```

---

*Made with IBM Bob*
