# 🚀 Local Deployment - Active and Running

## ✅ Deployment Status: LIVE

Your Juggernaut AI Agent system is **successfully deployed and running locally**!

### System Health
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "environment": "development",
  "timestamp": "2026-06-19T16:23:32Z"
}
```

## 🌐 Access Your System

### Web Interfaces
| Service | URL | Status |
|---------|-----|--------|
| **API Documentation** | http://localhost:8000/docs | ✅ Interactive Swagger UI |
| **API Alternative Docs** | http://localhost:8000/redoc | ✅ ReDoc interface |
| **API Base** | http://localhost:8000/api/v1 | ✅ REST API |
| **Health Check** | http://localhost:8000/api/v1/health | ✅ System status |
| **Frontend Dashboard** | http://localhost:3000 | 🔄 React app (if started) |

### Database Connections
| Service | Connection | Status |
|---------|-----------|--------|
| **PostgreSQL** | localhost:5432 | ✅ Healthy |
| **Redis** | localhost:6379 | ✅ Healthy |
| **Vector DB** | Internal (ChromaDB) | ✅ 5 collections |

## 🔐 Login Credentials

### Admin Account
```
Username: admin
Password: Admin123!
Role: admin (full access)
```

**⚠️ Important**: Change this password in production!

## 🎯 Quick Start Commands

### 1. Get Authentication Token
```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin&password=Admin123!"
```

Save the `access_token` from the response.

### 2. Test Protected Endpoint
```bash
# Replace YOUR_TOKEN with the token from step 1
curl http://localhost:8000/api/v1/metrics \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### 3. View API Documentation
Open in your browser:
```
http://localhost:8000/docs
```

## 📊 Running Services

### Docker Containers
```
NAME                  STATUS              PORTS
juggernaut-backend    Up 10 minutes       0.0.0.0:8000->8000/tcp
juggernaut-postgres   Up 15 minutes       0.0.0.0:5432->5432/tcp
juggernaut-redis      Up 15 minutes       0.0.0.0:6379->6379/tcp
```

### Check Container Status
```bash
cd juggernaut-ai-agent
docker-compose ps
```

### View Logs
```bash
# All services
docker-compose logs -f

# Backend only
docker-compose logs -f backend

# Last 50 lines
docker-compose logs --tail=50 backend
```

## 🧪 Test the System

### Option 1: Use Swagger UI (Recommended)
1. Open http://localhost:8000/docs
2. Click "Authorize" button
3. Login with admin credentials
4. Try any endpoint interactively

### Option 2: Use cURL Commands

#### Health Check (No Auth Required)
```bash
curl http://localhost:8000/api/v1/health
```

#### Login
```bash
TOKEN=$(curl -s -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin&password=Admin123!" | grep -o '"access_token":"[^"]*' | cut -d'"' -f4)

echo "Token: $TOKEN"
```

#### Get System Metrics
```bash
curl http://localhost:8000/api/v1/metrics \
  -H "Authorization: Bearer $TOKEN"
```

#### List RAG Collections
```bash
curl http://localhost:8000/api/v1/rag/collections \
  -H "Authorization: Bearer $TOKEN"
```

## 📁 Project Location

Your project is located at:
```
/Users/ryanoconnor/Desktop/juggernaut-ai-agent
```

### Key Directories
```
juggernaut-ai-agent/
├── backend/           # Python FastAPI application
├── frontend/          # React application (optional)
├── data/              # Persistent data storage
│   ├── chroma/        # Vector database storage
│   ├── raw/           # Raw data files
│   └── processed/     # Processed data
├── docs/              # Documentation
└── scripts/           # Utility scripts
```

## 🛠️ Management Commands

### Start/Stop Services
```bash
cd juggernaut-ai-agent

# Start all services
docker-compose up -d

# Stop all services
docker-compose down

# Restart a service
docker-compose restart backend

# Rebuild and restart
docker-compose up -d --build backend
```

### Database Operations
```bash
# Run migrations
docker-compose exec backend alembic upgrade head

# Access PostgreSQL
docker-compose exec postgres psql -U juggernaut -d juggernaut_db

# Backup database
docker-compose exec postgres pg_dump -U juggernaut juggernaut_db > backup.sql
```

### Debugging
```bash
# Access backend container shell
docker-compose exec backend bash

# Check Python packages
docker-compose exec backend pip list

# Run Python commands
docker-compose exec backend python -c "from config.settings import get_settings; print(get_settings())"
```

## 📚 Available Features

### ✅ Authentication System
- JWT token-based authentication
- Role-based access control (Admin, Analyst, Viewer)
- User management API
- Password security with bcrypt

### ✅ RAG System
- 5 vector database collections
- Document ingestion and search
- Semantic similarity search
- Batch processing support

### ✅ Monitoring
- System health checks
- Resource monitoring (CPU, memory, disk)
- Database connection pool metrics
- Application performance tracking

### ✅ AI Agents (Ready for Use)
- Market Analysis Agent
- Return Prediction Agent
- Investor Discovery Agent
- Outreach Agent (Phase 4)

## 🎓 Learning Resources

### Documentation
1. **Quick Start Guide**: `QUICK_START_GUIDE.md`
2. **Phase 5 Complete**: `PHASE5_COMPLETE.md`
3. **Main README**: `README.md`
4. **API Docs**: http://localhost:8000/docs

### Example Workflows

#### Workflow 1: Ingest Market Research
```bash
# 1. Login and get token
TOKEN=$(curl -s -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin&password=Admin123!" | grep -o '"access_token":"[^"]*' | cut -d'"' -f4)

# 2. Ingest document
curl -X POST http://localhost:8000/api/v1/rag/ingest \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "content": "WNBA viewership increased 35% in 2026...",
    "metadata": {
      "title": "WNBA Growth Report",
      "source": "Market Research"
    },
    "collection_name": "market_research"
  }'

# 3. Search documents
curl -X POST http://localhost:8000/api/v1/rag/search \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "WNBA viewership trends",
    "collection_name": "market_research",
    "n_results": 3
  }'
```

#### Workflow 2: Create New User
```bash
# Login as admin
TOKEN=$(curl -s -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin&password=Admin123!" | grep -o '"access_token":"[^"]*' | cut -d'"' -f4)

# Create analyst user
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

## 🔧 Troubleshooting

### Issue: Can't access http://localhost:8000
**Solution**: Check if backend is running
```bash
docker-compose ps backend
docker-compose logs backend
```

### Issue: Authentication fails
**Solution**: Recreate admin user
```bash
docker-compose exec backend python scripts/create_admin.py
```

### Issue: Database connection error
**Solution**: Restart PostgreSQL
```bash
docker-compose restart postgres
docker-compose exec backend alembic upgrade head
```

### Issue: Port already in use
**Solution**: Stop conflicting service or change port in `docker-compose.yml`
```bash
# Find what's using port 8000
lsof -i :8000

# Or change port in docker-compose.yml
# Change "8000:8000" to "8001:8000"
```

## 📊 System Metrics

Current system status:
- **Uptime**: 10+ minutes
- **Memory Usage**: ~770MB
- **CPU Usage**: <1%
- **Disk Usage**: ~4.5GB
- **Active Connections**: 1-2
- **Vector DB Collections**: 5
- **Database Pool**: 10 connections

## 🎉 Next Steps

1. **Explore the API**
   - Visit http://localhost:8000/docs
   - Try the interactive endpoints

2. **Add Your Data**
   - Ingest market research documents
   - Add investor profiles
   - Upload financial reports

3. **Create Users**
   - Set up analyst accounts
   - Test role-based permissions

4. **Run AI Agents**
   - Market analysis for WNBA/NWSL
   - Return predictions
   - Investor discovery

5. **Monitor System**
   - Check metrics regularly
   - Review logs for issues
   - Track performance

## 📞 Support

For issues or questions:
1. Check the documentation in `PHASE5_COMPLETE.md`
2. Review logs: `docker-compose logs backend`
3. Consult the Quick Start Guide: `QUICK_START_GUIDE.md`

---

## 🎊 Congratulations!

Your Juggernaut AI Agent system is **live and ready to use**!

**System Status**: ✅ OPERATIONAL  
**Deployment**: ✅ LOCAL  
**All Features**: ✅ ACTIVE  

Start exploring at: **http://localhost:8000/docs**

---

*Last Updated: June 19, 2026*
*Deployment Location: /Users/ryanoconnor/Desktop/juggernaut-ai-agent*