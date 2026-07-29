"""Configuration package."""

from .settings import get_settings, Settings
from .prompts import (
    MARKET_ANALYSIS_PROMPT,
    RETURN_PREDICTION_PROMPT,
    INVESTOR_DISCOVERY_PROMPT,
    OUTREACH_AGENT_PROMPT,
    ORCHESTRATOR_PROMPT,
    AGENT_ROLES
)

__all__ = [
    "get_settings",
    "Settings",
    "MARKET_ANALYSIS_PROMPT",
    "RETURN_PREDICTION_PROMPT",
    "INVESTOR_DISCOVERY_PROMPT",
    "OUTREACH_AGENT_PROMPT",
    "ORCHESTRATOR_PROMPT",
    "AGENT_ROLES",
]

# Made with Bob
