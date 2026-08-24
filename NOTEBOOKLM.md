# Juggernaut Capital Partners — AI Agent System
## Technical & Business Intelligence Document
### Prepared for NotebookLM · Juggernaut Capital Partners

---

## Overview

Juggernaut Capital Partners is an investment firm targeting high-growth opportunities in women's professional sports, specifically the Women's National Basketball Association (WNBA) and the National Women's Soccer League (NWSL). The Juggernaut AI Agent is a full-stack, production-grade artificial intelligence platform built to support this investment thesis by automating market research, financial modelling, investor identification, and outreach generation.

The system was built for the IBM AI Builders Challenge and runs as a containerised application using Docker, Python, FastAPI, OpenAI GPT-4o, ChromaDB, PostgreSQL, and a React/TypeScript frontend.

The core premise is straightforward: women's professional sports are experiencing exceptional, measurable growth across every commercial metric — viewership, attendance, sponsorship revenue, and media rights valuations — and institutional capital has not yet fully caught up to that growth. Juggernaut AI exists to close that information and execution gap for investors.

---

## The Investment Thesis

### Why Women's Professional Sports, Why Now

Women's professional sports leagues are at an inflection point. The following verified data points, drawn from Nielsen, Sports Business Journal, and league official reports, define the opportunity:

**WNBA — 2024 Season Baseline**
- Average viewership: 505,000 per game (21% year-over-year growth)
- Peak playoff viewership: 1,200,000 per game
- Average attendance: 6,615 per game (16% year-over-year growth)
- Capacity utilization: 78%
- Major sponsors: Nike, AT&T, Google, Coca-Cola, Anheuser-Busch, CarMax, MGM Resorts, American Express, Deloitte
- 12 teams across major US markets: Las Vegas, New York, Connecticut, Minneapolis, Phoenix, Seattle, Chicago, Los Angeles, Indianapolis, Atlanta, Washington DC, Dallas

**NWSL — 2024 Season Baseline**
- Average viewership: 440,000 per game (28% year-over-year growth)
- Peak viewership: 900,000 per game
- Average attendance: 8,500 per game (22% year-over-year growth)
- Capacity utilization: 72%
- Major sponsors: Nike, Budweiser, Google, Ally Financial, Verizon, Nationwide, Secret Deodorant, Visa
- 13 teams including recent expansions: Portland, Seattle, New York, North Carolina, Chicago, Houston, Orlando, Washington DC, Kansas City, San Diego, Los Angeles (Angel City), Louisville, Bay Area (2024 expansion)

**Key growth drivers:**
1. Caitlin Clark effect — record-breaking viewership for Indiana Fever games in 2024
2. New media rights deals driving league revenue and valuation expansion
3. ESG and gender-equity mandates pushing institutional capital toward women's sports
4. Franchise valuations still at a fraction of comparable men's league properties
5. Rapid audience expansion among younger demographics and streaming viewers

---

## The AI Agent System

### What It Does

The Juggernaut AI Agent automates four core investment activities that would otherwise require teams of analysts, consultants, and business development professionals:

1. **Market Analysis** — Analyzes WNBA and NWSL market data across viewership, attendance, sponsorship, media rights, and social sentiment. Produces investment scores (0–10) and recommendations (Strong Buy / Buy / Hold / Sell).

2. **Return Prediction** — Builds 5-year financial models for a given investment scenario. Outputs IRR, ROI, MOIC, and scenario analysis (bull / base / bear cases) with risk factor assessment.

3. **Investor Discovery** — Identifies and scores institutional investors on a 0–100 fit scale based on their sports investment history, women's sports focus, investment capacity, geographic alignment, and industry network strength. Recommends a personalised outreach approach for each investor.

4. **Outreach Generation** — Writes investor-specific pitch emails, executive summaries, pitch deck outlines, and meeting briefs using the investor's background, market data, and financial projections as inputs.

---

## System Architecture

### Technology Stack

| Layer | Technology |
|---|---|
| Frontend | React 18 + TypeScript + Vite + TailwindCSS |
| Backend API | Python 3.11 + FastAPI + Uvicorn |
| AI Model | OpenAI GPT-4o (gpt-4o) |
| Database | PostgreSQL (primary) + SQLite (test/dev) |
| Vector Database | ChromaDB (persisted to disk) |
| Cache / Queue | Redis + Celery |
| Monitoring | Sentry + Loguru structured logs |
| Containerisation | Docker + Docker Compose |

### Deployment Architecture (Docker)

Five containers run in a single Docker Compose stack:

- **frontend** — React SPA served by Vite dev server (port 5173)
- **backend** — FastAPI application (port 8000)
- **db** — PostgreSQL 15
- **redis** — Redis 7
- **worker** — Celery background task worker

All containers communicate on a private Docker bridge network. The backend and frontend have health checks configured.

### API Structure

The FastAPI backend exposes a versioned REST API at `/api/v1/`. All routes except `/health` and the auth endpoints require a valid JWT Bearer token.

**Authentication routes** (`/api/v1/`)
- `POST /register` — Create a new user account
- `POST /login` — Authenticate and receive a JWT access token

**Analysis routes** (`/api/v1/analysis/`)
- `POST /market` — Run market analysis for WNBA or NWSL
- `POST /returns` — Generate return prediction
- `GET /market/{analysis_id}` — Retrieve a saved analysis
- `GET /returns/{prediction_id}` — Retrieve a saved prediction
- `GET /market/league/{league}` — List recent analyses for a league

**Investor routes** (`/api/v1/investors/`)
- `POST /discover` — Discover and score investors matching criteria
- `GET /` — List all investors in the database
- `GET /{investor_id}` — Get a specific investor profile
- `POST /score/{investor_id}` — Re-score a specific investor
- `PUT /{investor_id}/contact` — Mark an investor as contacted

**Outreach routes** (`/api/v1/outreach/`)
- `POST /generate` — Generate outreach material (email, pitch deck, executive summary, meeting brief)

**Dashboard routes** (`/api/v1/dashboard/`)
- `GET /metrics` — Executive dashboard KPIs
- `GET /market-trends` — Time-series trend data for charts
- `GET /investor-stats` — Investor pipeline statistics

**RAG routes** (`/api/v1/rag/`)
- `POST /query` — Query the knowledge base using vector similarity search
- `POST /ingest` — Ingest documents into the knowledge base

---

## AI Agent Design

### Base Agent Architecture

All four AI agents inherit from a shared `BaseAgent` class (`backend/agents/base_agent.py`). The base class provides:

- **OpenAI API integration** — Direct integration with `openai.OpenAI` client using GPT-4o
- **Retry logic** — Automatic retry on transient errors (rate limits, connection resets, timeouts) with exponential backoff: 3 attempts, 2-second base delay doubling each retry
- **Shared JSON parsing** — Robust extraction of JSON from model responses, handling markdown code fences, Python-style numeric underscores, and trailing commas
- **Context formatting** — Converts Python dicts to structured context strings for model prompts
- **Timezone-aware timestamps** — All timestamps are UTC ISO-8601 strings

The base agent always uses OpenAI directly. AutoGen integration is disabled — it is preserved in the API for compatibility but routes are always directed to OpenAI.

### Market Analysis Agent

**File:** `backend/agents/market_analysis.py`  
**Name:** Market Analyst  
**System prompt focus:** Sports market analyst specialising in WNBA and NWSL

**Inputs:**
- `league`: "WNBA" or "NWSL"
- `timeframe`: "1Y", "3Y", "5Y", or "10Y"
- `market_data`: Optional pre-collected market data
- `use_real_data`: Boolean (default: true)

**Process:**
1. Collect real-world data via `SportsDataCollector` (live scraping with fallback) and `TrendsCollector` (Google Trends)
2. Build a structured analysis prompt requesting specific JSON output format
3. Send to GPT-4o with market data as context
4. Parse JSON response into typed structure
5. Save analysis to PostgreSQL database in background

**Output schema:**
```json
{
  "viewership": { "current": 505000, "yoy_growth": 0.21, "trend": "increasing", "forecast_2027": 750000 },
  "attendance": { "avg_per_game": 6615, "yoy_growth": 0.16, "capacity_utilization": 0.78 },
  "sponsorship": { "total_revenue": 120, "yoy_growth": 0.18, "major_sponsors": ["Nike", "AT&T", "Google"] },
  "media_rights": { "current_deal_value": 2400, "expiration": "2028", "projected_next_deal": 7500 },
  "sentiment": { "score": 0.78, "trending_topics": ["WNBA", "WNBAPlayoffs"] },
  "investment_score": 8.2,
  "recommendation": "Strong Buy",
  "key_opportunities": ["..."],
  "key_risks": ["..."]
}
```

### Return Prediction Agent

**File:** `backend/agents/return_prediction.py`  
**Name:** Financial Analyst  
**System prompt focus:** Sports franchise valuations and investment return modelling

**Inputs:**
- `league`: "WNBA" or "NWSL"
- `investment_scenario`: Initial investment amount, ownership stake, investment date
- `market_analysis`: Optional prior market analysis
- `financial_data`: Optional historical financial data

**Process:**
1. Build financial modelling prompt with investment parameters
2. Send to GPT-4o for 5-year revenue forecast, valuation model, and scenario analysis
3. Parse structured JSON response
4. Save prediction to PostgreSQL database in background

**Output schema:**
```json
{
  "investment_scenario": { "initial_investment": 50000000, "ownership_stake": 0.15, "investment_date": "2026-Q3" },
  "revenue_forecast": { "2027": 0, "2028": 0, "2029": 0, "2030": 0, "2031": 0 },
  "valuation_forecast": { "2027": 0, "2028": 0, "2029": 0, "2030": 0, "2031": 0 },
  "returns": { "irr": 0.22, "roi_5_year": 2.4, "moic": 2.4, "payback_period_years": 4 },
  "scenarios": {
    "best_case": { "irr": 0.35, "roi": 3.5 },
    "base_case": { "irr": 0.22, "roi": 2.4 },
    "worst_case": { "irr": 0.08, "roi": 1.2 }
  },
  "risk_factors": ["Media rights renegotiation risk", "Player retention risk", "..."]
}
```

### Investor Discovery Agent

**File:** `backend/agents/investor_discovery.py`  
**Name:** Investor Scout  
**System prompt focus:** Investor relations, portfolio analysis, women's sports ESG alignment

**Scoring model (0–100):**
| Criterion | Weight | Description |
|---|---|---|
| Sports Investment History | 40% | Previous investments in sports properties |
| Women's Sports Focus | 30% | Demonstrated interest in women's sports or gender equity |
| Investment Capacity | 15% | AUM and typical check size alignment |
| Geographic Alignment | 10% | Location and market focus |
| Network Strength | 5% | Connections and influence in sports industry |

**Curated real investor database** (sourced from public records):

| Investor | Type | AUM | Womens Sports |
|---|---|---|---|
| Arctos Partners | Private Equity | $10B | None on record |
| RedBird Capital Partners | Private Equity | $7.5B | NWSL expansion discussions |
| Sixth Street Partners | Private Equity | $70B | None on record |
| Harris Blitzer Sports & Entertainment | Family Office | $5B | NJ/NY Gotham FC (NWSL) |
| Willow Bay & Bob Iger | HNWI | $1B | Angel City FC (NWSL) — controlling stake |
| Michele Kang / Kynisca Sports | HNWI | $800M | Washington Spirit, OL Féminin, London City Lionesses |
| The Carlyle Group | Private Equity | $376B | None on record |
| Apollo Global Management | Private Equity | $523B | None on record |

**Process:**
1. Collect and filter investors from `InvestorCollector` based on search criteria (type, min AUM, sports focus, women's sports experience)
2. Build discovery prompt with filtered investor data as context
3. Send to GPT-4o for AI-scored fit analysis
4. Parse and return ranked investor list with recommended approach

**Output per investor:**
```json
{
  "investor_id": "unique_id",
  "name": "Investor Name",
  "type": "Private Equity",
  "score": 87,
  "fit_analysis": {
    "sports_history": { "score": 92, "evidence": "..." },
    "womens_sports_focus": { "score": 78, "evidence": "..." },
    "capacity": { "score": 85, "aum": 10000000000, "typical_check_size": 100000000 },
    "geographic": { "score": 90, "location": "Dallas, TX" },
    "network": { "score": 75, "connections": "..." }
  },
  "contact_info": { "primary_contact": "Doc O'Connor", "title": "Managing Partner", "email": "...", "linkedin": "..." },
  "recommended_approach": "Lead with media rights arbitrage opportunity...",
  "key_value_props": ["..."],
  "potential_objections": ["..."]
}
```

### Outreach Agent

**File:** `backend/agents/outreach.py`  
**Name:** Communications Specialist  
**System prompt focus:** Personalised investment outreach, financial communications

**Material types supported:**
- `email` — 200-300 word personalised pitch email with subject line and call to action
- `pitch_deck` — 10-12 slide pitch deck outline with talking points and suggested visuals
- `executive_summary` — 400-500 word 1-page executive summary for C-suite review
- `meeting_brief` — Full meeting preparation document including anticipated Q&A, objection handling, and follow-up actions

Each material type personalises content based on:
- Investor name, type, and investment history
- Recommended approach from investor discovery
- Market analysis data (investment score, recommendation, growth metrics)
- Return prediction (projected IRR, 5-year ROI)
- Custom notes from the user

---

## Data Collection Layer

### Sports Data Collector

**File:** `backend/collectors/sports_data_collector.py`

The `SportsDataCollector` attempts live web scraping of ESPN and league websites, then falls back gracefully to verified 2024-season baseline data. This ensures the system always returns useful data even when scraping is blocked.

**Scraping priority:**
1. Live scrape from ESPN WNBA/NWSL attendance pages via `aiohttp`
2. Verified 2024-season baseline (Nielsen, Sports Business Journal, WNBA/NWSL official reports)

**Blocked status codes** (403, 429, 503) are detected immediately and cause fallback without retry. Timeouts are set to 8 seconds per request.

**Social metrics collected** (via league social APIs when available):
- Twitter/X followers: WNBA 1.2M, NWSL 580K
- Instagram followers: WNBA 2.1M, NWSL 920K
- TikTok followers: WNBA 850K, NWSL 420K
- Engagement rates: WNBA 4.5%, NWSL 3.8%

### Trends Collector

**File:** `backend/collectors/trends_collector.py`

The `TrendsCollector` queries Google Trends data for league-related search terms. For WNBA, it queries ["WNBA", "women's basketball"]. For NWSL, it queries ["NWSL", "women's soccer"]. This provides a sentiment score and growth rate signal used by the Market Analysis Agent.

### Investor Collector

**File:** `backend/collectors/investor_collector.py`

The `InvestorCollector` maintains a curated database of known sports investors sourced from public records (Crunchbase, PitchBook, LinkedIn, company websites). In production, this module would connect to live commercial databases. The collector filters by investor type, minimum AUM, sports focus flag, and women's sports investment history.

---

## RAG (Retrieval-Augmented Generation) System

The system includes a full RAG pipeline powered by ChromaDB for persistent vector storage.

**Vector collections:**
- `market_research` — Market analysis documents and reports
- `investor_profiles` — Investor background documents
- `financial_reports` — Financial data and forecasts
- `news_articles` — Sports and investment news

ChromaDB is configured with `allow_reset=False` to protect data in production. Documents are embedded and stored persistently on disk at the path configured in `CHROMA_PERSIST_DIRECTORY`.

The `/api/v1/rag/` routes allow users to:
- Ingest new documents (market reports, news, research) into the knowledge base
- Query the knowledge base using natural language similarity search
- The results can be used to augment any agent prompt with relevant retrieved context

---

## Database Schema

The PostgreSQL database uses SQLAlchemy ORM with Alembic migrations. Three primary tables:

### `market_analyses`
Stores the results of each market analysis run.

| Column | Type | Description |
|---|---|---|
| id | Integer PK | |
| league | String | "WNBA" or "NWSL" |
| timeframe | String | "1Y", "3Y", "5Y", "10Y" |
| viewership_current | Float | Average viewers |
| viewership_yoy_growth | Float | Year-over-year growth rate |
| viewership_trend | String | "increasing", "stable", "decreasing" |
| viewership_forecast | Float | 2027 forecast |
| attendance_avg | Float | Average per game |
| attendance_yoy_growth | Float | Year-over-year growth |
| attendance_capacity_utilization | Float | Capacity fill rate (0–1) |
| sponsorship_revenue | Float | Total revenue ($M) |
| sponsorship_yoy_growth | Float | Year-over-year growth |
| media_rights_value | Float | Current deal value ($M) |
| media_rights_expiration | String | Year of expiration |
| media_rights_projected | Float | Projected next deal ($M) |
| sentiment_score | Float | Social sentiment (0–1) |
| investment_score | Float | Overall investment score (0–10) |
| recommendation | String | "Strong Buy", "Buy", "Hold", "Sell" |
| full_analysis | JSON | Complete AI-generated analysis |
| created_at | DateTime | UTC timestamp |

### `return_predictions`
Stores the results of each return prediction run.

| Column | Type | Description |
|---|---|---|
| id | Integer PK | |
| market_analysis_id | FK | Optional link to market analysis |
| initial_investment | Float | Investment amount ($) |
| ownership_stake | Float | Equity stake (0–1) |
| investment_date | String | Target investment date |
| revenue_forecast | JSON | Year-by-year revenue ($M) |
| valuation_forecast | JSON | Year-by-year valuation ($M) |
| roi_5_year | Float | 5-year ROI multiple |
| irr | Float | Internal rate of return |
| moic | Float | Multiple on invested capital |
| best_case_irr / roi | Float | Optimistic scenario returns |
| base_case_irr / roi | Float | Realistic scenario returns |
| worst_case_irr / roi | Float | Conservative scenario returns |
| risk_factors | JSON | List of identified risk factors |
| full_prediction | JSON | Complete AI-generated prediction |
| created_at | DateTime | UTC timestamp |

### `investors`
Stores discovered and scored investor profiles.

| Column | Type | Description |
|---|---|---|
| id | Integer PK | |
| external_id | String (unique) | Source system identifier |
| name | String | Investor name |
| investor_type | String | PE, Family Office, HNWI, etc. |
| overall_score | Float | AI fit score (0–100) |
| sports_history_score | Float | Sub-score (0–100) |
| womens_sports_score | Float | Sub-score (0–100) |
| capacity_score | Float | Sub-score (0–100) |
| geographic_score | Float | Sub-score (0–100) |
| network_score | Float | Sub-score (0–100) |
| aum | Float | Assets under management ($) |
| typical_check_size | Float | Typical investment size ($) |
| investment_history | JSON | List of prior investments |
| primary_contact_name | String | Key decision maker |
| primary_contact_title | String | Title |
| primary_contact_email | String | Email address |
| primary_contact_linkedin | String | LinkedIn URL |
| fit_analysis | JSON | Full AI fit analysis |
| recommended_approach | Text | AI-generated outreach guidance |
| contacted | Boolean | Whether outreach has been initiated |
| contact_date | DateTime | When first contacted |
| is_active | Boolean | Active in pipeline |
| data_source | String | "ai_discovery", "manual", etc. |
| created_at | DateTime | UTC timestamp |

---

## Security Architecture

The system was built with production-grade security practices:

| Control | Implementation |
|---|---|
| Authentication | JWT Bearer tokens, 30-minute expiry |
| Password storage | bcrypt hashing — plaintext never stored |
| Secret key validation | Minimum 32-character enforcement at startup |
| CORS | Explicitly configured origins — no wildcard |
| Rate limiting | SlowAPI — 60 requests/minute default |
| Interactive docs | `/docs`, `/redoc`, `/openapi.json` disabled in production |
| Error handling | Global exception handler — internal details never returned to clients |
| API keys | Loaded from `.env` file — never hardcoded |
| DB connection pool | Disposed cleanly on shutdown to prevent leaks |
| ChromaDB | `allow_reset=False` — prevents accidental data wipe |

---

## Frontend Application

### Pages and Features

**Login**
- Dark left panel with brand copy ("Investor intelligence for women's sports")
- Clean white right panel with username/password form
- JWT token stored in `localStorage` on success

**Dashboard**
- 4-column KPI strip: WNBA Score, NWSL Score, Investors Identified, In Discussion
- Live indicator (pulsing green dot)
- Top opportunities table showing league, opportunity type, investment score, and estimated IRR
- Recent AI insights feed with priority indicators (high/medium/low)
- All data sourced live from the `/api/v1/dashboard/metrics` endpoint

**Market Analysis**
- Configure: select league (WNBA/NWSL) and timeframe (1Y/3Y/5Y/10Y)
- Runs analysis via `/api/v1/analysis/market` — calls GPT-4o with real market data
- Results: investment score, recommendation grade, 2×2 metric grid (Viewership, Attendance, Sponsorship, Media Rights), Social Sentiment with trending topics

**Return Prediction**
- Configure: league, initial investment amount, ownership stake (%), target date
- Runs prediction via `/api/v1/analysis/returns` — calls GPT-4o financial model
- Results: IRR, ROI, MOIC KPI strip; scenario table (Bull/Base/Bear cases); risk factors list

**Investor Discovery**
- Filter: investor type chips, min AUM, max results, sports-focused toggle, women's sports experience toggle
- Runs discovery via `/api/v1/investors/discover` — calls GPT-4o with real investor data
- Results: ranked investor table with AI fit scores; click any row to view full fit analysis panel including score bars, AUM/check size, AI recommended approach, and key contact

### Design System

The frontend uses a custom institutional design system built on TailwindCSS:
- **Typeface:** Inter (Google Fonts) at 14px base, system-ui fallback
- **Palette:** Single accent blue (`#1d4ed8`), near-black ink scale (`#0d1117`–`#f6f8fa`), financial green/red for positive/negative values
- **Sidebar:** `#0d1117` near-black, 220px wide, text-only wordmark
- **Cards:** flat white, 1px border, subtle box-shadow
- **Typography:** tabular-nums on all financial figures, `font-feature-settings` for Inter number variants
- **No gradients, no emoji, no decorative graphics**

---

## AI Prompts

### Market Analyst System Prompt (summary)

The Market Analysis Agent is instructed to be an objective, data-driven sports market analyst specialising in WNBA and NWSL. It is told to:
- Cite specific numbers and sources
- Identify trends and growth patterns in viewership, attendance, sponsorship, media rights, and social sentiment
- Compare against historical data and industry benchmarks
- Highlight both opportunities and risks
- Provide structured JSON output with all required fields

### Financial Analyst System Prompt (summary)

The Return Prediction Agent is instructed to be a financial analyst specialising in sports franchise valuations. Key modelling principles it follows:
- Use conservative assumptions for base case
- Clearly state all assumptions and their rationale
- Apply multiple valuation approaches (DCF, comparables, precedent transactions)
- Calculate Revenue CAGR, EBITDA margins, enterprise value, equity value, ROI, IRR, and payback period
- Provide scenario ranges rather than point estimates

### Investor Scout System Prompt (summary)

The Investor Discovery Agent is instructed to be an investor relations specialist focused on qualifying investors for women's sports leagues. It scores every investor on the five-factor weighted model described above and provides detailed fit analysis, contact intelligence, and recommended approach for each.

### Communications Specialist System Prompt (summary)

The Outreach Agent is instructed to personalise all content to the specific investor's background, investment thesis, and portfolio strategy. Tone: professional, confident, concise. All outreach must address anticipated objections and include a specific call to action.

### Orchestrator Prompt (summary)

An Orchestrator agent is defined to coordinate the four specialist agents in a workflow. It breaks user requests into tasks, delegates to the appropriate agent, coordinates information flow between agents (e.g., passing market analysis results into the return prediction prompt), and synthesises a unified recommendation.

---

## Investor Database — Key Profiles

### Arctos Partners
- **Type:** Private Equity
- **AUM:** $10 billion
- **Typical check size:** $100 million
- **Sports investments:** Golden State Warriors (NBA), Sacramento Kings (NBA), Chicago Cubs (MLB), Liverpool FC (EPL)
- **Women's sports:** No current investments on record
- **Key contact:** Doc O'Connor, Managing Partner
- **Location:** Dallas, TX
- **Founded:** 2019
- **Outreach angle:** Arctos is a sports-native fund with a diverse portfolio across North American and international leagues. The WNBA/NWSL opportunity aligns with their multi-league diversification strategy. Women's properties are at a significant valuation discount relative to comparable men's league assets, presenting an asymmetric return opportunity.

### RedBird Capital Partners
- **Type:** Private Equity
- **AUM:** $7.5 billion
- **Typical check size:** $75 million
- **Sports investments:** AC Milan (Serie A), Fenway Sports Group, XFL, YES Network
- **Women's sports:** NWSL expansion discussions on record
- **Key contact:** Gerry Cardinale, Founder & Managing Partner
- **Location:** New York, NY
- **Founded:** 2014
- **Outreach angle:** RedBird has an established track record across both US and international sports properties. Their NWSL expansion discussions signal existing interest. This is a warm lead — the conversation has already begun internally.

### Harris Blitzer Sports & Entertainment
- **Type:** Family Office / Sports Group
- **AUM:** $5 billion
- **Typical check size:** $50 million
- **Sports investments:** Philadelphia 76ers (NBA), New Jersey Devils (NHL), Crystal Palace FC (EPL), Pittsburgh Steelers (minority)
- **Women's sports:** NJ/NY Gotham FC (NWSL) — confirmed investment
- **Key contact:** Josh Harris, Managing Partner
- **Location:** Philadelphia, PA
- **Founded:** 2011
- **Outreach angle:** HBSE has already committed capital to women's sports (Gotham FC). This is the highest-confidence lead in the database — they have demonstrated conviction and the infrastructure to manage women's sports assets. The conversation should focus on expanding their portfolio to include WNBA exposure.

### Michele Kang / Kynisca Sports
- **Type:** High Net Worth Individual
- **AUM:** $800 million
- **Typical check size:** $30 million
- **Sports investments:** Washington Spirit (NWSL), Olympique Lyonnais Féminin (DIWK), London City Lionesses
- **Women's sports:** Three confirmed investments — the most dedicated women's sports investor in the database
- **Key contact:** Michele Kang, Founder & CEO
- **Location:** Washington, DC
- **Founded (Kynisca):** 2022
- **Outreach angle:** Michele Kang has publicly committed to building a global women's sports portfolio. Kynisca Sports is her vehicle for doing so. WNBA franchise investment aligns directly with her stated thesis. This is the most mission-aligned investor in the database and should receive the most personalised and values-forward outreach.

### Sixth Street Partners
- **Type:** Private Equity
- **AUM:** $70 billion
- **Typical check size:** $150 million
- **Sports investments:** San Antonio Spurs (NBA), Real Madrid, FC Barcelona, Legends Hospitality
- **Women's sports:** No current investments on record
- **Key contact:** Alan Waxman, Co-Founder & CEO
- **Location:** San Francisco, CA
- **Founded:** 2009
- **Outreach angle:** Sixth Street's recent marquee sports transactions (Spurs, Real Madrid, FC Barcelona) demonstrate a mature thesis around blue-chip franchise assets. The WNBA represents the largest untapped asymmetric opportunity in their category — women's properties at a fraction of men's league valuations, with growth rates that exceed every asset currently in their sports portfolio.

---

## Market Context — The Women's Sports Investment Opportunity

### Valuation Gap

WNBA franchise valuations currently range from approximately $50M to $200M. By comparison, NBA franchises range from $1B to $7B+. The revenue per viewer and per fan for WNBA games is growing faster than the NBA was at an equivalent stage of its commercial development. The same pattern holds for NWSL vs MLS.

### Media Rights Trajectory

WNBA media rights are up for renegotiation by 2028. Industry analysts project the next deal at 3–5x the current value — a step-change comparable to what happened with NWSL's Amazon Prime Video deal. Investors who own equity ahead of this deal stand to see significant valuation expansion.

### Sponsorship Growth

Both leagues are seeing double-digit sponsorship revenue growth. New category entrants (technology, financial services, healthcare) are driving demand as brands seek access to the WNBA and NWSL's disproportionately young, urban, and digitally engaged audiences.

### Social and Cultural Momentum

The 2024 WNBA season was driven significantly by Caitlin Clark's arrival, delivering the highest viewership and attendance numbers in league history. This is not a one-player phenomenon — it reflects years of accumulated audience development that has now crossed a visibility threshold. Engagement rates on social platforms remain materially higher than comparable men's league accounts.

### ESG and Institutional Mandate

A growing number of institutional investors — pension funds, endowments, family offices — have explicit mandates to support gender equity. Women's sports investment is one of the clearest, most commercially measurable ways to express that mandate. This structural demand tailwind is independent of, and additive to, the financial return case.

---

## Operating the System

### Prerequisites

- Docker Desktop installed and running
- OpenAI API key (GPT-4o access required)
- Environment variables configured in `backend/.env`

### Starting the System

```bash
cd juggernaut-ai-agent
docker compose up -d
```

All five containers start in order. The backend runs database migrations on startup.

### Accessing the Application

- Frontend: `http://localhost:5173`
- Backend API: `http://localhost:8000`
- Health check: `http://localhost:8000/health`

### Default Credentials

- Username: `juggernaut`
- Password: `Jugger1234!`

### Running Tests

```bash
docker compose exec backend python -m pytest tests/test_smoke.py -v
```

10 smoke tests cover: health check, auth protection on all endpoints, schema validation, login/access flow, and duplicate registration handling.

### Environment Variables (required)

| Variable | Description |
|---|---|
| `DATABASE_URL` | PostgreSQL connection string |
| `SECRET_KEY` | JWT signing key (minimum 32 characters) |
| `OPENAI_API_KEY` | OpenAI API key with GPT-4o access |
| `APP_ENV` | "development" or "production" |
| `REDIS_URL` | Redis connection string |
| `CORS_ORIGINS` | Comma-separated list of allowed origins |

---

## Summary

The Juggernaut AI Agent is a production-grade investment intelligence platform that combines real-world market data, GPT-4o AI reasoning, and a curated investor database to support Juggernaut Capital Partners' investment strategy in women's professional sports.

The system's value proposition is threefold:

1. **Speed** — What would take an analyst team weeks to compile (market research, financial modelling, investor identification, personalised outreach) can be generated in minutes.

2. **Intelligence** — The AI agents reason across multiple data sources, apply financial modelling frameworks, and produce investment-grade analysis with structured, actionable output.

3. **Targeting** — The investor discovery and outreach generation capabilities mean every conversation with a potential investor starts with personalised, researched, and data-backed materials.

The underlying investment thesis — women's professional sports are generating exceptional returns at a fraction of the valuations of comparable men's league assets — is supported by real, verified market data embedded in the system.

---

*Juggernaut Capital Partners · IBM AI Builders Challenge · Built with IBM Bob*
