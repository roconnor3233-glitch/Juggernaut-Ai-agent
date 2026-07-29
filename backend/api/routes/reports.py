"""
Reports API routes - Generate comprehensive reports.
"""

from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from typing import Optional

from api.models.schemas import ReportGenerationRequest, ReportResponse, ReportType
from api.models.database import Report, MarketAnalysis, ReturnPrediction
from utils.database import get_db
from utils.auth import get_current_active_user
from api.models.user import User
from utils.logger import get_logger

logger = get_logger(__name__)
router = APIRouter()


@router.post("/generate", response_model=ReportResponse)
async def generate_report(
    request: ReportGenerationRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Generate a comprehensive report.
    
    Combines market analysis, return predictions, and investor data
    into a formatted report.
    """
    try:
        logger.info(f"Generating {request.report_type} report: {request.title}")
        
        # Gather data for report
        report_data = {}
        
        if request.market_analysis_id:
            market_analysis = db.query(MarketAnalysis).filter(
                MarketAnalysis.id == request.market_analysis_id
            ).first()
            if market_analysis:
                report_data["market_analysis"] = market_analysis.full_analysis
        
        if request.return_prediction_id:
            return_prediction = db.query(ReturnPrediction).filter(
                ReturnPrediction.id == request.return_prediction_id
            ).first()
            if return_prediction:
                report_data["return_prediction"] = return_prediction.full_prediction
        
        # Generate executive summary
        executive_summary = _generate_executive_summary(
            request.report_type.value,
            report_data
        )
        
        # Create report (only include IDs if they're valid)
        report_kwargs = {
            "report_type": request.report_type.value,
            "title": request.title,
            "executive_summary": executive_summary,
            "full_content": report_data,
            "generated_by": "system"
        }
        
        # Only add foreign keys if they're valid (not None and not 0)
        if request.market_analysis_id and request.market_analysis_id > 0:
            report_kwargs["market_analysis_id"] = request.market_analysis_id
        
        if request.return_prediction_id and request.return_prediction_id > 0:
            report_kwargs["return_prediction_id"] = request.return_prediction_id
        
        report = Report(**report_kwargs)
        
        db.add(report)
        db.commit()
        db.refresh(report)
        
        logger.info(f"Report generated: {report.id}")
        
        return ReportResponse(
            report_id=report.id,
            report_type=report.report_type,
            title=report.title,
            executive_summary=report.executive_summary,
            created_at=report.created_at,
            download_url=f"/api/v1/reports/{report.id}/download"
        )
        
    except Exception as e:
        logger.error(f"Report generation failed: {str(e)}")
        raise HTTPException(status_code=500, detail="Report generation failed")


@router.get("/{report_id}")
async def get_report(
    report_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get a specific report by ID."""
    report = db.query(Report).filter(Report.id == report_id).first()
    
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    
    return report


@router.get("/")
async def list_reports(
    report_type: Optional[ReportType] = None,
    limit: int = 20,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """List recent reports."""
    query = db.query(Report)

    if report_type:
        query = query.filter(Report.report_type == report_type.value)
    
    reports = query.order_by(Report.created_at.desc()).limit(limit).all()
    
    return {"total": len(reports), "reports": reports}


def _generate_executive_summary(report_type: str, data: dict) -> str:
    """Generate executive summary from report data."""
    summary_parts = [f"Executive Summary - {report_type.title()} Report"]
    
    if "market_analysis" in data:
        ma = data["market_analysis"]
        summary_parts.append(
            f"\nMarket Analysis: {ma.get('league')} shows {ma.get('recommendation', 'N/A')} "
            f"with investment score of {ma.get('investment_score', 0)}/10."
        )
    
    if "return_prediction" in data:
        rp = data["return_prediction"]
        returns = rp.get("returns", {})
        summary_parts.append(
            f"\nReturn Projection: {returns.get('irr', 0):.1%} IRR with "
            f"{returns.get('roi_5_year', 0):.1f}x ROI over 5 years."
        )
    
    return "\n".join(summary_parts)

# Made with Bob
