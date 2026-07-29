"""
Market Analysis Agent - Analyzes sports market trends and generates investment reports.
"""

from typing import Dict, Any, Optional
from .base_agent import BaseAgent
from config.prompts import MARKET_ANALYSIS_PROMPT
from utils.logger import get_logger
from collectors.sports_data_collector import SportsDataCollector
from collectors.trends_collector import TrendsCollector

logger = get_logger(__name__)


class MarketAnalysisAgent(BaseAgent):
    """Agent for analyzing WNBA/NWSL market trends with real-world data."""
    
    def __init__(self):
        super().__init__(
            name="Market Analyst",
            system_message=MARKET_ANALYSIS_PROMPT,
            description="Analyzes sports market trends, viewership, attendance, and sponsorship data",
            use_autogen=True
        )
        # Initialize data collectors
        self.sports_collector = SportsDataCollector()
        self.trends_collector = TrendsCollector()
        logger.info("Market Analysis Agent initialized with real data collectors")
    
    async def process(
        self,
        input_data: Dict[str, Any],
        **kwargs
    ) -> Dict[str, Any]:
        """
        Process market analysis request with real-world data.
        
        Args:
            input_data: Contains:
                - league: "WNBA" or "NWSL"
                - timeframe: "1Y", "3Y", "5Y", "10Y"
                - market_data: Dict with historical data (optional, will collect if not provided)
                - metrics: Optional list of specific metrics to analyze
                - use_real_data: Boolean to enable real data collection (default: True)
        
        Returns:
            Market analysis results
        """
        league = input_data.get("league")
        timeframe = input_data.get("timeframe", "5Y")
        market_data = input_data.get("market_data", {})
        metrics = input_data.get("metrics", [])
        use_real_data = input_data.get("use_real_data", True)
        
        logger.info(f"Analyzing {league} market for {timeframe} timeframe")
        
        # Collect real-world data if enabled and not provided
        if use_real_data and not market_data:
            logger.info(f"Collecting real-world data for {league}")
            market_data = await self._collect_market_data(league)
        
        # Build analysis prompt with real data
        prompt = self._build_analysis_prompt(league, timeframe, market_data, metrics)
        
        # Generate analysis
        response = await self.generate(prompt, context=market_data)
        
        # Parse and structure response
        analysis = self._parse_analysis(response, league)
        
        # Add data source information
        analysis["data_source"] = market_data.get("source", "ai_generated")
        analysis["collection_date"] = market_data.get("collection_date", self._utcnow())
        
        logger.info(f"Market analysis complete for {league}")
        return analysis
    
    async def _collect_market_data(self, league: str) -> Dict[str, Any]:
        """
        Collect real-world market data for the specified league.
        
        Args:
            league: "WNBA" or "NWSL"
            
        Returns:
            Dictionary with collected market data
        """
        try:
            # Collect sports data (viewership, attendance, etc.)
            sports_data = await self.sports_collector.collect(league)
            
            # Collect sentiment data from Google Trends
            sentiment_data = await self.trends_collector.get_league_sentiment(league)
            
            # Combine data sources
            market_data = {
                "league": league,
                "source": "real_world_data",
                "collection_date": self._utcnow(),
                "sports_metrics": sports_data,
                "sentiment_metrics": sentiment_data,
                "viewership": sports_data.get("viewership", {}),
                "attendance": sports_data.get("attendance", {}),
                "sponsorships": sports_data.get("sponsorships", []),
                "social_metrics": sports_data.get("social_metrics", {}),
                "trend_data": sentiment_data.get("interest_data", {}),
                "sentiment_score": sentiment_data.get("sentiment_score", 0.5),
                "growth_rate": sentiment_data.get("growth_rate", 0.0)
            }
            
            logger.info(f"Successfully collected real-world data for {league}")
            return market_data
            
        except Exception as e:
            logger.error(f"Failed to collect real-world data: {str(e)}")
            logger.warning("Falling back to AI-generated estimates")
            return {
                "league": league,
                "source": "fallback",
                "collection_date": self._utcnow(),
                "error": str(e)
            }
    
    def _build_analysis_prompt(
        self,
        league: str,
        timeframe: str,
        market_data: Dict[str, Any],
        metrics: list
    ) -> str:
        """Build detailed analysis prompt."""
        prompt_parts = [
            f"Analyze the {league} market for the past {timeframe}.",
            "",
            "Provide a comprehensive investment analysis covering:"
        ]
        
        if not metrics or "viewership" in metrics:
            prompt_parts.append("1. Viewership trends and growth patterns")
        
        if not metrics or "attendance" in metrics:
            prompt_parts.append("2. Attendance data and capacity utilization")
        
        if not metrics or "sponsorship" in metrics:
            prompt_parts.append("3. Sponsorship revenue and brand partnerships")
        
        if not metrics or "media_rights" in metrics:
            prompt_parts.append("4. Media rights deals and trajectory")
        
        if not metrics or "sentiment" in metrics:
            prompt_parts.append("5. Social sentiment and fan engagement")
        
        prompt_parts.extend([
            "",
            "For each metric, provide:",
            "- Current state with specific numbers",
            "- Year-over-year growth rates",
            "- Trend direction (increasing/stable/decreasing)",
            "- Future projections",
            "",
            "Conclude with:",
            "- Overall investment score (0-10)",
            "- Investment recommendation (Strong Buy/Buy/Hold/Sell)",
            "- Key opportunities and risks",
            "",
            "Format your response as a structured JSON object with the following schema:",
            "{",
            '  "viewership": {',
            '    "current": <number>,',
            '    "yoy_growth": <percentage>,',
            '    "trend": "<increasing|stable|decreasing>",',
            '    "forecast_2027": <number>',
            "  },",
            '  "attendance": {',
            '    "avg_per_game": <number>,',
            '    "yoy_growth": <percentage>,',
            '    "capacity_utilization": <decimal>',
            "  },",
            '  "sponsorship": {',
            '    "total_revenue": <number>,',
            '    "yoy_growth": <percentage>,',
            '    "major_sponsors": [<list of sponsors>]',
            "  },",
            '  "media_rights": {',
            '    "current_deal_value": <number>,',
            '    "expiration": "<year>",',
            '    "projected_next_deal": <number>',
            "  },",
            '  "sentiment": {',
            '    "score": <0-1>,',
            '    "trending_topics": [<list of topics>]',
            "  },",
            '  "investment_score": <0-10>,',
            '  "recommendation": "<Strong Buy|Buy|Hold|Sell>",',
            '  "key_opportunities": [<list>],',
            '  "key_risks": [<list>]',
            "}"
        ])
        
        return "\n".join(prompt_parts)
    
    def _parse_analysis(self, response: str, league: str) -> Dict[str, Any]:
        """Parse agent response into structured format using shared JSON extractor."""
        fallback = self._fallback_parse(response)
        analysis_data = self._parse_json_response(response, fallback)
        analysis_data["league"] = league
        analysis_data["analysis_date"] = self._utcnow()
        if "raw_response" not in analysis_data:
            analysis_data["raw_response"] = response
        return analysis_data
    
    def _fallback_parse(self, response: str) -> Dict[str, Any]:
        """Default structure used when JSON extraction fails."""
        return {
            "viewership": {"current": 0, "yoy_growth": 0.0, "trend": "unknown", "forecast_2027": 0},
            "attendance": {"avg_per_game": 0, "yoy_growth": 0.0, "capacity_utilization": 0.0},
            "sponsorship": {"total_revenue": 0.0, "yoy_growth": 0.0, "major_sponsors": []},
            "media_rights": {"current_deal_value": 0.0, "expiration": "Unknown", "projected_next_deal": 0.0},
            "sentiment": {"score": 0.5, "trending_topics": []},
            "investment_score": 5.0,
            "recommendation": "Hold",
            "key_opportunities": [],
            "key_risks": [],
            "analysis_text": response
        }
