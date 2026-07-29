#!/bin/bash
# Deployment Status Checker for Juggernaut AI Agent

echo "=== Juggernaut AI Agent - Deployment Status ==="
echo ""

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running"
    exit 1
fi

echo "✅ Docker is running"
echo ""

# Check container status
echo "📦 Container Status:"
docker-compose ps

echo ""
echo "🔍 Service Health:"

# Check PostgreSQL
if docker-compose exec -T postgres pg_isready -U juggernaut > /dev/null 2>&1; then
    echo "✅ PostgreSQL: Healthy"
else
    echo "❌ PostgreSQL: Not ready"
fi

# Check Redis
if docker-compose exec -T redis redis-cli ping > /dev/null 2>&1; then
    echo "✅ Redis: Healthy"
else
    echo "❌ Redis: Not ready"
fi

# Check Backend API
if curl -s http://localhost:8000/health > /dev/null 2>&1; then
    echo "✅ Backend API: Healthy"
else
    echo "❌ Backend API: Not ready"
fi

# Check Frontend
if curl -s http://localhost:3000 > /dev/null 2>&1; then
    echo "✅ Frontend: Healthy"
else
    echo "❌ Frontend: Not ready"
fi

echo ""
echo "🌐 Access URLs:"
echo "   API Documentation: http://localhost:8000/docs"
echo "   Frontend Dashboard: http://localhost:3000"
echo "   API Base: http://localhost:8000/api/v1"

# Made with Bob
