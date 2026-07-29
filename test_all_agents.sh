#!/bin/bash
echo "=== Testing All AI Agent Endpoints ==="
echo ""

echo "1. Market Analysis Agent"
echo "------------------------"
curl -s -X POST http://localhost:8000/api/v1/analysis/market \
  -H "Content-Type: application/json" \
  -d '{"league": "NWSL", "timeframe": "5Y"}' | head -c 300
echo -e "\n"

echo "2. Return Prediction Agent"
echo "--------------------------"
curl -s -X POST http://localhost:8000/api/v1/analysis/returns \
  -H "Content-Type: application/json" \
  -d '{"league": "WNBA", "initial_investment": 50000000, "ownership_stake": 15.0, "timeframe": "5Y"}' | head -c 300
echo -e "\n"

echo "3. Investor Discovery Agent"
echo "---------------------------"
curl -s -X POST http://localhost:8000/api/v1/investors/discover \
  -H "Content-Type: application/json" \
  -d '{"criteria": {"investor_types": ["Private Equity"], "min_aum": 1000000000, "sports_focus": true}, "limit": 3}' | head -c 300
echo -e "\n"

echo "4. Outreach Agent"
echo "-----------------"
curl -s -X POST http://localhost:8000/api/v1/outreach/generate \
  -H "Content-Type: application/json" \
  -d '{"investor_id": "inv_001", "material_type": "email"}' | head -c 300
echo -e "\n"

echo "=== All Tests Complete ==="
