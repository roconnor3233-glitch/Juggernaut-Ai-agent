"""
Dashboard API routes - Executive dashboard metrics.
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional

from api.models.schemas import DashboardMetrics, MarketHealthMetrics, OpportunityMetrics, InvestorPipelineMetrics, RecentInsight
from api.models.database import MarketAnalysis, ReturnPrediction, Investor
from utils.database import get_db
from utils.auth import get_current_active_user
from api.models.user import User
from utils.logger import get_logger
from datetime import datetime, timedelta, timezone

logger = get_logger(__name__)
router = APIRouter()


@router.get("/metrics", response_model=DashboardMetrics)
async def get_dashboard_metrics(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Get executive dashboard metrics.
    
    Returns high-level KPIs including market health, top opportunities,
    investor pipeline status, and recent insights.
    """
    try:
        # Market Health
        wnba_analyses = db.query(MarketAnalysis).filter(
            MarketAnalysis.league == "WNBA"
        ).order_by(MarketAnalysis.created_at.desc()).limit(5).all()
        
        nwsl_analyses = db.query(MarketAnalysis).filter(
            MarketAnalysis.league == "NWSL"
        ).order_by(MarketAnalysis.created_at.desc()).limit(5).all()
        
        wnba_score = sum(a.investment_score or 0 for a in wnba_analyses) / len(wnba_analyses) if wnba_analyses else 5.0
        nwsl_score = sum(a.investment_score or 0 for a in nwsl_analyses) / len(nwsl_analyses) if nwsl_analyses else 5.0
        
        # Determine trend
        if len(wnba_analyses) >= 2:
            trend = "up" if wnba_analyses[0].investment_score > wnba_analyses[1].investment_score else "down"
        else:
            trend = "stable"
        
        market_health = MarketHealthMetrics(
            wnba_score=wnba_score,
            nwsl_score=nwsl_score,
            trend=trend
        )
        
        # Top Opportunities
        recent_predictions = db.query(ReturnPrediction).order_by(
            ReturnPrediction.irr.desc()
        ).limit(5).all()
        
        top_opportunities = []
        for pred in recent_predictions:
            if pred.market_analysis:
                top_opportunities.append(OpportunityMetrics(
                    league=pred.market_analysis.league,
                    opportunity_type="Franchise Investment",
                    score=pred.market_analysis.investment_score or 0,
                    estimated_return=pred.irr or 0
                ))
        
        # Investor Pipeline
        total_investors = db.query(func.count(Investor.id)).filter(
            Investor.is_active == True
        ).scalar()
        
        high_priority = db.query(func.count(Investor.id)).filter(
            Investor.is_active == True,
            Investor.overall_score >= 80
        ).scalar()
        
        contacted = db.query(func.count(Investor.id)).filter(
            Investor.contacted == True
        ).scalar()
        
        investor_pipeline = InvestorPipelineMetrics(
            total_identified=total_investors or 0,
            high_priority=high_priority or 0,
            contacted=contacted or 0,
            in_discussion=0  # TODO: Track this separately
        )
        
        # Recent Insights
        recent_insights = []
        
        # Add recent market analyses as insights
        for analysis in (wnba_analyses + nwsl_analyses)[:3]:
            recent_insights.append(RecentInsight(
                title=f"{analysis.league} Market Update",
                summary=f"Investment score: {analysis.investment_score}/10 - {analysis.recommendation}",
                date=analysis.created_at,
                priority="high" if analysis.investment_score >= 7 else "medium"
            ))
        
        return DashboardMetrics(
            market_health=market_health,
            top_opportunities=top_opportunities,
            investor_pipeline=investor_pipeline,
            recent_insights=recent_insights
        )
        
    except Exception as e:
        logger.error(f"Failed to get dashboard metrics: {str(e)}")
        # Return default metrics on error
        return DashboardMetrics(
            market_health=MarketHealthMetrics(
                wnba_score=5.0,
                nwsl_score=5.0,
                trend="stable"
            ),
            top_opportunities=[],
            investor_pipeline=InvestorPipelineMetrics(
                total_identified=0,
                high_priority=0,
                contacted=0,
                in_discussion=0
            ),
            recent_insights=[]
        )


@router.get("/market-trends")
async def get_market_trends(
    league: Optional[str] = None,
    days: int = 30,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get market trend data for charts."""
    # Use naive UTC datetime — works with both SQLite (naive) and PostgreSQL
    # (TIMESTAMPTZ; psycopg2 accepts naive datetime and treats it as UTC).
    cutoff_date = (datetime.now(timezone.utc) - timedelta(days=days)).replace(tzinfo=None)

    query = db.query(MarketAnalysis).filter(
        MarketAnalysis.created_at >= cutoff_date
    )
    
    if league:
        query = query.filter(MarketAnalysis.league == league)
    
    analyses = query.order_by(MarketAnalysis.created_at.asc()).all()
    
    trend_data = []
    for analysis in analyses:
        trend_data.append({
            "date": analysis.created_at.isoformat(),
            "league": analysis.league,
            "investment_score": analysis.investment_score,
            "viewership_growth": analysis.viewership_yoy_growth,
            "attendance_growth": analysis.attendance_yoy_growth,
            "sponsorship_growth": analysis.sponsorship_yoy_growth
        })
    
    return {"trends": trend_data}


@router.get("/investor-stats")
async def get_investor_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get investor statistics."""
    # Count by type
    type_counts = db.query(
        Investor.investor_type,
        func.count(Investor.id)
    ).filter(
        Investor.is_active == True
    ).group_by(Investor.investor_type).all()
    
    # Score distribution
    score_ranges = [
        ("90-100", 90, 100),
        ("80-89", 80, 89),
        ("70-79", 70, 79),
        ("60-69", 60, 69),
        ("<60", 0, 59)
    ]
    
    score_distribution = []
    for label, min_score, max_score in score_ranges:
        count = db.query(func.count(Investor.id)).filter(
            Investor.is_active == True,
            Investor.overall_score >= min_score,
            Investor.overall_score <= max_score
        ).scalar()
        score_distribution.append({"range": label, "count": count})
    
    return {
        "by_type": [{"type": t, "count": c} for t, c in type_counts],
        "score_distribution": score_distribution
    }

# Made with Bob
