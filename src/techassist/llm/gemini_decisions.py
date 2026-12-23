"""Free-tier HTTP client, SQLite cache, and circuit breaker for Gemini Decisions API."""

from __future__ import annotations

import hashlib
import json
import os
import sqlite3
import threading
import time
from collections import deque
from pathlib import Path
from typing import Any

import httpx
from dotenv import load_dotenv

from techassist.llm.circuit_breaker import (
    ProviderCircuitBreaker,
    ProviderQuotaCircuitOpenError,
)

PINNED_DECISION_MODEL = "gemini-decision-1"
GEMINI_MODELS_URL = "https://generativelanguage.googleapis.com/v1beta/models"
GEMINI_DECISIONS_URL = "https://generativelanguage.googleapis.com/v1beta/decisions"


class GeminiDecisionsError(RuntimeError):
    """Raised when Gemini Decisions API returns an unrecoverable error or violates free-tier rules."""


def load_gemini_api_key(repo_root: Path | None = None) -> str:
    """Load GEMINI_API_KEY from environment or .env without exposing it in logs or errors."""
    root = (repo_root or Path.cwd()).resolve()
    env_file = root / ".env"
    if env_file.is_file():
        load_dotenv(env_file, override=False)
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not key:
        raise GeminiDecisionsError(
            "GEMINI_API_KEY is not set in environment or .env. Provide a free-tier Google AI Studio key."
        )
    return key


def noul_question(instructions: str) -> dict[str, Any]:
    """Construct a closed-set yes/no probability question."""
    return {"type": "noul", "instructions": instructions}


def choice_question(instructions: str, criteria: dict[str, str]) -> dict[str, Any]:
    """Construct a closed-set single-choice question over option_id -> description."""
    return {"type": "choice", "instructions": instructions, "criteria": criteria}


def score_question(instructions: str, criteria: list[str]) -> dict[str, Any]:
    """Construct an ordered rubric rating question (0..N-1 levels)."""
    return {"type": "score", "instructions": instructions, "criteria": criteria}


def _usage_count(value: Any) -> int:
    if value is None:
        return 0
    if isinstance(value, bool) or not (
        isinstance(value, int) or (isinstance(value, str) and value.isdecimal())
    ):
        raise GeminiDecisionsError("Malformed Gemini Decisions response token usage")
    count = int(value)
    if count < 0:
        raise GeminiDecisionsError("Malformed Gemini Decisions response token usage")
    return count


class DecisionResponseCache:
    """Persistent content-addressed SQLite cache for Gemini Decisions responses."""

    def __init__(self, db_path: Path | str = Path(".cache/evaluation/gemini_decisions_cache.sqlite")) -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()
        self._init_db()

    def _init_db(self) -> None:
        with self._lock, sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS decision_cache (
                    cache_key TEXT PRIMARY KEY,
                    model_id TEXT NOT NULL,
                    input_sha256 TEXT NOT NULL,
                    questions_sha256 TEXT NOT NULL,
                    payload_json TEXT NOT NULL,
                    created_at REAL NOT NULL
                )
                """
            )
            conn.commit()

    @staticmethod
    def make_key(model_id: str, input_obj: Any, questions: dict[str, Any]) -> tuple[str, str, str]:
        in_sha = hashlib.sha256(
            json.dumps(input_obj, sort_keys=True, ensure_ascii=False).encode("utf-8")
        ).hexdigest()
        q_sha = hashlib.sha256(
            json.dumps(questions, sort_keys=True, ensure_ascii=False).encode("utf-8")
        ).hexdigest()
        key = hashlib.sha256(f"{model_id}|{in_sha}|{q_sha}".encode()).hexdigest()
        return key, in_sha, q_sha

    def get(self, model_id: str, input_obj: Any, questions: dict[str, Any]) -> dict[str, Any] | None:
        key, _, _ = self.make_key(model_id, input_obj, questions)
        with self._lock, sqlite3.connect(self.db_path) as conn:
            row = conn.execute(
                "SELECT payload_json FROM decision_cache WHERE cache_key = ?", (key,)
            ).fetchone()
        return json.loads(row[0]) if row else None

    def put(
        self,
        model_id: str,
        input_obj: Any,
        questions: dict[str, Any],
        payload: dict[str, Any],
    ) -> None:
        key, in_sha, q_sha = self.make_key(model_id, input_obj, questions)
        with self._lock, sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO decision_cache
                (cache_key, model_id, input_sha256, questions_sha256, payload_json, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (key, model_id, in_sha, q_sha, json.dumps(payload, ensure_ascii=False), time.time()),
            )
            conn.commit()


class _QuotaHttpError(RuntimeError):
    def __init__(self, status_code: int, message: str, *, retry_after_s: float | None = None) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.retry_after_s = retry_after_s


class GeminiDecisionsClient:
    """Strictly free-tier-bounded REST client for Google Gemini Decisions API."""

    def __init__(
        self,
        *,
        api_key: str,
        model_id: str = PINNED_DECISION_MODEL,
        max_rpm: int = 25,
        max_tpm: int = 38000,
        timeout_s: float = 30.0,
        max_retries: int = 2,
        cache: DecisionResponseCache | None = None,
        circuit_breaker: ProviderCircuitBreaker | None = None,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        if model_id != PINNED_DECISION_MODEL:
            raise GeminiDecisionsError(
                f"Model '{model_id}' rejected: strict pin requires '{PINNED_DECISION_MODEL}' (free-tier zero-output Decisions API)."
            )
        if not api_key.strip():
            raise GeminiDecisionsError("Non-empty GEMINI_API_KEY is required.")
        self._api_key = api_key.strip()
        self.model_id = model_id
        self.max_rpm = max(1, max_rpm)
        self.max_tpm = max(1000, max_tpm)
        self.timeout_s = timeout_s
        self.max_retries = max_retries
        self.cache = cache
        self.breaker = circuit_breaker or ProviderCircuitBreaker(
            provider="google_gemini_decisions",
            model_id=model_id,
            consecutive_limit_threshold=3,
            trip_immediately_on_provider_limit=True,
        )
        self._rate_lock = threading.Lock()
        self._req_window: deque[tuple[float, int]] = deque()
        self._client = httpx.Client(timeout=timeout_s, transport=transport)
        self.live_calls = 0
        self.cache_hits = 0

    def close(self) -> None:
        self._client.close()

    def _safe_provider_error(self, body: str, limit: int) -> str:
        """Keep provider diagnostics while removing any echoed credential."""
        return body.replace(self._api_key, "[REDACTED_API_KEY]")[:limit]

    def verify_model_metadata(self) -> dict[str, Any]:
        """Verify GET /v1beta/models/gemini-decision-1 availability cleanly with zero cost."""
        resp = self._client.get(
            f"{GEMINI_MODELS_URL}/{self.model_id}",
            headers={"x-goog-api-key": self._api_key},
        )
        if resp.status_code != 200:
            raise GeminiDecisionsError(
                f"Model metadata check failed (HTTP {resp.status_code}): {self._safe_provider_error(resp.text, 300)}"
            )
        return resp.json()

    @staticmethod
    def _estimate_tokens(input_obj: Any, questions: dict[str, Any]) -> int:
        raw = json.dumps({"i": input_obj, "q": questions}, ensure_ascii=False)
        return max(1, len(raw) // 3)

    def _pace_free_tier(self, est_tokens: int) -> None:
        """Respect RPM and TPM sliding-window caps before dispatching live HTTP request."""
        while True:
            wait_s = 0.0
            with self._rate_lock:
                now = time.monotonic()
                while self._req_window and (now - self._req_window[0][0]) >= 60.0:
                    self._req_window.popleft()
                cur_reqs = len(self._req_window)
                cur_toks = sum(t for _, t in self._req_window)
                if cur_reqs >= self.max_rpm or (cur_toks + est_tokens > self.max_tpm and cur_reqs > 0):
                    oldest_ts = self._req_window[0][0]
                    wait_s = max(0.25, 60.25 - (now - oldest_ts))
                else:
                    self._req_window.append((now, est_tokens))
                    return
            time.sleep(min(wait_s, 15.0))

    def decide(
        self,
        *,
        input_text: str,
        questions: dict[str, dict[str, Any]],
    ) -> dict[str, Any]:
        """Call /v1beta/decisions (or SQLite cache) safely with zero automatic paid fallback."""
        if self.cache is not None:
            cached = self.cache.get(self.model_id, input_text, questions)
            if cached is not None:
                self.cache_hits += 1
                return {**cached, "from_cache": True}

        self.breaker.check_allowed()
        est_toks = self._estimate_tokens(input_text, questions)
        payload = {
            "model": self.model_id,
            "input": input_text,
            "questions": questions,
        }

        last_exc: Exception | None = None
        for attempt in range(self.max_retries + 1):
            self._pace_free_tier(est_toks)
            t0 = time.perf_counter()
            try:
                resp = self._client.post(
                    GEMINI_DECISIONS_URL,
                    headers={
                        "Content-Type": "application/json",
                        "x-goog-api-key": self._api_key,
                    },
                    json=payload,
                )
                lat_ms = round((time.perf_counter() - t0) * 1000.0, 2)
                if resp.status_code == 200:
                    self.breaker.record_success()
                    self.live_calls += 1
                    try:
                        body = resp.json()
                    except ValueError as exc:
                        raise GeminiDecisionsError("Malformed Gemini Decisions response JSON") from exc
                    if not isinstance(body, dict):
                        raise GeminiDecisionsError("Malformed Gemini Decisions response object")
                    answers = body.get("answers")
                    if answers is not None and not isinstance(answers, dict):
                        raise GeminiDecisionsError("Malformed Gemini Decisions response answers")
                    usage_obj = body.get("usage", body.get("usageMetadata", {}))
                    if usage_obj is None:
                        usage_obj = {}
                    if not isinstance(usage_obj, dict):
                        raise GeminiDecisionsError("Malformed Gemini Decisions response usage")
                    input_raw = usage_obj.get("total_input_tokens")
                    if input_raw is None:
                        input_raw = usage_obj.get("inputTokenCount")
                    output_raw = usage_obj.get("total_output_tokens")
                    if output_raw is None:
                        output_raw = usage_obj.get("outputTokenCount")
                    result = {
                        "model_id": self.model_id,
                        "answers": answers or {},
                        "usage": usage_obj,
                        "input_tokens": _usage_count(input_raw),
                        "output_tokens": _usage_count(output_raw),
                        "raw_keys": sorted(body.keys()),
                        "latency_ms": lat_ms,
                        "cost_usd": 0.0,
                        "from_cache": False,
                    }
                    if self.cache is not None:
                        self.cache.put(self.model_id, input_text, questions, result)
                    return result

                # Providers occasionally echo request headers in error bodies.
                # Redact before slicing so even a long prefix cannot expose the key.
                err_txt = self._safe_provider_error(resp.text, 400)
                ra_raw = resp.headers.get("Retry-After")
                ra_val: float | None = None
                if ra_raw:
                    try:
                        ra_val = float(ra_raw)
                    except ValueError:
                        ra_val = None

                if resp.status_code in {401, 403, 404}:
                    # Non-retryable permission / billing / availability failure -> trip immediately.
                    perm_exc = _QuotaHttpError(
                        resp.status_code,
                        f"HTTP {resp.status_code} provider_limit: {err_txt}",
                    )
                    self.breaker.record_failure(perm_exc)
                    raise GeminiDecisionsError(str(perm_exc))

                if resp.status_code in {429, 500, 502, 503, 504}:
                    # Distinguish temporary Retry-After from persistent free-tier exhaustion
                    tag = "provider_limit" if ("resource_exhausted" in err_txt.lower() and ra_val is None) else "transient_limit"
                    q_exc = _QuotaHttpError(
                        resp.status_code,
                        f"HTTP {resp.status_code} {tag} retry_after={ra_val}: {err_txt}",
                        retry_after_s=ra_val,
                    )
                    last_exc = q_exc
                    if self.breaker.record_failure(q_exc):
                        raise ProviderQuotaCircuitOpenError(
                            provider=self.breaker.provider,
                            model_id=self.model_id,
                            reason=self.breaker.snapshot()["tripped_reason"] or "rate_limit",
                            consecutive_failures=self.breaker.snapshot()["consecutive_failures"],
                        ) from q_exc
                    if attempt < self.max_retries:
                        time.sleep(min(ra_val if ra_val is not None else (2.0 * (2**attempt)), 30.0))
                        continue
                    raise GeminiDecisionsError(str(q_exc)) from q_exc

                raise GeminiDecisionsError(f"Unexpected HTTP {resp.status_code}: {err_txt}")
            except httpx.HTTPError as exc:
                last_exc = exc
                if attempt < self.max_retries:
                    time.sleep(2.0 * (2**attempt))
                    continue
                raise GeminiDecisionsError(f"HTTP transport error: {exc}") from exc

        raise GeminiDecisionsError(f"Gemini Decisions failed: {last_exc}")


def extract_noul_probability(answer_obj: dict[str, Any] | None) -> float | None:
    """Safely extract calibrated P(yes) from a noul answer entry."""
    if not isinstance(answer_obj, dict):
        return None
    for key in ("noul", "probability", "prob", "yesProbability", "score"):
        val = answer_obj.get(key)
        if isinstance(val, (int, float)):
            return float(val)
    probs = answer_obj.get("probabilities")
    if isinstance(probs, dict):
        for k in ("true", "True", "yes", "YES", "1"):
            if k in probs and isinstance(probs[k], (int, float)):
                return float(probs[k])
    return None


def extract_choice_value(answer_obj: dict[str, Any] | None) -> str | None:
    """Safely extract selected option key from a choice answer entry."""
    if not isinstance(answer_obj, dict):
        return None
    for key in ("choice", "selectedOption", "selected"):
        val = answer_obj.get(key)
        if isinstance(val, str):
            return val
    return None


def extract_expected_score(answer_obj: dict[str, Any] | None, *, num_levels: int) -> float | None:
    """Extract normalized [0.0, 1.0] expected rubric score from a score answer entry."""
    if not isinstance(answer_obj, dict):
        return None
    denom = max(1, num_levels - 1)
    for key in ("score", "expectedScore", "expectedValue", "selectedIndex"):
        val = answer_obj.get(key)
        if isinstance(val, (int, float)):
            return round(min(1.0, max(0.0, float(val) / denom)), 4)
    probs = answer_obj.get("probabilities")
    if isinstance(probs, list) and len(probs) == num_levels:
        ev = sum(idx * float(p) for idx, p in enumerate(probs))
        return round(ev / denom, 4)
    if isinstance(probs, dict) and probs:
        ev = 0.0
        total_p = 0.0
        for idx in range(num_levels):
            p = probs.get(str(idx))
            if isinstance(p, (int, float)):
                ev += idx * float(p)
                total_p += float(p)
        if total_p > 0:
            return round(ev / denom, 4)
    return None


def build_default_decision_client(repo_root: Path) -> GeminiDecisionsClient:
    """Construct the default free-tier Gemini Decisions client backed by local SQLite cache."""
    cache = DecisionResponseCache(
        repo_root / ".cache" / "evaluation" / "gemini_decisions_cache.sqlite"
    )
    return GeminiDecisionsClient(api_key=load_gemini_api_key(repo_root), cache=cache)
