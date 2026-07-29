"""
Outreach API routes - Generate personalized investor materials.
"""

from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session

from api.models.schemas import OutreachRequest, OutreachResponse
from api.models.database import OutreachMaterial, Investor
from agents.outreach import OutreachAgent
from utils.database import get_db
from utils.auth import get_current_active_user
from api.models.user import User
from utils.logger import get_logger

logger = get_logger(__name__)
router = APIRouter()

# Initialize agent
outreach_agent = OutreachAgent()


@router.post("/generate", response_model=OutreachResponse)
async def generate_outreach(
    request: OutreachRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Generate personalized outreach materials for an investor.
    
    Supports: email, pitch_deck, executive_summary, meeting_brief
    """
    try:
        logger.info(f"Generating {request.material_type} for investor {request.investor_id}")
        
        # Get investor profile
        investor = db.query(Investor).filter(
            Investor.external_id == request.investor_id
        ).first()
        
        if not investor:
            raise HTTPException(status_code=404, detail="Investor not found")
        
        # Prepare investor profile
        investor_profile = {
            "investor_id": investor.external_id,
            "name": investor.name,
            "type": investor.investor_type,
            "investment_history": investor.investment_history or [],
            "recommended_approach": investor.recommended_approach
        }
        
        # Get market analysis if provided
        market_analysis = None
        if request.market_analysis_id:
            from api.models.database import MarketAnalysis
            ma = db.query(MarketAnalysis).filter(
                MarketAnalysis.id == request.market_analysis_id
            ).first()
            if ma:
                market_analysis = ma.full_analysis
        
        # Get return prediction if provided
        return_prediction = None
        if request.return_prediction_id:
            from api.models.database import ReturnPrediction
            rp = db.query(ReturnPrediction).filter(
                ReturnPrediction.id == request.return_prediction_id
            ).first()
            if rp:
                return_prediction = rp.full_prediction
        
        # Generate outreach material
        input_data = {
            "investor_profile": investor_profile,
            "material_type": request.material_type.value,
            "market_analysis": market_analysis,
            "return_prediction": return_prediction,
            "custom_notes": request.custom_notes or ""
        }
        
        result = await outreach_agent.process(input_data)

        # Save synchronously so we can return the real material_id
        content = result.get("content", {})
        material = OutreachMaterial(
            investor_id=investor.id,
            material_type=request.material_type.value,
            subject_line=content.get("subject") if isinstance(content, dict) else None,
            content=str(content),
            structured_content=content if isinstance(content, dict) else {"text": str(content)},
            status="draft",
        )
        db.add(material)
        db.commit()
        db.refresh(material)

        logger.info(f"Outreach material generated for {investor.name}: id={material.id}")

        return OutreachResponse(
            material_id=material.id,
            investor_id=request.investor_id,
            material_type=request.material_type.value,
            subject_line=material.subject_line,
            content=material.content,
            created_at=material.created_at,
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Outreach generation failed: {str(e)}")
        raise HTTPException(status_code=500, detail="Outreach generation failed")


@router.get("/{material_id}")
async def get_outreach_material(
    material_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get a specific outreach material by ID."""
    material = db.query(OutreachMaterial).filter(
        OutreachMaterial.id == material_id
    ).first()
    
    if not material:
        raise HTTPException(status_code=404, detail="Outreach material not found")
    
    return material


@router.get("/investor/{investor_id}")
async def list_investor_outreach(
    investor_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """List all outreach materials for an investor."""
    investor = db.query(Investor).filter(
        Investor.external_id == investor_id
    ).first()
    
    if not investor:
        raise HTTPException(status_code=404, detail="Investor not found")
    
    materials = db.query(OutreachMaterial).filter(
        OutreachMaterial.investor_id == investor.id
    ).order_by(OutreachMaterial.created_at.desc()).all()
    
    return {"total": len(materials), "materials": materials}



# Made with Bob
