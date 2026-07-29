"""
Investors API routes - Investor discovery and management.
"""

from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List, Optional

from api.models.schemas import (
    InvestorDiscoveryRequest,
    InvestorDiscoveryResponse,
    InvestorProfile,
    InvestorTypeEnum,
    SuccessResponse,
)
from api.models.database import Investor
from agents import InvestorDiscoveryAgent
from collectors.investor_collector import InvestorCollector
from utils.database import get_db
from utils.auth import get_current_active_user
from api.models.user import User
from utils.logger import get_logger

logger = get_logger(__name__)
router = APIRouter()

# Initialize agent and collector
investor_agent = InvestorDiscoveryAgent()
_investor_collector = InvestorCollector()


@router.post("/discover", response_model=InvestorDiscoveryResponse)
async def discover_investors(
    request: InvestorDiscoveryRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Discover and score potential investors.
    
    This endpoint identifies investors matching the specified criteria
    and scores them based on fit with WNBA/NWSL investment opportunities.
    """
    try:
        logger.info(f"Investor discovery request with criteria: {request.criteria}")
        
        # Collect real investor data
        try:
            investor_data = await _investor_collector.collect(
                request.criteria.model_dump(exclude_none=True)
            )
        except Exception:
            investor_data = []

        # Prepare input data
        input_data = {
            "criteria": request.criteria.model_dump(exclude_none=True),
            "limit": request.limit,
            "investor_data": investor_data,
        }
        
        # Run discovery
        discovery_result = await investor_agent.process(input_data)
        
        # Save investors to database in background
        if discovery_result.get("investors"):
            background_tasks.add_task(
                save_investors,
                db,
                discovery_result["investors"]
            )
        
        logger.info(f"Discovered {discovery_result.get('total_found', 0)} investors")
        return discovery_result
        
    except Exception as e:
        logger.error(f"Investor discovery failed: {str(e)}")
        raise HTTPException(status_code=500, detail="Investor discovery failed")


@router.post("/score/{investor_id}")
async def score_investor(
    investor_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Score a specific investor.
    
    Analyzes an investor's profile and generates a fit score for
    WNBA/NWSL investment opportunities.
    """
    try:
        # Get investor from database
        investor = db.query(Investor).filter(
            Investor.external_id == investor_id
        ).first()
        
        if not investor:
            raise HTTPException(status_code=404, detail="Investor not found")
        
        # Prepare investor profile
        investor_profile = {
            "name": investor.name,
            "type": investor.investor_type,
            "aum": investor.aum,
            "investment_history": investor.investment_history
        }
        
        # Score investor
        scoring_result = await investor_agent.score_investor(investor_profile)
        
        logger.info(f"Scored investor {investor_id}")
        return scoring_result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Investor scoring failed: {str(e)}")
        raise HTTPException(status_code=500, detail="Investor scoring failed")


@router.get("/{investor_id}", response_model=InvestorProfile)
async def get_investor(
    investor_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get a specific investor by ID."""
    investor = db.query(Investor).filter(
        Investor.external_id == investor_id
    ).first()
    
    if not investor:
        raise HTTPException(status_code=404, detail="Investor not found")
    
    # Convert database model to response schema
    return InvestorProfile(
        investor_id=investor.external_id,
        name=investor.name,
        type=investor.investor_type,
        score=investor.overall_score or 0.0,
        fit_analysis=investor.fit_analysis or {
            "sports_history": {},
            "womens_sports_focus": {},
            "capacity": {}
        },
        contact_info={
            "primary_contact": investor.primary_contact_name or "N/A",
            "title": investor.primary_contact_title or "N/A",
            "email": investor.primary_contact_email,
            "linkedin": investor.primary_contact_linkedin
        },
        recommended_approach=investor.recommended_approach or "No approach defined yet"
    )


@router.get("/")
async def list_investors(
    investor_type: Optional[InvestorTypeEnum] = None,
    min_score: Optional[float] = None,
    limit: int = 50,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """List investors with optional filters."""
    query = db.query(Investor).filter(Investor.is_active == True)

    if investor_type:
        query = query.filter(Investor.investor_type == investor_type.value)
    
    if min_score:
        query = query.filter(Investor.overall_score >= min_score)
    
    investors = query.order_by(
        Investor.overall_score.desc()
    ).limit(limit).all()
    
    return {
        "total": len(investors),
        "investors": investors
    }


@router.put("/{investor_id}/contact")
async def mark_contacted(
    investor_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Mark an investor as contacted."""
    investor = db.query(Investor).filter(
        Investor.external_id == investor_id
    ).first()
    
    if not investor:
        raise HTTPException(status_code=404, detail="Investor not found")
    
    from datetime import datetime, timezone
    investor.contacted = True
    investor.contact_date = datetime.now(timezone.utc)
    db.commit()
    
    return SuccessResponse(
        status="success",
        message=f"Investor {investor_id} marked as contacted"
    )


# Background tasks
def save_investors(db: Session, investors_data: List[dict]):
    """Save discovered investors to database."""
    try:
        for investor_data in investors_data:
            # Check if investor already exists
            existing = db.query(Investor).filter(
                Investor.external_id == investor_data.get("investor_id")
            ).first()
            
            if existing:
                # Update existing investor
                existing.overall_score = investor_data.get("score")
                existing.fit_analysis = investor_data.get("fit_analysis")
                existing.recommended_approach = investor_data.get("recommended_approach")
                logger.info(f"Updated investor: {existing.external_id}")
            else:
                # Create new investor
                fit_analysis = investor_data.get("fit_analysis", {})
                contact_info = investor_data.get("contact_info", {})
                
                investor = Investor(
                    external_id=investor_data.get("investor_id"),
                    name=investor_data.get("name"),
                    investor_type=investor_data.get("type"),
                    overall_score=investor_data.get("score"),
                    sports_history_score=fit_analysis.get("sports_history", {}).get("score"),
                    womens_sports_score=fit_analysis.get("womens_sports_focus", {}).get("score"),
                    capacity_score=fit_analysis.get("capacity", {}).get("score"),
                    geographic_score=fit_analysis.get("geographic", {}).get("score"),
                    network_score=fit_analysis.get("network", {}).get("score"),
                    aum=fit_analysis.get("capacity", {}).get("aum"),
                    typical_check_size=fit_analysis.get("capacity", {}).get("typical_check_size"),
                    investment_history=fit_analysis.get("sports_history", {}).get("investments"),
                    primary_contact_name=contact_info.get("primary_contact"),
                    primary_contact_title=contact_info.get("title"),
                    primary_contact_email=contact_info.get("email"),
                    primary_contact_linkedin=contact_info.get("linkedin"),
                    company_website=contact_info.get("website"),
                    fit_analysis=fit_analysis,
                    recommended_approach=investor_data.get("recommended_approach"),
                    data_source="ai_discovery"
                )
                db.add(investor)
                logger.info(f"Created new investor: {investor.external_id}")
        
        db.commit()
        logger.info(f"Saved {len(investors_data)} investors to database")
    except Exception as e:
        logger.error(f"Failed to save investors: {str(e)}")
        db.rollback()

# Made with Bob
