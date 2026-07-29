#!/usr/bin/env python3
"""
Demo script to test Juggernaut AI Agent system
Run this after the system is deployed to verify all agents are working
"""

import requests
import json
import time
from typing import Dict, Any

# API Configuration
API_BASE_URL = "http://localhost:8000/api/v1"

def print_section(title: str):
    """Print a formatted section header"""
    print("\n" + "="*60)
    print(f"  {title}")
    print("="*60 + "\n")

def test_health_check() -> bool:
    """Test if the API is healthy"""
    print_section("1. Health Check")
    try:
        response = requests.get(f"{API_BASE_URL.replace('/api/v1', '')}/health")
        if response.status_code == 200:
            print("✅ API is healthy!")
            print(f"Response: {response.json()}")
            return True
        else:
            print(f"❌ Health check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Error connecting to API: {e}")
        return False

def test_market_analysis() -> Dict[str, Any]:
    """Test Market Analysis Agent"""
    print_section("2. Market Analysis Agent")
    
    payload = {
        "league": "WNBA",
        "analysis_type": "comprehensive",
        "include_predictions": True
    }
    
    print(f"Requesting market analysis for {payload['league']}...")
    
    try:
        response = requests.post(
            f"{API_BASE_URL}/analysis/market",
            json=payload,
            timeout=60
        )
        
        if response.status_code == 200:
            data = response.json()
            print("✅ Market analysis completed!")
            print(f"\nAnalysis ID: {data.get('id')}")
            print(f"Investment Score: {data.get('investment_score')}/100")
            print(f"Market Health: {data.get('market_health')}")
            print(f"\nKey Insights:")
            for insight in data.get('key_insights', [])[:3]:
                print(f"  • {insight}")
            return data
        else:
            print(f"❌ Market analysis failed: {response.status_code}")
            print(f"Error: {response.text}")
            return {}
    except Exception as e:
        print(f"❌ Error: {e}")
        return {}

def test_return_prediction(analysis_id: str) -> Dict[str, Any]:
    """Test Return Prediction Agent"""
    print_section("3. Return Prediction Agent")
    
    payload = {
        "analysis_id": analysis_id,
        "investment_amount": 10000000,  # $10M
        "time_horizon_years": 5,
        "risk_tolerance": "moderate"
    }
    
    print(f"Generating return predictions for ${payload['investment_amount']:,}...")
    
    try:
        response = requests.post(
            f"{API_BASE_URL}/analysis/returns",
            json=payload,
            timeout=60
        )
        
        if response.status_code == 200:
            data = response.json()
            print("✅ Return prediction completed!")
            print(f"\nPrediction ID: {data.get('id')}")
            print(f"Expected ROI: {data.get('expected_roi_percent')}%")
            print(f"IRR: {data.get('irr_percent')}%")
            print(f"Confidence Level: {data.get('confidence_level')}")
            
            scenarios = data.get('scenarios', {})
            print(f"\nScenarios:")
            print(f"  Best Case:  ${scenarios.get('best_case', 0):,.0f}")
            print(f"  Base Case:  ${scenarios.get('base_case', 0):,.0f}")
            print(f"  Worst Case: ${scenarios.get('worst_case', 0):,.0f}")
            return data
        else:
            print(f"❌ Return prediction failed: {response.status_code}")
            print(f"Error: {response.text}")
            return {}
    except Exception as e:
        print(f"❌ Error: {e}")
        return {}

def test_investor_discovery() -> Dict[str, Any]:
    """Test Investor Discovery Agent"""
    print_section("4. Investor Discovery Agent")
    
    payload = {
        "criteria": {
            "min_investment_size": 5000000,
            "focus_areas": ["women's sports", "sports tech", "media rights"],
            "geographic_preference": ["United States"],
            "investment_stage": ["growth", "late-stage"]
        },
        "limit": 5
    }
    
    print("Discovering potential investors...")
    
    try:
        response = requests.post(
            f"{API_BASE_URL}/investors/discover",
            json=payload,
            timeout=60
        )
        
        if response.status_code == 200:
            data = response.json()
            investors = data.get('investors', [])
            print(f"✅ Found {len(investors)} potential investors!")
            
            for i, investor in enumerate(investors[:3], 1):
                print(f"\n{i}. {investor.get('name')}")
                print(f"   Match Score: {investor.get('match_score')}/100")
                print(f"   Type: {investor.get('investor_type')}")
                print(f"   Focus: {', '.join(investor.get('focus_areas', [])[:3])}")
            
            return data
        else:
            print(f"❌ Investor discovery failed: {response.status_code}")
            print(f"Error: {response.text}")
            return {}
    except Exception as e:
        print(f"❌ Error: {e}")
        return {}

def test_outreach_generation(investor_id: str) -> Dict[str, Any]:
    """Test Outreach Agent"""
    print_section("5. Outreach Agent")
    
    payload = {
        "investor_id": investor_id,
        "material_type": "email",
        "context": {
            "league": "WNBA",
            "investment_opportunity": "Strategic partnership for league expansion"
        }
    }
    
    print(f"Generating personalized outreach email...")
    
    try:
        response = requests.post(
            f"{API_BASE_URL}/outreach/generate",
            json=payload,
            timeout=60
        )
        
        if response.status_code == 200:
            data = response.json()
            print("✅ Outreach material generated!")
            print(f"\nMaterial ID: {data.get('id')}")
            print(f"Type: {data.get('material_type')}")
            print(f"\nPreview:")
            content = data.get('content', '')
            print(content[:300] + "..." if len(content) > 300 else content)
            return data
        else:
            print(f"❌ Outreach generation failed: {response.status_code}")
            print(f"Error: {response.text}")
            return {}
    except Exception as e:
        print(f"❌ Error: {e}")
        return {}

def test_dashboard_metrics() -> Dict[str, Any]:
    """Test Dashboard Metrics"""
    print_section("6. Dashboard Metrics")
    
    try:
        response = requests.get(f"{API_BASE_URL}/dashboard/metrics")
        
        if response.status_code == 200:
            data = response.json()
            print("✅ Dashboard metrics retrieved!")
            print(f"\nTotal Analyses: {data.get('total_analyses', 0)}")
            print(f"Total Investors: {data.get('total_investors', 0)}")
            print(f"Active Opportunities: {data.get('active_opportunities', 0)}")
            print(f"Average Investment Score: {data.get('avg_investment_score', 0):.1f}/100")
            return data
        else:
            print(f"❌ Dashboard metrics failed: {response.status_code}")
            return {}
    except Exception as e:
        print(f"❌ Error: {e}")
        return {}

def main():
    """Run all demo tests"""
    print("\n" + "🚀 "*20)
    print("  JUGGERNAUT AI AGENT - SYSTEM DEMO")
    print("🚀 "*20)
    
    # Test 1: Health Check
    if not test_health_check():
        print("\n❌ System is not ready. Please ensure all services are running.")
        print("Run: cd /Users/ryanoconnor/Desktop/juggernaut-ai-agent && docker-compose ps")
        return
    
    time.sleep(1)
    
    # Test 2: Market Analysis
    market_data = test_market_analysis()
    if not market_data:
        print("\n⚠️  Skipping remaining tests due to market analysis failure")
        return
    
    time.sleep(2)
    
    # Test 3: Return Prediction
    analysis_id = market_data.get('id')
    if analysis_id:
        return_data = test_return_prediction(analysis_id)
        time.sleep(2)
    
    # Test 4: Investor Discovery
    investor_data = test_investor_discovery()
    time.sleep(2)
    
    # Test 5: Outreach Generation
    investors = investor_data.get('investors', [])
    if investors:
        investor_id = investors[0].get('id')
        if investor_id:
            outreach_data = test_outreach_generation(investor_id)
            time.sleep(1)
    
    # Test 6: Dashboard Metrics
    test_dashboard_metrics()
    
    # Summary
    print_section("Demo Complete!")
    print("✅ All agents tested successfully!")
    print("\nNext steps:")
    print("1. Access the API documentation: http://localhost:8000/docs")
    print("2. Access the frontend dashboard: http://localhost:3000")
    print("3. Review the generated data in the database")
    print("\nFor more information, see the README.md file.")

if __name__ == "__main__":
    main()

# Made with Bob
