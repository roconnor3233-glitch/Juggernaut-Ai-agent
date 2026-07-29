"""
Outreach Agent - Generates personalized pitch materials for investors.
"""

from typing import Dict, Any, Optional
import json
from datetime import datetime
from .base_agent import BaseAgent
from config.prompts import OUTREACH_AGENT_PROMPT
from utils.logger import get_logger

logger = get_logger(__name__)


class OutreachAgent(BaseAgent):
    """Agent for generating personalized outreach materials."""
    
    def __init__(self):
        super().__init__(
            name="Communications Specialist",
            system_message=OUTREACH_AGENT_PROMPT,
            description="Creates personalized outreach materials",
            use_autogen=True
        )
    
    async def process(
        self,
        input_data: Dict[str, Any],
        **kwargs
    ) -> Dict[str, Any]:
        """
        Process outreach material generation request.
        
        Args:
            input_data: Contains:
                - investor_profile: Investor information
                - material_type: Type of material (email, pitch_deck, etc.)
                - market_analysis: Optional market analysis data
                - return_prediction: Optional return prediction data
                - custom_notes: Optional custom notes
        
        Returns:
            Generated outreach materials
        """
        investor_profile = input_data.get("investor_profile", {})
        material_type = input_data.get("material_type", "email")
        market_analysis = input_data.get("market_analysis")
        return_prediction = input_data.get("return_prediction")
        custom_notes = input_data.get("custom_notes", "")
        
        logger.info(f"Generating {material_type} for investor: {investor_profile.get('name')}")
        
        # Build generation prompt based on material type
        if material_type == "email":
            prompt = self._build_email_prompt(
                investor_profile, market_analysis, return_prediction, custom_notes
            )
        elif material_type == "pitch_deck":
            prompt = self._build_pitch_deck_prompt(
                investor_profile, market_analysis, return_prediction, custom_notes
            )
        elif material_type == "executive_summary":
            prompt = self._build_executive_summary_prompt(
                investor_profile, market_analysis, return_prediction, custom_notes
            )
        elif material_type == "meeting_brief":
            prompt = self._build_meeting_brief_prompt(
                investor_profile, market_analysis, return_prediction, custom_notes
            )
        else:
            raise ValueError(f"Unknown material type: {material_type}")
        
        # Generate content
        context = {
            "investor_profile": investor_profile,
            "market_analysis": market_analysis,
            "return_prediction": return_prediction,
            "custom_notes": custom_notes
        }
        response = await self.generate(prompt, context=context)
        
        # Parse and structure response
        outreach_material = self._parse_outreach(response, material_type, investor_profile)
        
        logger.info(f"Outreach material generated for {investor_profile.get('name')}")
        return outreach_material
    
    def _build_email_prompt(
        self,
        investor_profile: Dict[str, Any],
        market_analysis: Optional[Dict[str, Any]],
        return_prediction: Optional[Dict[str, Any]],
        custom_notes: str
    ) -> str:
        """Build prompt for email generation."""
        investor_name = investor_profile.get("name", "Investor")
        investor_type = investor_profile.get("type", "")
        investment_history = investor_profile.get("investment_history", [])
        
        prompt_parts = [
            f"Generate a personalized outreach email for {investor_name}, a {investor_type}.",
            "",
            "Investor Background:",
            f"- Type: {investor_type}",
            f"- Previous Investments: {', '.join(investment_history) if investment_history else 'Not specified'}",
            f"- Recommended Approach: {investor_profile.get('recommended_approach', 'Standard approach')}",
            "",
            "Email Requirements:",
            "1. Compelling subject line (under 60 characters)",
            "2. Personalized opening that references their background",
            "3. Clear value proposition with specific data points",
            "4. Key investment highlights (3-4 bullet points)",
            "5. Specific call to action",
            "6. Professional closing",
            "",
            "Tone: Professional, confident, data-driven",
            "Length: 200-300 words",
            "",
        ]
        
        if market_analysis:
            prompt_parts.extend([
                "Market Highlights to Include:",
                f"- Investment Score: {market_analysis.get('investment_score', 'N/A')}/10",
                f"- Recommendation: {market_analysis.get('recommendation', 'N/A')}",
                f"- Key Growth Metrics: Viewership, attendance, sponsorship trends",
                ""
            ])
        
        if return_prediction:
            returns = return_prediction.get("returns", {})
            prompt_parts.extend([
                "Financial Highlights to Include:",
                f"- Projected IRR: {returns.get('irr', 0) * 100:.1f}%",
                f"- 5-Year ROI: {returns.get('roi_5_year', 0):.1f}x",
                ""
            ])
        
        if custom_notes:
            prompt_parts.extend([
                "Additional Notes:",
                custom_notes,
                ""
            ])
        
        prompt_parts.extend([
            "Format your response as JSON:",
            "{",
            '  "subject": "<subject line>",',
            '  "body": "<email body>",',
            '  "key_points": [<list of key points>],',
            '  "call_to_action": "<specific CTA>"',
            "}"
        ])
        
        return "\n".join(prompt_parts)
    
    def _build_pitch_deck_prompt(
        self,
        investor_profile: Dict[str, Any],
        market_analysis: Optional[Dict[str, Any]],
        return_prediction: Optional[Dict[str, Any]],
        custom_notes: str
    ) -> str:
        """Build prompt for pitch deck generation."""
        prompt_parts = [
            f"Generate a pitch deck outline for {investor_profile.get('name')}.",
            "",
            "Create a compelling 10-12 slide pitch deck with:",
            "",
            "1. Cover Slide",
            "   - Title: Investment Opportunity in Women's Professional Sports",
            "   - Subtitle with league focus",
            "",
            "2. Executive Summary",
            "   - Investment thesis in 3-4 bullet points",
            "   - Key opportunity highlights",
            "",
            "3. Market Opportunity",
            "   - Market size and growth",
            "   - Key trends driving growth",
            "",
            "4. Viewership & Engagement",
            "   - Viewership trends and projections",
            "   - Fan engagement metrics",
            "",
            "5. Revenue Streams",
            "   - Current revenue breakdown",
            "   - Growth opportunities",
            "",
            "6. Media Rights",
            "   - Current deals",
            "   - Projected next deal value",
            "",
            "7. Financial Projections",
            "   - 5-year revenue forecast",
            "   - Valuation trajectory",
            "",
            "8. Return Analysis",
            "   - ROI and IRR projections",
            "   - Scenario analysis",
            "",
            "9. Investment Structure",
            "   - Proposed terms",
            "   - Use of proceeds",
            "",
            "10. Why This Investor",
            f"    - Alignment with {investor_profile.get('name')}'s portfolio",
            "    - Strategic fit",
            "",
            "11. Risk Mitigation",
            "    - Key risks and mitigation strategies",
            "",
            "12. Next Steps",
            "    - Timeline",
            "    - Call to action",
            "",
            "For each slide, provide:",
            "- Slide title",
            "- Key talking points (3-5 bullets)",
            "- Suggested visuals/charts",
            "",
            "Format as JSON with slide-by-slide breakdown."
        ]
        
        return "\n".join(prompt_parts)
    
    def _build_executive_summary_prompt(
        self,
        investor_profile: Dict[str, Any],
        market_analysis: Optional[Dict[str, Any]],
        return_prediction: Optional[Dict[str, Any]],
        custom_notes: str
    ) -> str:
        """Build prompt for executive summary generation."""
        prompt_parts = [
            f"Generate a 1-page executive summary for {investor_profile.get('name')}.",
            "",
            "Structure:",
            "",
            "1. Investment Opportunity (2-3 sentences)",
            "   - What is the opportunity",
            "   - Why now",
            "",
            "2. Market Dynamics (3-4 bullet points)",
            "   - Key market trends",
            "   - Growth drivers",
            "",
            "3. Financial Highlights (3-4 bullet points)",
            "   - Revenue projections",
            "   - Return expectations",
            "",
            "4. Strategic Rationale (2-3 bullet points)",
            f"   - Why this fits {investor_profile.get('name')}'s portfolio",
            "   - Unique value proposition",
            "",
            "5. Investment Terms (2-3 bullet points)",
            "   - Proposed structure",
            "   - Timeline",
            "",
            "6. Next Steps (1-2 sentences)",
            "   - Immediate action items",
            "",
            "Tone: Executive-level, concise, data-driven",
            "Length: 400-500 words",
            "",
            "Format as structured text with clear sections."
        ]
        
        return "\n".join(prompt_parts)
    
    def _build_meeting_brief_prompt(
        self,
        investor_profile: Dict[str, Any],
        market_analysis: Optional[Dict[str, Any]],
        return_prediction: Optional[Dict[str, Any]],
        custom_notes: str
    ) -> str:
        """Build prompt for meeting brief generation."""
        prompt_parts = [
            f"Generate a meeting brief for discussion with {investor_profile.get('name')}.",
            "",
            "Include:",
            "",
            "1. Meeting Objectives",
            "   - Primary goals",
            "   - Desired outcomes",
            "",
            "2. Investor Background",
            "   - Key facts about the investor",
            "   - Previous relevant investments",
            "   - Investment thesis",
            "",
            "3. Key Discussion Points",
            "   - Market opportunity",
            "   - Financial projections",
            "   - Strategic fit",
            "",
            "4. Anticipated Questions & Answers",
            "   - 5-7 likely questions",
            "   - Prepared responses",
            "",
            "5. Value Propositions to Emphasize",
            "   - Tailored to this investor",
            "",
            "6. Potential Objections & Responses",
            "   - Common concerns",
            "   - How to address them",
            "",
            "7. Meeting Flow",
            "   - Suggested agenda (30-45 min meeting)",
            "",
            "8. Follow-up Actions",
            "   - Materials to send",
            "   - Next steps",
            "",
            "Format as structured document with clear sections."
        ]
        
        return "\n".join(prompt_parts)
    
    def _parse_outreach(self, response: str, material_type: str, investor_profile: Dict[str, Any]) -> Dict[str, Any]:
        """Parse agent response into structured format using shared JSON extractor."""
        fallback_content: Dict[str, Any] = {"text": response}
        content_data = self._parse_json_response(response, fallback_content)
        return {
            "material_type": material_type,
            "investor_id": investor_profile.get("investor_id"),
            "investor_name": investor_profile.get("name"),
            "content": content_data,
            "raw_response": response,
            "generated_at": self._utcnow()
        }
    
    async def generate_email(
        self,
        investor_profile: Dict[str, Any],
        market_analysis: Optional[Dict[str, Any]] = None,
        return_prediction: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Convenience method for generating email."""
        return await self.process({
            "investor_profile": investor_profile,
            "material_type": "email",
            "market_analysis": market_analysis,
            "return_prediction": return_prediction
        })
    
    async def generate_pitch_deck(
        self,
        investor_profile: Dict[str, Any],
        market_analysis: Optional[Dict[str, Any]] = None,
        return_prediction: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Convenience method for generating pitch deck."""
        return await self.process({
            "investor_profile": investor_profile,
            "material_type": "pitch_deck",
            "market_analysis": market_analysis,
            "return_prediction": return_prediction
        })
    
    def validate_response(self, response: str) -> bool:
        """Validate outreach material response."""
        if not super().validate_response(response):
            return False
        
        # Check for key outreach terms
        required_terms = ["investment", "opportunity"]
        return any(term.lower() in response.lower() for term in required_terms)

# Made with Bob
