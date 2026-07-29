"""
Base agent class for all AI agents.
Provides common functionality, OpenAI API integration, retry logic,
and shared JSON parsing used by all subclasses.
"""

import re
import json
import time
import asyncio
from typing import Dict, Any, Optional
from datetime import datetime, timezone
from openai import OpenAI, RateLimitError, APIConnectionError, APITimeoutError
from config.settings import get_settings
from utils.logger import get_logger

logger = get_logger(__name__)


class BaseAgent:
    """Base class for all AI agents."""

    # Maximum retry attempts for transient OpenAI errors
    _MAX_RETRIES = 3
    _RETRY_BASE_DELAY = 2.0  # seconds, doubles each retry

    def __init__(
        self,
        name: str,
        system_message: str,
        description: str = "",
        use_autogen: bool = False  # kept for API compatibility — AutoGen disabled
    ):
        self.name = name
        self.system_message = system_message
        self.description = description
        self.use_autogen = False  # AutoGen always disabled; use OpenAI directly

        settings = get_settings()

        # H01 — Validate API key at construction time, not lazily
        api_key = settings.openai_api_key
        if not api_key:
            raise ValueError(
                f"OPENAI_API_KEY is not set. Agent '{name}' cannot be initialised. "
                "Set the OPENAI_API_KEY environment variable and restart."
            )

        self.openai_client = OpenAI(api_key=api_key)
        self._settings = settings

        logger.info(f"Initialised {name} agent (OpenAI {settings.default_model})")

    # ── H15: Retry logic ──────────────────────────────────────────────────────

    async def generate_with_openai(
        self,
        prompt: str,
        context: Optional[Dict[str, Any]] = None,
        max_tokens: Optional[int] = None
    ) -> str:
        """
        Generate a response using the OpenAI API with automatic retry on
        transient errors (rate limits, connection resets, timeouts).
        """
        messages = [{"role": "system", "content": self.system_message}]
        if context:
            context_str = self._format_context(context)
            messages.append({
                "role": "user",
                "content": f"Context:\n{context_str}\n\nTask:\n{prompt}"
            })
        else:
            messages.append({"role": "user", "content": prompt})

        retryable = (RateLimitError, APIConnectionError, APITimeoutError)
        last_exc: Exception = RuntimeError("No attempts made")

        for attempt in range(self._MAX_RETRIES):
            try:
                response = self.openai_client.chat.completions.create(
                    model=self._settings.default_model,
                    messages=messages,
                    max_tokens=max_tokens or self._settings.max_tokens,
                    temperature=self._settings.model_temperature
                )
                result = response.choices[0].message.content
                logger.info(f"{self.name}: response generated ({len(result)} chars)")
                return result

            except retryable as e:
                last_exc = e
                delay = self._RETRY_BASE_DELAY * (2 ** attempt)
                logger.warning(
                    f"{self.name}: transient OpenAI error on attempt {attempt + 1}"
                    f"/{self._MAX_RETRIES} — retrying in {delay:.1f}s: {e}"
                )
                await asyncio.sleep(delay)

            except Exception:
                # Non-retryable (e.g. invalid request, auth failure) — raise immediately
                raise

        logger.error(f"{self.name}: all {self._MAX_RETRIES} retry attempts failed")
        raise last_exc

    # H14 — use_autogen is always False; this method kept only for compat
    async def generate_with_autogen(self, prompt: str, context: Optional[Dict[str, Any]] = None) -> str:  # noqa: ARG002
        raise ValueError(
            f"AutoGen is disabled for agent '{self.name}'. "
            "Requests are always routed through OpenAI directly."
        )

    async def generate(
        self,
        prompt: str,
        context: Optional[Dict[str, Any]] = None,
        use_autogen: Optional[bool] = None  # ignored — kept for API compatibility
    ) -> str:
        """Generate a response. Always uses OpenAI directly."""
        return await self.generate_with_openai(prompt, context)

    # ── H16: Shared JSON parsing ──────────────────────────────────────────────

    def _extract_json(self, response: str) -> str:
        """
        Robustly extract the outermost JSON object from a model response.

        Handles:
        - ```json … ``` markdown blocks
        - Plain JSON with no markdown wrapper
        - Python-style numeric underscores (1_000_000 → 1000000)
        - Trailing commas before } or ]

        Returns the cleaned JSON string, or raises ValueError if none found.
        """
        # 1. Prefer an explicit ```json … ``` block (outermost if nested)
        md_match = re.search(r'```json\s*([\s\S]*?)\s*```', response)
        if md_match:
            candidate = md_match.group(1).strip()
        else:
            # 2. Find the outermost { … } span
            start = response.find("{")
            end = response.rfind("}") + 1
            if start < 0 or end <= start:
                raise ValueError("No JSON object found in model response")
            candidate = response[start:end]

        # 3. Remove Python-style numeric underscores (1_000_000 → 1000000)
        candidate = re.sub(r'(?<=\d)_(?=\d)', '', candidate)

        # 4. Remove trailing commas before } or ]  (common GPT quirk)
        candidate = re.sub(r',\s*([}\]])', r'\1', candidate)

        return candidate

    def _parse_json_response(self, response: str, fallback: Dict[str, Any]) -> Dict[str, Any]:
        """
        Parse a JSON object from the model response.
        Returns `fallback` (with parse_error key added) on failure —
        never raises, never leaves json_str unbound.
        """
        json_str = ""  # always initialised so the except block can log it safely
        try:
            json_str = self._extract_json(response)
            return json.loads(json_str)
        except (ValueError, json.JSONDecodeError) as e:
            snippet = json_str[:200] if json_str else response[:200]
            logger.error(f"{self.name}: JSON parse failed — {e}")
            logger.error(f"{self.name}: attempted: {snippet!r}")
            result = dict(fallback)
            result["parse_error"] = str(e)
            result["raw_response"] = response
            return result

    # ── Utilities ─────────────────────────────────────────────────────────────

    def _format_context(self, context: Dict[str, Any]) -> str:
        lines = []
        for key, value in context.items():
            value_str = json.dumps(value, indent=2) if isinstance(value, (dict, list)) else str(value)
            lines.append(f"{key}:\n{value_str}")
        return "\n\n".join(lines)

    def validate_response(self, response: str) -> bool:
        return bool(response and response.strip())

    async def process(self, input_data: Dict[str, Any], **kwargs) -> Dict[str, Any]:
        raise NotImplementedError("Subclasses must implement process()")

    @staticmethod
    def _utcnow() -> str:
        """Return current UTC time as ISO string. Uses timezone-aware datetime."""
        return datetime.now(timezone.utc).isoformat()
