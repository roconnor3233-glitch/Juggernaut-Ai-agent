"""
Monitoring and error tracking utilities using Sentry.
"""

import sentry_sdk
from sentry_sdk.integrations.fastapi import FastApiIntegration
from sentry_sdk.integrations.sqlalchemy import SqlalchemyIntegration
from sentry_sdk.integrations.redis import RedisIntegration
from sentry_sdk.integrations.logging import LoggingIntegration
import logging
from typing import Optional

from config.settings import get_settings

settings = get_settings()


def init_sentry(
    dsn: Optional[str] = None,
    environment: Optional[str] = None,
    traces_sample_rate: float = 0.1
) -> None:
    """
    Initialize Sentry for error tracking and performance monitoring.
    
    Args:
        dsn: Sentry DSN (Data Source Name). If None, uses settings.
        environment: Environment name (production, staging, development)
        traces_sample_rate: Percentage of transactions to trace (0.0 to 1.0)
    """
    if not dsn:
        dsn = getattr(settings, 'sentry_dsn', None)
    
    # Check if DSN is None, empty string, or placeholder value
    if not dsn or not dsn.strip() or 'your_sentry_dsn' in dsn.lower() or dsn.strip() == '':
        logging.warning("Sentry DSN not configured. Monitoring disabled.")
        return
    
    if not environment:
        environment = "production" if not settings.debug else "development"
    
    # Configure logging integration
    logging_integration = LoggingIntegration(
        level=logging.INFO,  # Capture info and above as breadcrumbs
        event_level=logging.ERROR  # Send errors as events
    )
    
    sentry_sdk.init(
        dsn=dsn,
        environment=environment,
        traces_sample_rate=traces_sample_rate,
        integrations=[
            FastApiIntegration(),
            SqlalchemyIntegration(),
            RedisIntegration(),
            logging_integration,
        ],
        # Set release version if available
        release=getattr(settings, 'app_version', None),
        # Send default PII (Personally Identifiable Information)
        send_default_pii=False,
        # Attach stack traces to messages
        attach_stacktrace=True,
        # Maximum breadcrumbs
        max_breadcrumbs=50,
        # Before send callback to filter events
        before_send=before_send_filter,
    )
    
    logging.info(f"Sentry initialized for environment: {environment}")


# Keys to scrub wherever they appear (case-insensitive set for O(1) lookup)
_SENSITIVE_KEYS = frozenset({
    "password", "passwd", "token", "access_token", "refresh_token",
    "secret", "api_key", "apikey", "authorization", "x-api-key",
    "cookie", "set-cookie", "credit_card", "ssn",
})


def _scrub_dict(d: dict) -> dict:
    """Recursively redact sensitive keys from a dict."""
    scrubbed = {}
    for k, v in d.items():
        if k.lower() in _SENSITIVE_KEYS:
            scrubbed[k] = "[REDACTED]"
        elif isinstance(v, dict):
            scrubbed[k] = _scrub_dict(v)
        elif isinstance(v, list):
            scrubbed[k] = [_scrub_dict(i) if isinstance(i, dict) else i for i in v]
        else:
            scrubbed[k] = v
    return scrubbed


def before_send_filter(event, hint):
    """
    Filter events before sending to Sentry.
    Scrubs sensitive data from request body, headers, query strings,
    and stack-frame local variables.

    Args:
        event: The event dictionary
        hint: Additional context

    Returns:
        Modified event or None to drop the event
    """
    # Drop 404 errors — no signal value
    if event.get("level") == "error":
        exc_info = hint.get("exc_info")
        if exc_info and len(exc_info) > 1 and "404" in str(exc_info[1]):
            return None

    request = event.get("request", {})

    # Scrub request body
    if "data" in request:
        if isinstance(request["data"], dict):
            request["data"] = _scrub_dict(request["data"])

    # Scrub request headers
    if "headers" in request:
        if isinstance(request["headers"], dict):
            request["headers"] = _scrub_dict(request["headers"])

    # Scrub query string (arrives as a raw string or dict)
    if "query_string" in request:
        qs = request["query_string"]
        if isinstance(qs, dict):
            request["query_string"] = _scrub_dict(qs)

    # Scrub local variables in every stack frame
    exception = event.get("exception", {})
    for exc_value in exception.get("values", []):
        stacktrace = exc_value.get("stacktrace", {})
        for frame in stacktrace.get("frames", []):
            if isinstance(frame.get("vars"), dict):
                frame["vars"] = _scrub_dict(frame["vars"])

    return event


def capture_exception(error: Exception, context: Optional[dict] = None) -> None:
    """
    Manually capture an exception and send to Sentry.
    
    Args:
        error: The exception to capture
        context: Additional context to attach
    """
    if context:
        with sentry_sdk.push_scope() as scope:
            for key, value in context.items():
                scope.set_context(key, value)
            sentry_sdk.capture_exception(error)
    else:
        sentry_sdk.capture_exception(error)


def capture_message(message: str, level: str = "info", context: Optional[dict] = None) -> None:
    """
    Capture a message and send to Sentry.
    
    Args:
        message: The message to capture
        level: Severity level (debug, info, warning, error, fatal)
        context: Additional context to attach
    """
    if context:
        with sentry_sdk.push_scope() as scope:
            for key, value in context.items():
                scope.set_context(key, value)
            sentry_sdk.capture_message(message, level=level)
    else:
        sentry_sdk.capture_message(message, level=level)


def set_user_context(user_id: str, email: Optional[str] = None, username: Optional[str] = None) -> None:
    """
    Set user context for error tracking.
    
    Args:
        user_id: User ID
        email: User email
        username: Username
    """
    sentry_sdk.set_user({
        "id": user_id,
        "email": email,
        "username": username
    })


def set_tag(key: str, value: str) -> None:
    """
    Set a tag for the current scope.
    
    Args:
        key: Tag key
        value: Tag value
    """
    sentry_sdk.set_tag(key, value)


def add_breadcrumb(message: str, category: str = "default", level: str = "info", data: Optional[dict] = None) -> None:
    """
    Add a breadcrumb to the current scope.
    
    Args:
        message: Breadcrumb message
        category: Category (e.g., 'auth', 'query', 'navigation')
        level: Severity level
        data: Additional data
    """
    sentry_sdk.add_breadcrumb(
        message=message,
        category=category,
        level=level,
        data=data or {}
    )


class SentryMiddleware:
    """
    Custom middleware for Sentry integration.
    Adds request context and user information to Sentry events.
    """
    
    def __init__(self, app):
        self.app = app
    
    async def __call__(self, scope, receive, send):
        if scope["type"] == "http":
            # Add request context
            with sentry_sdk.push_scope() as sentry_scope:
                sentry_scope.set_context("request", {
                    "method": scope.get("method"),
                    "path": scope.get("path"),
                    "query_string": scope.get("query_string", b"").decode(),
                })
                
                # Add breadcrumb for request
                add_breadcrumb(
                    message=f"{scope.get('method')} {scope.get('path')}",
                    category="request",
                    level="info"
                )
                
                await self.app(scope, receive, send)
        else:
            await self.app(scope, receive, send)

# Made with Bob
