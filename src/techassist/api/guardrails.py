"""API security guardrails, auth, rate limiting, response caching, and preventive zero-paid controls."""

from __future__ import annotations

import hashlib
import hmac
import json
import re
import threading
import time
from collections import OrderedDict, deque
from datetime import UTC, datetime
from typing import Any
from urllib.parse import urlparse

from techassist.api.schemas import AskRequest, AskResponse
from techassist.observability.security import scan_for_prompt_injection

# Strip null bytes and C0 control chars except \t (0x09), \n (0x0a), \r (0x0d).
_CTRL_CHARS_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")
_LOCAL_HOSTS = frozenset({"127.0.0.1", "localhost", "::1"})
_DEV_ENVS = frozenset({"development", "dev", "test", "testing"})
_BLOCKED_PAID_HOST_SUBSTRINGS = (
    "api.openai.com",
    "api.anthropic.com",
    "api.freeaiapi.ai",
    "api.cohere.com",
)


class PaidInferenceBlockedError(PermissionError):
    """Raised preventively before any outbound call that would violate zero-paid-inference policy."""


def sanitize_user_question(question: str) -> tuple[str, list[dict[str, str]]]:
    """Remove unsafe control chars and scan user input for prompt-injection indicators.

    Preserves technical tokens, error codes, versions, flags, and punctuation verbatim.
    Flags suspicious inputs without blocking legitimate troubleshooting questions.
    """
    cleaned = _CTRL_CHARS_RE.sub("", question).strip()
    flags = [
        {"source": "user_question", **finding}
        for finding in scan_for_prompt_injection(cleaned)
    ]
    return cleaned, flags


def verify_api_key(expected_key: str | None, *, x_api_key: str | None, authorization: str | None) -> bool:
    """Constant-time check rejecting ambiguous dual headers when both are present and differ."""
    if not expected_key:
        return True
    xk = (x_api_key or "").strip()
    bk = ""
    if authorization and authorization.lower().startswith("bearer "):
        bk = authorization[7:].strip()
    if xk and bk and not hmac.compare_digest(xk.encode("utf-8"), bk.encode("utf-8")):
        return False
    candidate = xk or bk
    if not candidate:
        return False
    return hmac.compare_digest(candidate.encode("utf-8"), expected_key.encode("utf-8"))


def check_auth(
    expected_key: str | None,
    *,
    env_name: str,
    x_api_key: str | None,
    authorization: str | None,
) -> tuple[bool, int, str, str]:
    """Enforce API-key auth; fails closed (503) in non-dev/test environments when key is unset."""
    if not expected_key:
        if env_name.strip().lower() not in _DEV_ENVS:
            return (
                False,
                503,
                "auth_not_configured",
                "TECHASSIST_API_KEY must be configured outside development/test environments.",
            )
        return True, 200, "", ""
    if not verify_api_key(expected_key, x_api_key=x_api_key, authorization=authorization):
        return False, 401, "unauthorized", "Missing, ambiguous, or invalid API key."
    return True, 200, "", ""


def assert_zero_paid_endpoint(
    *,
    base_url: str,
    cost_tier: str,
    max_daily_cost_usd: float,
) -> None:
    """Preventively block paid gateways or non-free cost tiers BEFORE issuing any HTTP request."""
    if max_daily_cost_usd > 0.0:
        return
    parsed = urlparse(base_url.strip())
    host = (parsed.hostname or "").lower()
    if any(bad in host for bad in _BLOCKED_PAID_HOST_SUBSTRINGS):
        raise PaidInferenceBlockedError(
            f"Preventive zero-paid policy blocked paid host '{host}' (max_daily_cost_usd=0.0)."
        )
    if cost_tier.strip().lower() != "free":
        raise PaidInferenceBlockedError(
            f"Preventive zero-paid policy blocked cost_tier={cost_tier!r} (max_daily_cost_usd=0.0)."
        )
    if host not in _LOCAL_HOSTS:
        raise PaidInferenceBlockedError(
            f"Preventive zero-paid policy requires a local/free-tier pinned gateway host, got '{host}'."
        )


class SlidingWindowRateLimiter:
    """Thread-safe per-key 60-second sliding-window rate limiter."""

    def __init__(self, max_requests_per_minute: int = 30, window_s: float = 60.0) -> None:
        self.max_rpm = max(0, int(max_requests_per_minute))
        self.window_s = float(window_s)
        self._lock = threading.Lock()
        self._buckets: dict[str, deque[float]] = {}
        self.allowed_count = 0
        self.rejected_count = 0

    def allow(self, key: str, *, now: float | None = None) -> tuple[bool, int]:
        if self.max_rpm <= 0:
            with self._lock:
                self.allowed_count += 1
            return True, 0
        ts = time.monotonic() if now is None else float(now)
        cutoff = ts - self.window_s
        with self._lock:
            dq = self._buckets.setdefault(key, deque())
            while dq and dq[0] <= cutoff:
                dq.popleft()
            if len(dq) >= self.max_rpm:
                self.rejected_count += 1
                retry_after = max(1, int(self.window_s - (ts - dq[0])) + 1)
                return False, retry_after
            dq.append(ts)
            self.allowed_count += 1
            if len(self._buckets) > 1024:
                stale = [k for k, v in self._buckets.items() if not v or v[-1] <= cutoff]
                for k in stale:
                    del self._buckets[k]
            return True, 0

    def stats(self) -> dict[str, int]:
        with self._lock:
            return {
                "max_rpm": self.max_rpm,
                "allowed": self.allowed_count,
                "rejected": self.rejected_count,
            }


class InteractiveResponseCache:
    """Bounded LRU + TTL cache keyed on full pipeline/config/prompt/collection identity + case-sensitive query."""

    def __init__(self, *, enabled: bool = True, ttl_s: int = 3600, max_entries: int = 256) -> None:
        self.enabled = bool(enabled) and ttl_s > 0
        self.ttl_s = max(0, int(ttl_s))
        self.max_entries = max(1, int(max_entries))
        self._lock = threading.Lock()
        self._entries: OrderedDict[str, tuple[float, AskResponse]] = OrderedDict()
        self.hits = 0
        self.misses = 0
        self.avoided_llm_calls = 0
        self.avoided_cost_usd = 0.0

    @staticmethod
    def build_key(
        req: AskRequest,
        *,
        config_sha256: str = "",
        prompt_sha256: str = "",
        collection_name: str = "",
        dataset_version: str = "",
    ) -> str:
        # Preserve case so case-sensitive technical CLI flags (e.g. -v vs -V) never collide.
        norm_q = " ".join(req.question.split())
        canonical = json.dumps(
            {
                "pipeline_id": req.pipeline_id,
                "config_sha256": config_sha256,
                "prompt_variant": req.prompt_variant,
                "prompt_sha256": prompt_sha256,
                "corpus_id": req.corpus_id,
                "collection_name": collection_name or (req.collection_name or ""),
                "dataset_version": dataset_version,
                "suite_id": req.suite_id,
                "split": req.split,
                "top_k": req.top_k,
                "question": norm_q,
            },
            sort_keys=True,
            separators=(",", ":"),
        )
        return hashlib.sha256(canonical.encode("utf-8")).hexdigest()

    def get(
        self,
        req: AskRequest,
        *,
        config_sha256: str = "",
        prompt_sha256: str = "",
        collection_name: str = "",
        dataset_version: str = "",
        now: float | None = None,
    ) -> AskResponse | None:
        if not self.enabled or req.split != "interactive":
            return None
        key = self.build_key(
            req,
            config_sha256=config_sha256,
            prompt_sha256=prompt_sha256,
            collection_name=collection_name,
            dataset_version=dataset_version,
        )
        ts = time.monotonic() if now is None else float(now)
        with self._lock:
            item = self._entries.get(key)
            if item is None:
                self.misses += 1
                return None
            expires_at, resp = item
            if ts >= expires_at:
                del self._entries[key]
                self.misses += 1
                return None
            self._entries.move_to_end(key)
            self.hits += 1
            self.avoided_llm_calls += 1
            self.avoided_cost_usd += float(resp.model_identity.cost_usd)
            return resp.model_copy(deep=True)

    def put(
        self,
        req: AskRequest,
        resp: AskResponse,
        *,
        config_sha256: str = "",
        prompt_sha256: str = "",
        collection_name: str = "",
        dataset_version: str = "",
        now: float | None = None,
    ) -> None:
        if not self.enabled or req.split != "interactive":
            return
        # Never cache truncated, flagged, invalid-citation, or error outputs.
        if (
            not resp.answer_complete
            or resp.status != "ok"
            or resp.security_flags
            or resp.invalid_citation_refs
        ):
            return
        key = self.build_key(
            req,
            config_sha256=config_sha256,
            prompt_sha256=prompt_sha256,
            collection_name=collection_name,
            dataset_version=dataset_version,
        )
        ts = time.monotonic() if now is None else float(now)
        with self._lock:
            self._entries[key] = (ts + self.ttl_s, resp.model_copy(deep=True))
            self._entries.move_to_end(key)
            while len(self._entries) > self.max_entries:
                self._entries.popitem(last=False)

    def stats(self) -> dict[str, Any]:
        with self._lock:
            total = self.hits + self.misses
            return {
                "enabled": self.enabled,
                "entries": len(self._entries),
                "max_entries": self.max_entries,
                "ttl_s": self.ttl_s,
                "hits": self.hits,
                "misses": self.misses,
                "hit_rate": round(self.hits / total, 4) if total else 0.0,
                "avoided_llm_calls": self.avoided_llm_calls,
                "avoided_cost_usd": round(self.avoided_cost_usd, 6),
            }


class CostBudgetTracker:
    """Preventive UTC-day USD and free-tier Voyage-token ledger (default $0.00 ceiling)."""

    def __init__(
        self,
        max_daily_cost_usd: float = 0.0,
        max_daily_voyage_tokens: int = 50000,
    ) -> None:
        self.max_daily_cost_usd = max(0.0, float(max_daily_cost_usd))
        self.max_daily_voyage_tokens = max(0, int(max_daily_voyage_tokens))
        self._lock = threading.Lock()
        self._day = datetime.now(UTC).strftime("%Y-%m-%d")
        self._spent_usd = 0.0
        self._voyage_tokens_used = 0
        self._requests = 0
        self._blocked = 0

    def _rollover_locked(self) -> None:
        today = datetime.now(UTC).strftime("%Y-%m-%d")
        if today != self._day:
            self._day = today
            self._spent_usd = 0.0
            self._voyage_tokens_used = 0
            self._requests = 0
            self._blocked = 0

    def allow(self, *, estimated_cost_usd: float = 0.0, estimated_voyage_tokens: int = 0) -> bool:
        """Preventively verify spend AND free-tier token allowance BEFORE calling providers."""
        with self._lock:
            self._rollover_locked()
            if self._spent_usd + max(0.0, estimated_cost_usd) > self.max_daily_cost_usd:
                self._blocked += 1
                return False
            if (
                self.max_daily_voyage_tokens > 0
                and self._voyage_tokens_used + max(0, estimated_voyage_tokens) > self.max_daily_voyage_tokens
            ):
                self._blocked += 1
                return False
            return True

    def record(self, cost_usd: float, *, voyage_tokens: int = 0) -> None:
        with self._lock:
            self._rollover_locked()
            self._requests += 1
            if cost_usd > 0.0:
                self._spent_usd += float(cost_usd)
            if voyage_tokens > 0:
                self._voyage_tokens_used += int(voyage_tokens)

    def stats(self) -> dict[str, Any]:
        with self._lock:
            self._rollover_locked()
            return {
                "utc_day": self._day,
                "max_daily_cost_usd": self.max_daily_cost_usd,
                "spent_usd": round(self._spent_usd, 6),
                "max_daily_voyage_tokens": self.max_daily_voyage_tokens,
                "voyage_tokens_used": self._voyage_tokens_used,
                "requests_recorded": self._requests,
                "blocked_requests": self._blocked,
            }
