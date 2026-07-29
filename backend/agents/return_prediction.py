"""
Return Prediction Agent - Generates financial forecasts and ROI projections.
"""

from typing import Dict, Any, Optional
import json
from datetime import datetime
from .base_agent import BaseAgent
from config.prompts import RETURN_PREDICTION_PROMPT
from utils.logger import get_logger

logger = get_logger(__name__)


class ReturnPredictionAgent(BaseAgent):
    """Agent for predicting investment returns and financial forecasts."""
    
    def __init__(self):
        super().__init__(
            name="Financial Analyst",
            system_message=RETURN_PREDICTION_PROMPT,
            description="Creates financial models, forecasts, and return projections",
            use_autogen=True
        )
    
    async def process(
        self,
        input_data: Dict[str, Any],
        **kwargs
    ) -> Dict[str, Any]:
        """
        Process return prediction request.
        
        Args:
            input_data: Contains:
                - league: "WNBA" or "NWSL"
                - investment_scenario: Dict with investment parameters
                - market_analysis: Optional market analysis results
                - financial_data: Optional historical financial data
        
        Returns:
            Return prediction results
        """
        league = input_data.get("league")
        investment_scenario = input_data.get("investment_scenario", {})
        market_analysis = input_data.get("market_analysis")
        financial_data = input_data.get("financial_data", {})
        
        logger.info(f"Predicting returns for {league} investment")
        
        # Build prediction prompt
        prompt = self._build_prediction_prompt(
            league,
            investment_scenario,
            market_analysis,
            financial_data
        )
        
        # Generate prediction
        context = {
            "investment_scenario": investment_scenario,
            "market_analysis": market_analysis,
            "financial_data": financial_data
        }
        response = await self.generate(prompt, context=context)
        
        # Parse and structure response
        prediction = self._parse_prediction(response, investment_scenario)
        
        logger.info(f"Return prediction complete for {league}")
        return prediction
    
    def _build_prediction_prompt(
        self,
        league: str,
        investment_scenario: Dict[str, Any],
        market_analysis: Optional[Dict[str, Any]],
        financial_data: Dict[str, Any]
    ) -> str:
        """Build detailed prediction prompt."""
        initial_investment = investment_scenario.get("initial_investment", 0)
        ownership_stake = investment_scenario.get("ownership_stake", 0)
        investment_date = investment_scenario.get("investment_date", "2026-Q3")
        
        prompt_parts = [
            f"Generate a comprehensive financial forecast and return prediction for a {league} investment.",
            "",
            "Investment Scenario:",
            f"- Initial Investment: ${initial_investment:,.0f}",
            f"- Ownership Stake: {ownership_stake:.1%}",
            f"- Investment Date: {investment_date}",
            "",
            "Provide detailed analysis including:",
            "",
            "1. Revenue Forecast (5-year horizon):",
            "   - Year-by-year revenue projections",
            "   - Revenue growth assumptions and drivers",
            "   - Revenue breakdown by source (tickets, media, sponsorship, merchandise)",
            "",
            "2. Valuation Forecast:",
            "   - Enterprise value projections for each year",
            "   - Valuation methodology (DCF, comparables, revenue multiples)",
            "   - Key valuation assumptions",
            "",
            "3. Return Metrics:",
            "   - 5-year ROI (Return on Investment)",
            "   - IRR (Internal Rate of Return)",
            "   - MOIC (Multiple on Invested Capital)",
            "   - Payback period",
            "",
            "4. Scenario Analysis:",
            "   - Best case scenario (optimistic assumptions)",
            "   - Base case scenario (realistic assumptions)",
            "   - Worst case scenario (conservative assumptions)",
            "   - Probability-weighted expected returns",
            "",
            "5. Risk Assessment:",
            "   - Key risk factors and their impact",
            "   - Sensitivity analysis on key assumptions",
            "   - Mitigation strategies",
            "",
            "Format your response as a structured JSON object with the following schema:",
            "{",
            '  "investment_scenario": {',
            '    "initial_investment": <number>,',
            '    "ownership_stake": <decimal>,',
            '    "investment_date": "<string>"',
            "  },",
            '  "revenue_forecast": {',
            '    "2027": <number>,',
            '    "2028": <number>,',
            '    "2029": <number>,',
            '    "2030": <number>,',
            '    "2031": <number>',
            "  },",
            '  "valuation_forecast": {',
            '    "2027": <number>,',
            '    "2028": <number>,',
            '    "2029": <number>,',
            '    "2030": <number>,',
            '    "2031": <number>',
            "  },",
            '  "returns": {',
            '    "roi_5_year": <decimal>,',
            '    "irr": <decimal>,',
            '    "moic": <decimal>,',
            '    "payback_period_years": <number>',
            "  },",
            '  "scenarios": {',
            '    "best_case": {"irr": <decimal>, "roi": <decimal>},',
            '    "base_case": {"irr": <decimal>, "roi": <decimal>},',
            '    "worst_case": {"irr": <decimal>, "roi": <decimal>}',
            "  },",
            '  "risk_factors": [<list of risk factor strings>]',
            "}"
        ]
        
        return "\n".join(prompt_parts)
    
    def _parse_prediction(self, response: str, investment_scenario: Dict[str, Any]) -> Dict[str, Any]:
        """Parse agent response into structured format using shared JSON extractor."""
        fallback = self._fallback_parse(response, investment_scenario)
        prediction_data = self._parse_json_response(response, fallback)
        prediction_data["generated_at"] = self._utcnow()
        if "raw_response" not in prediction_data:
            prediction_data["raw_response"] = response
        return prediction_data
    
    def _fallback_parse(
        self,
        response: str,
        investment_scenario: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Fallback parser when JSON extraction fails."""
        return {
            "investment_scenario": investment_scenario,
            "revenue_forecast": {
                "2027": 0,
                "2028": 0,
                "2029": 0,
                "2030": 0,
                "2031": 0
            },
            "valuation_forecast": {
                "2027": 0,
                "2028": 0,
                "2029": 0,
                "2030": 0,
                "2031": 0
            },
            "returns": {
                "roi_5_year": 0.0,
                "irr": 0.0,
                "moic": 1.0,
                "payback_period_years": 0
            },
            "scenarios": {
                "best_case": {"irr": 0.0, "roi": 0.0},
                "base_case": {"irr": 0.0, "roi": 0.0},
                "worst_case": {"irr": 0.0, "roi": 0.0}
            },
            "risk_factors": [],
            "key_assumptions": [],
            "investment_thesis": "",
            "analysis_text": response
        }
    
    async def predict_returns(
        self,
        league: str,
        initial_investment: float,
        ownership_stake: float,
        investment_date: str = "2026-Q3",
        market_analysis: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Convenience method for predicting returns.
        
        Args:
            league: "WNBA" or "NWSL"
            initial_investment: Investment amount in dollars
            ownership_stake: Ownership percentage (0-1)
            investment_date: Date of investment
            market_analysis: Optional market analysis results
        
        Returns:
            Return prediction results
        """
        investment_scenario = {
            "initial_investment": initial_investment,
            "ownership_stake": ownership_stake,
            "investment_date": investment_date
        }
        
        return await self.process({
            "league": league,
            "investment_scenario": investment_scenario,
            "market_analysis": market_analysis
        })
    
    def validate_response(self, response: str) -> bool:
        """Validate return prediction response."""
        if not super().validate_response(response):
            return False
        
        # Check for key financial terms
        required_terms = ["revenue", "valuation", "roi", "irr"]
        return any(term.lower() in response.lower() for term in required_terms)

# Made with Bob
