import logging
import re
import time
from collections import defaultdict, deque
from typing import Deque, Dict
from fastapi import HTTPException, Request, status

logger = logging.getLogger("smartservice.security")

# Patterns that commonly indicate prompt injection attempts
PROMPT_INJECTION_PATTERNS = [
    r"(?i)ignore\s+(all\s+)?(previous|prior|above)\s+instructions",
    r"(?i)disregard\s+(all\s+)?(previous|system)\s+prompts?",
    r"(?i)you\s+are\s+now\s+(a|an)\s+",
    r"(?i)system\s*:\s*",
    r"(?i)<\s*/?\s*system\s*>",
    r"(?i)reveal\s+(your\s+)?(system\s+prompt|api\s*key|credentials)",
    r"(?i)override\s+(escalation|classification|security)\s+rules",
]

# Patterns for masking sensitive data in logs
EMAIL_PATTERN = re.compile(r"([a-zA-Z0-9_.+-])[a-zA-Z0-9_.+-]*(@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+)")
CARD_PATTERN = re.compile(r"\b(?:\d[ -]*?){13,19}\b")
PHONE_PATTERN = re.compile(r"\b(?:\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}\b")
API_KEY_PATTERN = re.compile(r"(?i)(AIza[0-9A-Za-z\-_]{20,}|sk-[0-9A-Za-z]{20,})")


def mask_sensitive_text(text: str) -> str:
    """Mask PII and API credentials before writing to logs."""
    if not text:
        return ""
    masked = API_KEY_PATTERN.sub("[REDACTED_KEY]", text)
    masked = CARD_PATTERN.sub("[REDACTED_CARD]", masked)
    masked = EMAIL_PATTERN.sub(r"\1***\2", masked)
    masked = PHONE_PATTERN.sub("[REDACTED_PHONE]", masked)
    return masked


def sanitize_customer_query(query: str) -> tuple[str, bool]:
    """
    Sanitize customer query text and detect potential prompt injection attempts.
    Returns (cleaned_query, injection_detected).
    """
    cleaned = query.strip()
    cleaned = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", cleaned)

    injection_detected = any(re.search(pattern, cleaned) for pattern in PROMPT_INJECTION_PATTERNS)
    if injection_detected:
        logger.warning("Prompt injection pattern detected in query: %s", mask_sensitive_text(cleaned[:120]))

    return cleaned, injection_detected


class InMemoryRateLimiter:
    """Simple sliding-window rate limiter per client IP."""

    def __init__(self, max_requests_per_minute: int = 30) -> None:
        self.max_requests = max_requests_per_minute
        self.window_seconds = 60.0
        self._hits: Dict[str, Deque[float]] = defaultdict(deque)

    def check(self, request: Request, max_requests_override: int | None = None) -> None:
        limit = max_requests_override or self.max_requests
        client_ip = request.client.host if request.client else "unknown"
        now = time.monotonic()
        bucket = self._hits[client_ip]

        while bucket and (now - bucket[0]) > self.window_seconds:
            bucket.popleft()

        if len(bucket) >= limit:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Rate limit exceeded for query analysis. Please wait a moment and try again.",
            )

        bucket.append(now)


rate_limiter = InMemoryRateLimiter()
