# Juggernaut AI Agent - Quick Start Guide

## 🚀 Getting Started in 5 Minutes

### 1. Start the System
```bash
cd juggernaut-ai-agent
docker-compose up -d
```

Wait ~30 seconds for all services to start.

### 2. Verify System is Running
```bash
curl http://localhost:8000/api/v1/health
```

Expected response:
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "environment": "development"
}
```

### 3. Login as Admin
```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin&password=Admin123!"
```

Save the `access_token` from the response.

### 4. Access the Dashboard
- **Frontend**: http://localhost:3000
- **API Docs**: http://localhost:8000/docs
- **API Base**: http://localhost:8000/api/v1

## 📚 Common Tasks

### Authentication

#### Login
```bash
TOKEN=$(curl -s -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin&password=Admin123!" | jq -r '.access_token')
```

#### Get Current User
```bash
curl http://localhost:8000/api/v1/auth/me \
  -H "Authorization: Bearer $TOKEN"
```

#### Create New User
```bash
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "analyst@juggernaut.com",
    "username": "analyst",
    "password": "Analyst123!",
    "full_name": "Jane Analyst",
    "role": "analyst"
  }'
```

### RAG System

#### Ingest a Document
```bash
curl -X POST http://localhost:8000/api/v1/rag/ingest \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "content": "Your document content here...",
    "metadata": {
      "title": "Document Title",
      "source": "Source Name",
      "date": "2026-06-19"
    },
    "collection_name": "market_research"
  }'
```

#### Search Documents
```bash
curl -X POST http://localhost:8000/api/v1/rag/search \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "WNBA viewership trends",
    "collection_name": "market_research",
    "n_results": 5
  }'
```

#### List Collections
```bash
curl http://localhost:8000/api/v1/rag/collections \
  -H "Authorization: Bearer $TOKEN"
```

### Monitoring

#### Health Check
```bash
curl http://localhost:8000/api/v1/health
```

#### System Metrics
```bash
curl http://localhost:8000/api/v1/metrics \
  -H "Authorization: Bearer $TOKEN"
```

#### Detailed System Metrics
```bash
curl http://localhost:8000/api/v1/metrics/system \
  -H "Authorization: Bearer $TOKEN"
```

### AI Agents

#### Market Analysis
```bash
curl -X POST http://localhost:8000/api/v1/analysis/market \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "league": "WNBA",
    "timeframe": "5Y",
    "metrics": ["viewership", "attendance", "sponsorship"]
  }'
```

#### Return Prediction
```bash
curl -X POST http://localhost:8000/api/v1/analysis/returns \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "league": "WNBA",
    "investment_scenario": {
      "initial_investment": 50000000,
      "ownership_stake": 0.15,
      "investment_date": "2026-Q3"
    }
  }'
```

#### Investor Discovery
```bash
curl -X POST http://localhost:8000/api/v1/investors/discover \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "criteria": {
      "investor_types": ["Private Equity", "Family Office"],
      "min_aum": 500000000,
      "sports_focus": true
    },
    "limit": 50
  }'
```

## 🛠️ Management Commands

### Docker Commands
```bash
# Start services
docker-compose up -d

# Stop services
docker-compose down

# View logs
docker-compose logs -f backend

# Restart backend
docker-compose restart backend

# Rebuild and restart
docker-compose up -d --build backend
```

### Database Commands
```bash
# Run migrations
docker-compose exec backend alembic upgrade head

# Create admin user
docker-compose exec backend python scripts/create_admin.py

# Access database
docker-compose exec postgres psql -U juggernaut -d juggernaut_db
```

### Debugging
```bash
# Check container status
docker-compose ps

# View backend logs
docker-compose logs backend --tail=100

# Access backend shell
docker-compose exec backend bash

# Check Python packages
docker-compose exec backend pip list
```

## 📊 Available Collections

The RAG system has 5 pre-configured collections:

1. **juggernaut_docs** - General documentation
2. **market_research** - Market analysis reports
3. **investor_profiles** - Investor information
4. **financial_reports** - Financial data
5. **news_articles** - News and updates

## 🔐 Default Credentials

### Admin User
- **Username**: `admin`
- **Password**: `Admin123!`
- **Role**: admin

**⚠️ Change the password in production!**

## 🌐 Service URLs

| Service | URL | Description |
|---------|-----|-------------|
| Frontend | http://localhost:3000 | React dashboard |
| API | http://localhost:8000 | FastAPI backend |
| API Docs | http://localhost:8000/docs | Swagger UI |
| ReDoc | http://localhost:8000/redoc | Alternative docs |
| PostgreSQL | localhost:5432 | Database |
| Redis | localhost:6379 | Cache |

## 📝 User Roles

### Admin
- Full system access
- User management
- All CRUD operations
- System configuration

### Analyst
- Read/write access to analyses
- Document ingestion
- Investor discovery
- Report generation

### Viewer
- Read-only access
- View analyses and reports
- Search documents
- No modifications

## 🔍 Troubleshooting

### Services Won't Start
```bash
# Check Docker is running
docker ps

# Check logs for errors
docker-compose logs

# Rebuild containers
docker-compose down
docker-compose up -d --build
```

### Authentication Fails
```bash
# Recreate admin user
docker-compose exec backend python scripts/create_admin.py

# Check database connection
docker-compose exec backend python -c "from utils.database import get_db; print('DB OK')"
```

### RAG Search Returns Nothing
```bash
# Check collections exist
curl http://localhost:8000/api/v1/rag/collections \
  -H "Authorization: Bearer $TOKEN"

# Ingest test document first
# (See "Ingest a Document" section above)
```

### Port Already in Use
```bash
# Change ports in docker-compose.yml
# For example, change 8000:8000 to 8001:8000
```

## 📖 Additional Resources

- **Full Documentation**: See `PHASE5_COMPLETE.md`
- **API Reference**: http://localhost:8000/docs
- **Project README**: `README.md`
- **Demo Script**: `scripts/demo_system.py`

## 💡 Tips

1. **Save Your Token**: Store the JWT token in an environment variable for easier testing
2. **Use API Docs**: The Swagger UI at `/docs` lets you test endpoints interactively
3. **Check Logs**: Always check logs when something doesn't work as expected
4. **Monitor Metrics**: Use `/metrics` endpoint to track system health
5. **Backup Data**: The `data/` directory contains all persistent data

## 🎯 Next Steps

1. **Explore the API**: Visit http://localhost:8000/docs
2. **Ingest Documents**: Add your market research and investor data
3. **Create Users**: Set up analyst and viewer accounts
4. **Run Analyses**: Test the AI agents with real scenarios
5. **Monitor System**: Check metrics and health regularly

---

**Need Help?** Check the full documentation in `PHASE5_COMPLETE.md` or the main `README.md`.