"""
Pydantic schemas for API request/response validation.
Fully migrated to Pydantic v2 ConfigDict API.
"""

from pydantic import BaseModel, Field, EmailStr, ConfigDict
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum


class LeagueEnum(str, Enum):
    """Supported leagues."""
    WNBA = "WNBA"
    NWSL = "NWSL"


class TimeframeEnum(str, Enum):
    """Analysis timeframes."""
    ONE_YEAR = "1Y"
    THREE_YEARS = "3Y"
    FIVE_YEARS = "5Y"
    TEN_YEARS = "10Y"


class InvestorTypeEnum(str, Enum):
    """Investor types."""
    PRIVATE_EQUITY = "Private Equity"
    FAMILY_OFFICE = "Family Office"
    SPORTS_FUND = "Sports Fund"
    INSTITUTIONAL = "Institutional"
    HNWI = "High Net Worth Individual"
    STRATEGIC = "Strategic Corporate"


# Market Analysis Schemas
class MarketAnalysisRequest(BaseModel):
    """Request for market analysis."""
    league: LeagueEnum
    timeframe: TimeframeEnum = TimeframeEnum.FIVE_YEARS
    metrics: Optional[List[str]] = None

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "league": "WNBA",
                "timeframe": "5Y",
                "metrics": ["viewership", "attendance", "sponsorship"],
            }
        }
    )


class ViewershipMetrics(BaseModel):
    """Viewership metrics."""
    current: int
    yoy_growth: float
    trend: str
    forecast_2027: Optional[int] = None


class AttendanceMetrics(BaseModel):
    """Attendance metrics."""
    avg_per_game: int
    yoy_growth: float
    capacity_utilization: float


class SponsorshipMetrics(BaseModel):
    """Sponsorship metrics."""
    total_revenue: float
    yoy_growth: float
    major_sponsors: List[str]


class MediaRightsMetrics(BaseModel):
    """Media rights metrics."""
    current_deal_value: float
    expiration: str
    projected_next_deal: float


class SentimentMetrics(BaseModel):
    """Sentiment analysis metrics."""
    score: float
    trending_topics: List[str]


class MarketAnalysisResponse(BaseModel):
    """Market analysis response."""
    league: str
    analysis_date: datetime
    viewership: ViewershipMetrics
    attendance: AttendanceMetrics
    sponsorship: SponsorshipMetrics
    media_rights: MediaRightsMetrics
    sentiment: SentimentMetrics
    investment_score: float
    recommendation: str

    model_config = ConfigDict(from_attributes=True)


# Return Prediction Schemas
class InvestmentScenario(BaseModel):
    """Investment scenario parameters."""
    initial_investment: float = Field(..., gt=0)
    ownership_stake: float = Field(..., gt=0, le=1)
    investment_date: str


class ReturnPredictionRequest(BaseModel):
    """Request for return prediction."""
    league: LeagueEnum
    investment_scenario: InvestmentScenario
    market_analysis_id: Optional[int] = None

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "league": "WNBA",
                "investment_scenario": {
                    "initial_investment": 50000000,
                    "ownership_stake": 0.15,
                    "investment_date": "2026-Q3",
                },
            }
        }
    )


class ScenarioReturns(BaseModel):
    """Returns for a specific scenario."""
    irr: float
    roi: float


class ReturnPredictionResponse(BaseModel):
    """Return prediction response."""
    investment_scenario: InvestmentScenario
    revenue_forecast: Dict[str, float]
    valuation_forecast: Dict[str, float]
    returns: Dict[str, float]
    scenarios: Dict[str, ScenarioReturns]
    risk_factors: List[str]

    model_config = ConfigDict(from_attributes=True)


# Investor Discovery Schemas
class InvestorSearchCriteria(BaseModel):
    """Criteria for investor search."""
    investor_types: Optional[List[InvestorTypeEnum]] = None
    min_aum: Optional[float] = None
    max_aum: Optional[float] = None
    min_check_size: Optional[float] = None
    sports_focus: Optional[bool] = None
    womens_sports_focus: Optional[bool] = None
    geographic_regions: Optional[List[str]] = None
    min_score: Optional[float] = Field(None, ge=0, le=100)


class InvestorDiscoveryRequest(BaseModel):
    """Request for investor discovery."""
    criteria: InvestorSearchCriteria
    limit: int = Field(50, ge=1, le=200)

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "criteria": {
                    "investor_types": ["Private Equity", "Family Office"],
                    "min_aum": 500000000,
                    "sports_focus": True,
                    "min_score": 70,
                },
                "limit": 50,
            }
        }
    )


class ContactInfo(BaseModel):
    """Investor contact information."""
    primary_contact: str
    title: str
    email: Optional[EmailStr] = None
    linkedin: Optional[str] = None


class FitAnalysis(BaseModel):
    """Investor fit analysis."""
    sports_history: Dict[str, Any]
    womens_sports_focus: Dict[str, Any]
    capacity: Dict[str, Any]


class InvestorProfile(BaseModel):
    """Investor profile."""
    investor_id: str
    name: str
    type: str
    score: float
    fit_analysis: FitAnalysis
    contact_info: ContactInfo
    recommended_approach: str

    model_config = ConfigDict(from_attributes=True)


class InvestorDiscoveryResponse(BaseModel):
    """Investor discovery response."""
    total_found: int
    investors: List[InvestorProfile]


# Outreach Schemas
class OutreachMaterialType(str, Enum):
    """Types of outreach materials."""
    EMAIL = "email"
    PITCH_DECK = "pitch_deck"
    EXECUTIVE_SUMMARY = "executive_summary"
    MEETING_BRIEF = "meeting_brief"


class OutreachRequest(BaseModel):
    """Request to generate outreach materials."""
    investor_id: str
    material_type: OutreachMaterialType
    market_analysis_id: Optional[int] = None
    return_prediction_id: Optional[int] = None
    custom_notes: Optional[str] = None


class OutreachResponse(BaseModel):
    """Outreach material response."""
    material_id: int
    investor_id: str
    material_type: str
    subject_line: Optional[str] = None
    content: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# Report Schemas
class ReportType(str, Enum):
    """Types of reports."""
    MARKET_ANALYSIS = "market"
    INVESTMENT_ANALYSIS = "investment"
    INVESTOR_PIPELINE = "investor"
    COMPREHENSIVE = "comprehensive"


class ReportGenerationRequest(BaseModel):
    """Request to generate a report."""
    report_type: ReportType
    title: str
    market_analysis_id: Optional[int] = None
    return_prediction_id: Optional[int] = None
    investor_ids: Optional[List[str]] = None


class ReportResponse(BaseModel):
    """Report response."""
    report_id: int
    report_type: str
    title: str
    executive_summary: str
    created_at: datetime
    download_url: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


# Dashboard Schemas
class MarketHealthMetrics(BaseModel):
    """Market health metrics for dashboard."""
    wnba_score: float
    nwsl_score: float
    trend: str


class OpportunityMetrics(BaseModel):
    """Investment opportunity metrics."""
    league: str
    opportunity_type: str
    score: float
    estimated_return: float


class InvestorPipelineMetrics(BaseModel):
    """Investor pipeline metrics."""
    total_identified: int
    high_priority: int
    contacted: int
    in_discussion: int


class RecentInsight(BaseModel):
    """Recent insight."""
    title: str
    summary: str
    date: datetime
    priority: str


class DashboardMetrics(BaseModel):
    """Dashboard metrics response."""
    market_health: MarketHealthMetrics
    top_opportunities: List[OpportunityMetrics]
    investor_pipeline: InvestorPipelineMetrics
    recent_insights: List[RecentInsight]


# Generic Response Schemas
class SuccessResponse(BaseModel):
    """Generic success response."""
    status: str = "success"
    message: str
    data: Optional[Dict[str, Any]] = None


class ErrorResponse(BaseModel):
    """Generic error response."""
    status: str = "error"
    message: str
    detail: Optional[str] = None

# Made with Bob
