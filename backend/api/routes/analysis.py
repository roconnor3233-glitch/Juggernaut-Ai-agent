"""
Analysis API routes - Market analysis and return predictions.
"""

from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from sqlalchemy.orm import Session
from typing import Dict, Any

from api.models.schemas import (
    MarketAnalysisRequest,
    MarketAnalysisResponse,
    ReturnPredictionRequest,
    ReturnPredictionResponse,
    SuccessResponse,
    ErrorResponse
)
from api.models.database import MarketAnalysis, ReturnPrediction
from agents import MarketAnalysisAgent, ReturnPredictionAgent
from collectors.sports_data_collector import SportsDataCollector
from collectors.trends_collector import TrendsCollector
from utils.database import get_db
from utils.auth import get_current_active_user
from api.models.user import User
from utils.logger import get_logger

logger = get_logger(__name__)
router = APIRouter()

# Initialize agents and collectors
market_agent = MarketAnalysisAgent()
return_agent = ReturnPredictionAgent()
_sports_collector = SportsDataCollector()
_trends_collector = TrendsCollector()


@router.post("/market", response_model=MarketAnalysisResponse)
async def analyze_market(
    request: MarketAnalysisRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Analyze market trends for WNBA or NWSL.
    
    This endpoint analyzes viewership, attendance, sponsorship, media rights,
    and social sentiment to generate an investment report.
    """
    try:
        logger.info(f"Market analysis request for {request.league}")

        # Collect live market data
        try:
            sports_data = await _sports_collector.collect(request.league.value)
        except Exception:
            sports_data = {}
        try:
            # TrendsCollector.collect() expects a list of keywords
            league_keywords = {
                "WNBA": ["WNBA", "women's basketball"],
                "NWSL": ["NWSL", "women's soccer"],
            }
            trends_data = await _trends_collector.collect(
                league_keywords.get(request.league.value, [request.league.value])
            )
        except Exception:
            trends_data = {}

        market_data = {**sports_data, "trends": trends_data}

        # Prepare input data
        input_data = {
            "league": request.league.value,
            "timeframe": request.timeframe.value,
            "metrics": request.metrics or [],
            "market_data": market_data,
        }
        
        # Run analysis
        analysis_result = await market_agent.process(input_data)
        
        # Save to database in background
        background_tasks.add_task(
            save_market_analysis,
            db,
            analysis_result
        )
        
        logger.info(f"Market analysis completed for {request.league}")
        return analysis_result
        
    except Exception as e:
        logger.error(f"Market analysis failed: {str(e)}")
        raise HTTPException(status_code=500, detail="Market analysis failed")


@router.post("/returns", response_model=ReturnPredictionResponse)
async def predict_returns(
    request: ReturnPredictionRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Predict investment returns and generate financial forecasts.
    
    This endpoint generates revenue forecasts, valuation models, ROI/IRR
    projections, and scenario analysis.
    """
    try:
        logger.info(f"Return prediction request for {request.league}")
        
        # Get market analysis if provided
        market_analysis = None
        if request.market_analysis_id:
            market_analysis = db.query(MarketAnalysis).filter(
                MarketAnalysis.id == request.market_analysis_id
            ).first()
            if market_analysis:
                market_analysis = market_analysis.full_analysis
        
        # Collect live financial data
        try:
            financial_data = await _sports_collector.collect(request.league.value)
        except Exception:
            financial_data = {}

        # Prepare input data
        input_data = {
            "league": request.league.value,
            "investment_scenario": request.investment_scenario.model_dump(),
            "market_analysis": market_analysis,
            "financial_data": financial_data,
        }
        
        # Run prediction
        prediction_result = await return_agent.process(input_data)
        
        # Save to database in background
        background_tasks.add_task(
            save_return_prediction,
            db,
            prediction_result,
            request.market_analysis_id
        )
        
        logger.info(f"Return prediction completed for {request.league}")
        return prediction_result
        
    except Exception as e:
        logger.error(f"Return prediction failed: {str(e)}")
        raise HTTPException(status_code=500, detail="Return prediction failed")


@router.get("/market/{analysis_id}")
async def get_market_analysis(
    analysis_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get a specific market analysis by ID."""
    analysis = db.query(MarketAnalysis).filter(
        MarketAnalysis.id == analysis_id
    ).first()
    
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")
    
    return analysis


@router.get("/returns/{prediction_id}")
async def get_return_prediction(
    prediction_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get a specific return prediction by ID."""
    prediction = db.query(ReturnPrediction).filter(
        ReturnPrediction.id == prediction_id
    ).first()
    
    if not prediction:
        raise HTTPException(status_code=404, detail="Prediction not found")
    
    return prediction


@router.get("/market/league/{league}")
async def list_market_analyses(
    league: str,
    limit: int = 10,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """List recent market analyses for a league."""
    analyses = db.query(MarketAnalysis).filter(
        MarketAnalysis.league == league
    ).order_by(
        MarketAnalysis.created_at.desc()
    ).limit(limit).all()
    
    return {"total": len(analyses), "analyses": analyses}


# Background tasks
def save_market_analysis(db: Session, analysis_data: Dict[str, Any]):
    """Save market analysis to database."""
    try:
        analysis = MarketAnalysis(
            league=analysis_data.get("league"),
            timeframe=analysis_data.get("timeframe", "5Y"),
            viewership_current=analysis_data.get("viewership", {}).get("current"),
            viewership_yoy_growth=analysis_data.get("viewership", {}).get("yoy_growth"),
            viewership_trend=analysis_data.get("viewership", {}).get("trend"),
            viewership_forecast=analysis_data.get("viewership", {}).get("forecast_2027"),
            attendance_avg=analysis_data.get("attendance", {}).get("avg_per_game"),
            attendance_yoy_growth=analysis_data.get("attendance", {}).get("yoy_growth"),
            attendance_capacity_utilization=analysis_data.get("attendance", {}).get("capacity_utilization"),
            sponsorship_revenue=analysis_data.get("sponsorship", {}).get("total_revenue"),
            sponsorship_yoy_growth=analysis_data.get("sponsorship", {}).get("yoy_growth"),
            media_rights_value=analysis_data.get("media_rights", {}).get("current_deal_value"),
            media_rights_expiration=analysis_data.get("media_rights", {}).get("expiration"),
            media_rights_projected=analysis_data.get("media_rights", {}).get("projected_next_deal"),
            sentiment_score=analysis_data.get("sentiment", {}).get("score"),
            trending_topics=analysis_data.get("sentiment", {}).get("trending_topics"),
            investment_score=analysis_data.get("investment_score"),
            recommendation=analysis_data.get("recommendation"),
            full_analysis=analysis_data
        )
        db.add(analysis)
        db.commit()
        logger.info(f"Saved market analysis to database: {analysis.id}")
    except Exception as e:
        logger.error(f"Failed to save market analysis: {str(e)}")
        db.rollback()


def save_return_prediction(
    db: Session,
    prediction_data: Dict[str, Any],
    market_analysis_id: int = None
):
    """Save return prediction to database."""
    try:
        returns = prediction_data.get("returns", {})
        scenarios = prediction_data.get("scenarios", {})
        
        prediction = ReturnPrediction(
            market_analysis_id=market_analysis_id,
            initial_investment=prediction_data.get("investment_scenario", {}).get("initial_investment"),
            ownership_stake=prediction_data.get("investment_scenario", {}).get("ownership_stake"),
            investment_date=prediction_data.get("investment_scenario", {}).get("investment_date"),
            revenue_forecast=prediction_data.get("revenue_forecast"),
            valuation_forecast=prediction_data.get("valuation_forecast"),
            roi_5_year=returns.get("roi_5_year"),
            irr=returns.get("irr"),
            moic=returns.get("moic"),
            best_case_irr=scenarios.get("best_case", {}).get("irr"),
            best_case_roi=scenarios.get("best_case", {}).get("roi"),
            base_case_irr=scenarios.get("base_case", {}).get("irr"),
            base_case_roi=scenarios.get("base_case", {}).get("roi"),
            worst_case_irr=scenarios.get("worst_case", {}).get("irr"),
            worst_case_roi=scenarios.get("worst_case", {}).get("roi"),
            risk_factors=prediction_data.get("risk_factors"),
            full_prediction=prediction_data
        )
        db.add(prediction)
        db.commit()
        logger.info(f"Saved return prediction to database: {prediction.id}")
    except Exception as e:
        logger.error(f"Failed to save return prediction: {str(e)}")
        db.rollback()

# Made with Bob
