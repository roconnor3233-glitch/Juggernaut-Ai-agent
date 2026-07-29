"""
Database models for the application.
"""

from sqlalchemy import Column, Integer, String, Float, DateTime, JSON, Text, Boolean, ForeignKey
from sqlalchemy.orm import declarative_base, relationship
from datetime import datetime

Base = declarative_base()


class MarketAnalysis(Base):
    """Market analysis results."""
    __tablename__ = "market_analyses"
    
    id = Column(Integer, primary_key=True, index=True)
    league = Column(String(50), nullable=False, index=True)
    analysis_date = Column(DateTime, default=datetime.utcnow, nullable=False)
    timeframe = Column(String(20), nullable=False)
    
    # Viewership metrics
    viewership_current = Column(Integer)
    viewership_yoy_growth = Column(Float)
    viewership_trend = Column(String(20))
    viewership_forecast = Column(Integer)
    
    # Attendance metrics
    attendance_avg = Column(Integer)
    attendance_yoy_growth = Column(Float)
    attendance_capacity_utilization = Column(Float)
    
    # Financial metrics
    sponsorship_revenue = Column(Float)
    sponsorship_yoy_growth = Column(Float)
    media_rights_value = Column(Float)
    media_rights_expiration = Column(String(10))
    media_rights_projected = Column(Float)
    
    # Sentiment
    sentiment_score = Column(Float)
    trending_topics = Column(JSON)
    
    # Analysis results
    investment_score = Column(Float)
    recommendation = Column(String(50))
    full_analysis = Column(JSON)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class ReturnPrediction(Base):
    """Financial return predictions."""
    __tablename__ = "return_predictions"
    
    id = Column(Integer, primary_key=True, index=True)
    market_analysis_id = Column(Integer, ForeignKey("market_analyses.id"))
    
    # Investment scenario
    initial_investment = Column(Float, nullable=False)
    ownership_stake = Column(Float, nullable=False)
    investment_date = Column(String(20), nullable=False)
    
    # Revenue forecast (stored as JSON for multiple years)
    revenue_forecast = Column(JSON)
    valuation_forecast = Column(JSON)
    
    # Return metrics
    roi_5_year = Column(Float)
    irr = Column(Float)
    moic = Column(Float)  # Multiple on Invested Capital
    
    # Scenarios
    best_case_irr = Column(Float)
    best_case_roi = Column(Float)
    base_case_irr = Column(Float)
    base_case_roi = Column(Float)
    worst_case_irr = Column(Float)
    worst_case_roi = Column(Float)
    
    # Risk factors
    risk_factors = Column(JSON)
    
    # Full prediction data
    full_prediction = Column(JSON)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationship
    market_analysis = relationship("MarketAnalysis", backref="return_predictions")


class Investor(Base):
    """Investor profiles."""
    __tablename__ = "investors"
    
    id = Column(Integer, primary_key=True, index=True)
    external_id = Column(String(100), unique=True, index=True)
    
    # Basic info
    name = Column(String(200), nullable=False, index=True)
    investor_type = Column(String(50), nullable=False)  # PE, Family Office, etc.
    
    # Scoring
    overall_score = Column(Float, index=True)
    sports_history_score = Column(Float)
    womens_sports_score = Column(Float)
    capacity_score = Column(Float)
    geographic_score = Column(Float)
    network_score = Column(Float)
    
    # Investment profile
    aum = Column(Float)  # Assets Under Management
    typical_check_size = Column(Float)
    investment_history = Column(JSON)
    
    # Contact information
    primary_contact_name = Column(String(200))
    primary_contact_title = Column(String(100))
    primary_contact_email = Column(String(200))
    primary_contact_linkedin = Column(String(300))
    company_website = Column(String(300))
    
    # Analysis
    fit_analysis = Column(JSON)
    recommended_approach = Column(Text)
    
    # Metadata
    data_source = Column(String(100))
    last_updated = Column(DateTime, default=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Status
    is_active = Column(Boolean, default=True)
    contacted = Column(Boolean, default=False)
    contact_date = Column(DateTime, nullable=True)


class OutreachMaterial(Base):
    """Generated outreach materials."""
    __tablename__ = "outreach_materials"
    
    id = Column(Integer, primary_key=True, index=True)
    investor_id = Column(Integer, ForeignKey("investors.id"), nullable=False)
    
    # Material type
    material_type = Column(String(50), nullable=False)  # email, pitch_deck, report, etc.
    
    # Content
    subject_line = Column(String(300))
    content = Column(Text)
    structured_content = Column(JSON)
    
    # Status
    status = Column(String(50), default="draft")  # draft, sent, opened, responded
    sent_date = Column(DateTime, nullable=True)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationship
    investor = relationship("Investor", backref="outreach_materials")


class Report(Base):
    """Generated comprehensive reports."""
    __tablename__ = "reports"
    
    id = Column(Integer, primary_key=True, index=True)
    report_type = Column(String(50), nullable=False)  # market, investment, investor
    title = Column(String(300), nullable=False)
    
    # Associated records
    market_analysis_id = Column(Integer, ForeignKey("market_analyses.id"), nullable=True)
    return_prediction_id = Column(Integer, ForeignKey("return_predictions.id"), nullable=True)
    
    # Content
    executive_summary = Column(Text)
    full_content = Column(JSON)
    
    # Metadata
    generated_by = Column(String(100))
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    market_analysis = relationship("MarketAnalysis", backref="reports")
    return_prediction = relationship("ReturnPrediction", backref="reports")


class DataSource(Base):
    """Track data sources and their freshness."""
    __tablename__ = "data_sources"
    
    id = Column(Integer, primary_key=True, index=True)
    source_name = Column(String(100), nullable=False, unique=True)
    source_type = Column(String(50), nullable=False)  # api, scraper, manual
    
    # Status
    is_active = Column(Boolean, default=True)
    last_successful_fetch = Column(DateTime, nullable=True)
    last_error = Column(Text, nullable=True)
    last_error_date = Column(DateTime, nullable=True)
    
    # Metadata
    fetch_frequency = Column(String(50))  # daily, weekly, monthly
    data_points_collected = Column(Integer, default=0)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

# Made with Bob
