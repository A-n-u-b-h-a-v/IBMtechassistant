"""Bounded provider-level circuit breaker for free-tier quota exhaustion (TASK-BASE-02)."""

from __future__ import annotations

import threading
from typing import Any


def _extract_retry_after_s(exc: Exception) -> float | None:
    """Parse a provider Retry-After header as bounded seconds."""
    response = getattr(exc, "response", None)
    headers = getattr(response, "headers", None) if response is not None else None
    if not headers:
        return None
    raw = headers.get("retry-after") or headers.get("Retry-After")
    if raw is None:
        return None
    try:
        seconds = float(str(raw).strip())
        return max(0.1, min(seconds, 120.0))
    except ValueError:
        return None


class ProviderQuotaCircuitOpenError(RuntimeError):
    """Raised when persistent provider_limit 429s open the dispatch circuit breaker."""

    def __init__(
        self,
        *,
        provider: str,
        model_id: str,
        reason: str,
        consecutive_failures: int,
    ) -> None:
        super().__init__(
            f"Circuit breaker OPEN for provider={provider!r}, model={model_id!r}: "
            f"{reason} (consecutive_failures={consecutive_failures})"
        )
        self.provider = provider
        self.model_id = model_id
        self.reason = reason
        self.consecutive_failures = consecutive_failures


def _extract_error_text(exc: Exception) -> str:
    parts = [str(exc)]
    cause = exc.__cause__
    if cause is not None and cause is not exc:
        parts.append(str(cause))
    return " ".join(parts).lower()


def _has_retry_after(exc: Exception) -> bool:
    if _extract_retry_after_s(exc) is not None:
        return True
    cause = exc.__cause__
    return bool(cause is not None and cause is not exc and _extract_retry_after_s(cause) is not None)


def is_persistent_provider_limit(exc: Exception) -> bool:
    """Detect HTTP 429 provider_limit exhaustion lacking a Retry-After recovery window."""
    if _has_retry_after(exc):
        return False
    text = _extract_error_text(exc)
    is_429 = (
        "429" in text
        or "rate_limit" in text
        or "rate limit" in text
        or getattr(exc, "status_code", None) == 429
    )
    if not is_429:
        return False
    return (
        "provider_limit" in text
        or "all available keys hit provider free limits" in text
        or "retry_after=none" in text
    )


def is_rate_limit_without_retry_after(exc: Exception) -> bool:
    """Detect any rate-limit exhaustion lacking an actionable Retry-After header."""
    if _has_retry_after(exc):
        return False
    text = _extract_error_text(exc)
    return (
        "429" in text
        or "ratelimit" in text.replace(" ", "")
        or "rate_limit" in text
        or getattr(exc, "status_code", None) == 429
    )


class ProviderCircuitBreaker:
    """Thread-safe breaker halting further requests once persistent provider_limit 429s appear."""

    def __init__(
        self,
        *,
        provider: str,
        model_id: str,
        consecutive_limit_threshold: int = 3,
        trip_immediately_on_provider_limit: bool = True,
    ) -> None:
        if consecutive_limit_threshold < 1:
            raise ValueError("consecutive_limit_threshold must be >= 1")
        self.provider = provider
        self.model_id = model_id
        self.consecutive_limit_threshold = consecutive_limit_threshold
        self.trip_immediately_on_provider_limit = trip_immediately_on_provider_limit
        self._lock = threading.Lock()
        self._open = False
        self._tripped_reason: str | None = None
        self._consecutive_failures = 0
        self._total_failures = 0
        self._skipped_dispatches = 0

    @property
    def is_open(self) -> bool:
        with self._lock:
            return self._open

    def check_allowed(self) -> None:
        """Raise ProviderQuotaCircuitOpenError immediately if the breaker is open."""
        with self._lock:
            if self._open:
                self._skipped_dispatches += 1
                raise ProviderQuotaCircuitOpenError(
                    provider=self.provider,
                    model_id=self.model_id,
                    reason=self._tripped_reason or "provider_limit circuit open",
                    consecutive_failures=self._consecutive_failures,
                )

    def record_success(self) -> None:
        """Reset consecutive failure streak on any successful response."""
        with self._lock:
            self._consecutive_failures = 0

    def record_failure(self, exc: Exception) -> bool:
        """Record an infra failure and return True if this failure tripped the circuit."""
        with self._lock:
            self._total_failures += 1
            persistent = is_persistent_provider_limit(exc)
            no_retry = is_rate_limit_without_retry_after(exc)

            if persistent or no_retry:
                self._consecutive_failures += 1
            else:
                self._consecutive_failures = 0
                return False

            should_trip = (
                (self.trip_immediately_on_provider_limit and persistent)
                or (self._consecutive_failures >= self.consecutive_limit_threshold)
            )
            if should_trip and not self._open:
                self._open = True
                self._tripped_reason = (
                    "persistent_provider_limit_without_retry_after"
                    if persistent
                    else f"consecutive_429_without_retry_after>={self.consecutive_limit_threshold}"
                )
                return True
            return False

    def snapshot(self) -> dict[str, Any]:
        """Return read-only telemetry summary of breaker state and skipped dispatches."""
        with self._lock:
            return {
                "provider": self.provider,
                "model_id": self.model_id,
                "state": "open" if self._open else "closed",
                "consecutive_limit_threshold": self.consecutive_limit_threshold,
                "trip_immediately_on_provider_limit": self.trip_immediately_on_provider_limit,
                "consecutive_failures": self._consecutive_failures,
                "total_failures": self._total_failures,
                "skipped_dispatches": self._skipped_dispatches,
                "tripped_reason": self._tripped_reason,
            }
