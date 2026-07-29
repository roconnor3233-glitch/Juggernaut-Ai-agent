# 🎉 Juggernaut AI Agent - Local Deployment Guide

## System Status

Your Juggernaut AI Agent system has been deployed locally and is ready to demonstrate to your manager!

## 🌐 Access Points

### API Documentation (Interactive)
**URL:** http://localhost:8000/docs

This is the FastAPI Swagger UI where you can:
- View all available API endpoints
- Test endpoints directly in the browser
- See request/response schemas
- Execute API calls with sample data

### Frontend Dashboard
**URL:** http://localhost:3000

The React-based executive dashboard featuring:
- Market health metrics for WNBA/NWSL
- Investment opportunity scores
- Investor pipeline visualization
- Recent AI-generated insights

### API Base URL
**URL:** http://localhost:8000/api/v1

Use this base URL for programmatic API access.

## 🚀 Quick Demo

### Option 1: Use the Demo Script
```bash
cd /Users/ryanoconnor/Desktop/juggernaut-ai-agent
python3 scripts/demo.py
```

This will run through all 4 AI agents and show you:
1. Market Analysis for WNBA
2. Return Predictions (ROI/IRR)
3. Investor Discovery
4. Personalized Outreach Generation

### Option 2: Manual API Testing

1. **Open the API docs:** http://localhost:8000/docs

2. **Test Market Analysis:**
   - Find the `POST /api/v1/analysis/market` endpoint
   - Click "Try it out"
   - Use this payload:
   ```json
   {
     "league": "WNBA",
     "analysis_type": "comprehensive",
     "include_predictions": true
   }
   ```
   - Click "Execute"

3. **Test Investor Discovery:**
   - Find the `POST /api/v1/investors/discover` endpoint
   - Use this payload:
   ```json
   {
     "criteria": {
       "min_investment_size": 5000000,
       "focus_areas": ["women's sports", "sports tech"],
       "geographic_preference": ["United States"]
     },
     "limit": 5
   }
   ```

## 🔧 System Management

### Check System Status
```bash
cd /Users/ryanoconnor/Desktop/juggernaut-ai-agent
./scripts/check-deployment.sh
```

### View Logs
```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f backend
docker-compose logs -f postgres
docker-compose logs -f redis
```

### Stop the System
```bash
cd /Users/ryanoconnor/Desktop/juggernaut-ai-agent
docker-compose down
```

### Restart the System
```bash
cd /Users/ryanoconnor/Desktop/juggernaut-ai-agent
docker-compose up -d
```

### Rebuild After Code Changes
```bash
cd /Users/ryanoconnor/Desktop/juggernaut-ai-agent
docker-compose down
docker-compose up -d --build
```

## 📊 What to Show Your Manager

### 1. The Problem We Solve
"Traditional investor outreach for women's sports leagues is manual, time-consuming, and lacks data-driven insights. Our AI agent system automates this entire process."

### 2. The Solution - 4 Specialized AI Agents

**Market Analysis Agent:**
- Analyzes WNBA/NWSL market trends
- Generates investment scores (0-100)
- Identifies growth opportunities
- Provides data-backed insights

**Return Prediction Agent:**
- Forecasts ROI and IRR
- Creates best/base/worst case scenarios
- Calculates risk-adjusted returns
- Projects 5-10 year revenue growth

**Investor Discovery Agent:**
- Identifies potential investors
- Scores matches based on criteria
- Analyzes investment history
- Filters by focus areas and geography

**Outreach Agent:**
- Generates personalized emails
- Creates pitch decks
- Writes executive summaries
- Tailors messaging to investor profile

### 3. Live Demo Flow

1. **Start with Dashboard** (http://localhost:3000)
   - Show the executive overview
   - Point out key metrics
   - Highlight the clean, professional UI

2. **Run Market Analysis** (API docs or demo script)
   - Show how quickly it analyzes the WNBA market
   - Point out the investment score
   - Read a few key insights

3. **Generate Return Predictions**
   - Show the ROI/IRR calculations
   - Explain the scenario modeling
   - Highlight the confidence levels

4. **Discover Investors**
   - Show the matching algorithm
   - Point out the scoring system
   - Explain how it filters by criteria

5. **Generate Outreach**
   - Show a personalized email
   - Explain how it tailors to the investor
   - Highlight the professional tone

### 4. Key Talking Points

**Speed:** "What used to take days now takes seconds"

**Data-Driven:** "Every recommendation is backed by real market data and AI analysis"

**Scalable:** "We can analyze hundreds of investors and generate personalized outreach at scale"

**ROI:** "This system pays for itself by identifying high-value opportunities faster"

**Competitive Advantage:** "We're the first to apply multi-agent AI to women's sports investment"

## 🎯 Next Steps After Demo

1. **Gather Feedback:** Note what resonates with your manager
2. **Identify Priorities:** Which features are most valuable?
3. **Plan Enhancements:** What additional data sources or features would help?
4. **Discuss Deployment:** Cloud deployment strategy (AWS/GCP)
5. **Set Metrics:** Define success criteria and KPIs

## 📝 Technical Details (If Asked)

- **AI Model:** Claude 3.5 Sonnet (Anthropic)
- **Framework:** AutoGen for multi-agent orchestration
- **Backend:** FastAPI (Python)
- **Frontend:** React + TypeScript
- **Database:** PostgreSQL
- **Cache:** Redis
- **Deployment:** Docker Compose (local), AWS ECS (production-ready)

## 🆘 Troubleshooting

### Services Not Starting
```bash
docker-compose ps
docker-compose logs
```

### API Not Responding
```bash
curl http://localhost:8000/health
```

### Database Issues
```bash
docker-compose exec backend alembic upgrade head
```

### Need to Reset Everything
```bash
docker-compose down -v
docker-compose up -d --build
```

## 📞 Support

For issues or questions:
1. Check the logs: `docker-compose logs -f`
2. Review the README.md
3. Check the IMPLEMENTATION_SUMMARY.md for technical details

---

**Good luck with your demo! 🚀**