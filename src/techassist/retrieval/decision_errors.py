"""Provider error mapping for decision/verifier calls."""

from __future__ import annotations

from techassist.llm.adapter import (
    ProviderTimeoutError,
    ProviderUnavailableError,
    RateLimitExhaustedError,
)


def raise_mapped_decision_error(exc: Exception, *, stage: str) -> None:
    """Never treat decision-provider failures (429/timeout/missing key) as unanswerable."""
    msg = str(exc)
    low = msg.lower()
    if "429" in msg or "rate" in low or "quota" in low or "circuit" in low:
        raise RateLimitExhaustedError(f"{stage} rate limit exhausted: {type(exc).__name__}") from exc
    if "timeout" in low or "timed out" in low:
        raise ProviderTimeoutError(f"{stage} timed out: {type(exc).__name__}") from exc
    raise ProviderUnavailableError(f"{stage} unavailable: {type(exc).__name__}") from exc
