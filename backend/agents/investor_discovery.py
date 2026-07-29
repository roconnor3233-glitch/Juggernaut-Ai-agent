"""
Investor Discovery Agent - Identifies and scores potential investors with real data.
"""

from typing import Dict, Any, Optional, List
from .base_agent import BaseAgent
from config.prompts import INVESTOR_DISCOVERY_PROMPT
from utils.logger import get_logger
from collectors.investor_collector import InvestorCollector

logger = get_logger(__name__)


class InvestorDiscoveryAgent(BaseAgent):
    """Agent for discovering and scoring potential investors with real-world data."""
    
    def __init__(self):
        super().__init__(
            name="Investor Scout",
            system_message=INVESTOR_DISCOVERY_PROMPT,
            description="Identifies and qualifies potential investors",
            use_autogen=True
        )
        # Initialize investor data collector
        self.investor_collector = InvestorCollector()
        logger.info("Investor Discovery Agent initialized with real data collector")
    
    async def process(
        self,
        input_data: Dict[str, Any],
        **kwargs
    ) -> Dict[str, Any]:
        """
        Process investor discovery request with real-world data.
        
        Args:
            input_data: Contains:
                - criteria: Dict with search criteria
                - investor_data: Optional list of investor profiles to score
                - limit: Maximum number of investors to return
                - use_real_data: Boolean to enable real data collection (default: True)
        
        Returns:
            Investor discovery results
        """
        criteria = input_data.get("criteria", {})
        investor_data = input_data.get("investor_data", [])
        limit = input_data.get("limit", 50)
        use_real_data = input_data.get("use_real_data", True)
        
        logger.info(f"Discovering investors with criteria: {criteria}")
        
        # Collect real investor data if enabled and not provided
        if use_real_data and not investor_data:
            logger.info("Collecting real-world investor data")
            investor_data = await self.investor_collector.collect(criteria)
            logger.info(f"Found {len(investor_data)} real investors matching criteria")
        
        # Build discovery prompt
        prompt = self._build_discovery_prompt(criteria, investor_data, limit)
        
        # Generate discovery results
        context = {
            "criteria": criteria,
            "investor_data": investor_data
        }
        response = await self.generate(prompt, context=context)
        
        # Parse and structure response
        discovery_results = self._parse_discovery(response, criteria)
        
        logger.info(f"Discovered {len(discovery_results.get('investors', []))} investors")
        return discovery_results
    
    def _build_discovery_prompt(
        self,
        criteria: Dict[str, Any],
        investor_data: List[Dict[str, Any]],
        limit: int
    ) -> str:
        """Build detailed discovery prompt."""
        prompt_parts = [
            "Identify and score potential investors for women's professional sports leagues (WNBA/NWSL).",
            "",
            "Search Criteria:"
        ]
        
        # Add criteria details
        if criteria.get("investor_types"):
            types = ", ".join(criteria["investor_types"])
            prompt_parts.append(f"- Investor Types: {types}")
        
        if criteria.get("min_aum"):
            prompt_parts.append(f"- Minimum AUM: ${criteria['min_aum']:,.0f}")
        
        if criteria.get("sports_focus"):
            prompt_parts.append("- Must have sports investment focus")
        
        if criteria.get("womens_sports_focus"):
            prompt_parts.append("- Preference for women's sports focus")
        
        if criteria.get("geographic_regions"):
            regions = ", ".join(criteria["geographic_regions"])
            prompt_parts.append(f"- Geographic Regions: {regions}")
        
        if criteria.get("min_score"):
            prompt_parts.append(f"- Minimum Fit Score: {criteria['min_score']}/100")
        
        prompt_parts.extend([
            "",
            "For each investor, provide:",
            "",
            "1. Overall Fit Score (0-100) based on:",
            "   - Sports Investment History (40%): Previous sports investments",
            "   - Women's Sports Focus (30%): Interest in women's sports/gender equity",
            "   - Investment Capacity (15%): AUM and typical check size",
            "   - Geographic Alignment (10%): Location and market focus",
            "   - Network Strength (5%): Connections in sports industry",
            "",
            "2. Detailed Profile:",
            "   - Name and type",
            "   - Investment history (especially sports-related)",
            "   - Evidence of women's sports interest",
            "   - AUM and typical investment size",
            "   - Key decision makers and contact information",
            "",
            "3. Strategic Fit Analysis:",
            "   - Why this investor is a good match",
            "   - Specific investment thesis alignment",
            "   - Potential objections and how to address them",
            "",
            "4. Recommended Approach:",
            "   - Best messaging strategy",
            "   - Key value propositions to emphasize",
            "   - Optimal timing and channel for outreach",
            "",
            f"Return the top {limit} investors ranked by fit score.",
            "",
            "Format your response as a structured JSON object with the following schema:",
            "{",
            '  "total_found": <number>,',
            '  "investors": [',
            "    {",
            '      "investor_id": "<unique_id>",',
            '      "name": "<string>",',
            '      "type": "<Private Equity|Family Office|Sports Fund|etc>",',
            '      "score": <0-100>,',
            '      "fit_analysis": {',
            '        "sports_history": {',
            '          "score": <0-100>,',
            '          "investments": [<list of investments>],',
            '          "evidence": "<string>"',
            "        },",
            '        "womens_sports_focus": {',
            '          "score": <0-100>,',
            '          "evidence": "<string>"',
            "        },",
            '        "capacity": {',
            '          "score": <0-100>,',
            '          "aum": <number>,',
            '          "typical_check_size": <number>',
            "        },",
            '        "geographic": {',
            '          "score": <0-100>,',
            '          "location": "<string>"',
            "        },",
            '        "network": {',
            '          "score": <0-100>,',
            '          "connections": "<string>"',
            "        }",
            "      },",
            '      "contact_info": {',
            '        "primary_contact": "<name>",',
            '        "title": "<string>",',
            '        "email": "<email>",',
            '        "linkedin": "<url>",',
            '        "website": "<url>"',
            "      },",
            '      "recommended_approach": "<string>",',
            '      "key_value_props": [<list of strings>],',
            '      "potential_objections": [<list of strings>]',
            "    }",
            "  ]",
            "}"
        ])
        
        return "\n".join(prompt_parts)
    
    def _parse_discovery(
        self,
        response: str,
        criteria: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Parse agent response into structured format using shared JSON extractor."""
        fallback = {"total_found": 0, "investors": [], "analysis_text": response}
        discovery_data = self._parse_json_response(response, fallback)
        discovery_data["search_criteria"] = criteria
        discovery_data["discovered_at"] = self._utcnow()
        if "raw_response" not in discovery_data:
            discovery_data["raw_response"] = response
        return discovery_data
    
    async def discover_investors(
        self,
        investor_types: Optional[List[str]] = None,
        min_aum: Optional[float] = None,
        sports_focus: bool = True,
        womens_sports_focus: bool = False,
        limit: int = 50
    ) -> Dict[str, Any]:
        """
        Convenience method for discovering investors.
        
        Args:
            investor_types: List of investor types to search for
            min_aum: Minimum assets under management
            sports_focus: Require sports investment focus
            womens_sports_focus: Prefer women's sports focus
            limit: Maximum number of investors to return
        
        Returns:
            Investor discovery results
        """
        criteria = {
            "investor_types": investor_types,
            "min_aum": min_aum,
            "sports_focus": sports_focus,
            "womens_sports_focus": womens_sports_focus
        }
        
        # Remove None values
        criteria = {k: v for k, v in criteria.items() if v is not None}
        
        return await self.process({
            "criteria": criteria,
            "limit": limit
        })
    
    async def score_investor(
        self,
        investor_profile: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Score a single investor profile.
        
        Args:
            investor_profile: Investor data to score
        
        Returns:
            Scored investor profile
        """
        prompt = f"""
        Score this investor profile for fit with WNBA/NWSL investment opportunities.
        
        Investor Profile:
        {json.dumps(investor_profile, indent=2)}
        
        Provide a detailed scoring breakdown and recommendation.
        """
        
        response = await self.generate(prompt, context={"investor": investor_profile})
        
        # Parse scoring result
        return self._parse_discovery(response, {})
    
    def validate_response(self, response: str) -> bool:
        """Validate investor discovery response."""
        if not super().validate_response(response):
            return False
        
        # Check for key terms
        required_terms = ["investor", "score", "fit", "investment"]
        return any(term.lower() in response.lower() for term in required_terms)

# Made with Bob
