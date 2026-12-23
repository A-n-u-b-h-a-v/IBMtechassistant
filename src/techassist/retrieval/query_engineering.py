"""Phase 8C targeted query engineering with strict technical-identifier preservation and fallback."""

from __future__ import annotations

import hashlib
import json
import re
import sqlite3
import time
from pathlib import Path
from typing import Any

from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel, Field

from techassist.evaluation.circuit_breaker import ProviderCircuitBreaker
from techassist.llm.adapter import PinnedChatModel

_RE_ERR_CODE = re.compile(r"\b(?:[A-Z]{2,6}\d{3,5}[A-Z]?|MQRC_[A-Z0-9_]+|0x[0-9a-fA-F]{2,})\b")
_RE_VERSION = re.compile(r"\bv?\d+\.\d+(?:\.\d+)*\b", re.IGNORECASE)
_RE_CLI_CFG = re.compile(
    r"(?:\b[\w.-]+\.(?:sh|bat|xml|properties|ini|yaml|yml|json|conf|cfg)\b|--?[a-zA-Z0-9][a-zA-Z0-9_-]{1,})"
)
_RE_PRODUCTS = re.compile(
    r"\b(?:WebSphere|Liberty|DataPower|DB2|watsonx(?:\.ai|\.data)?|Cognos|Maximo|SPSS|ODM|MQ|WAS|Java|JDK|JRE|SQL)\b",
    re.IGNORECASE,
)
_RE_GREETING = re.compile(
    r"^\s*(?:hi(?:\s+all|\s+team|\s+there)?|hello(?:\s+everyone)?|dear\s+support|good\s+(?:morning|afternoon|evening))[\s,!.:-]*",
    re.IGNORECASE,
)
_RE_SIGNOFF = re.compile(
    r"[\s,;.-]*(?:thanks(?:\s+in\s+advance)?|thank\s+you|regards|best\s+regards|please\s+help|tia|cheers)[\s!.]*$",
    re.IGNORECASE,
)


class QueryTransformResult(BaseModel):
    """Structured output of a query transformation strategy."""

    strategy: str
    original_query: str
    transformed_queries: list[str] = Field(min_length=1)
    preserved_identifiers: list[str] = Field(default_factory=list)
    identifier_preservation_rate: float = 1.0
    fallback_used: bool = False
    error_detail: str | None = None
    from_cache: bool = False
    llm_calls: int = 0
    prompt_tokens: int = 0
    completion_tokens: int = 0
    latency_ms: float = 0.0
    est_cost_usd: float = 0.0


class QueryTransformCache:
    """Persistent SQLite cache keyed by (strategy, model_id, query_sha256)."""

    def __init__(self, db_path: Path | str) -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(str(self.db_path))
        self._conn.execute(
            """
            CREATE TABLE IF NOT EXISTS query_transforms (
                cache_key TEXT PRIMARY KEY,
                payload_json TEXT NOT NULL
            )
            """
        )
        self._conn.commit()

    def get(self, key: str) -> dict[str, Any] | None:
        row = self._conn.execute(
            "SELECT payload_json FROM query_transforms WHERE cache_key = ?", (key,)
        ).fetchone()
        return json.loads(row[0]) if row else None

    def put(self, key: str, payload: dict[str, Any]) -> None:
        self._conn.execute(
            "INSERT OR REPLACE INTO query_transforms (cache_key, payload_json) VALUES (?, ?)",
            (key, json.dumps(payload, ensure_ascii=False)),
        )
        self._conn.commit()

    def close(self) -> None:
        self._conn.close()


def extract_technical_identifiers(query: str) -> list[str]:
    """Extract exact error codes, version numbers, CLI/config tokens, and product names."""
    seen: set[str] = set()
    ordered: list[str] = []
    for rx in (_RE_ERR_CODE, _RE_CLI_CFG, _RE_VERSION, _RE_PRODUCTS):
        for m in rx.findall(query):
            tok = m.strip()
            if tok and tok.lower() not in seen:
                seen.add(tok.lower())
                ordered.append(tok)
    return ordered


def _reattach_missing_identifiers(text: str, identifiers: list[str]) -> str:
    lower_t = text.lower()
    missing = [ident for ident in identifiers if ident.lower() not in lower_t]
    if not missing:
        return text
    return f"{text.strip()} {' '.join(missing)}".strip()


def _preservation_rate(queries: list[str], identifiers: list[str]) -> float:
    if not identifiers:
        return 1.0
    joined = " ".join(queries).lower()
    kept = sum(1 for ident in identifiers if ident.lower() in joined)
    return round(kept / len(identifiers), 4)


def normalize_query_deterministic(query: str, *, max_words: int = 80) -> QueryTransformResult:
    """Deterministic query normalization stripping boilerplate while preserving all technical tokens."""
    t0 = time.perf_counter()
    identifiers = extract_technical_identifiers(query)
    cleaned = " ".join(query.split())
    cleaned = _RE_GREETING.sub("", cleaned).strip()
    cleaned = _RE_SIGNOFF.sub("", cleaned).strip()
    words = cleaned.split()
    if len(words) > max_words:
        head = words[: max_words // 2]
        tail = words[-(max_words // 2) :]
        cleaned = " ".join(head + tail)
    cleaned = _reattach_missing_identifiers(cleaned or query.strip(), identifiers)
    lat_ms = round((time.perf_counter() - t0) * 1000.0, 3)
    return QueryTransformResult(
        strategy="Q1_det_norm",
        original_query=query,
        transformed_queries=[cleaned],
        preserved_identifiers=identifiers,
        identifier_preservation_rate=_preservation_rate([cleaned], identifiers),
        fallback_used=False,
        latency_ms=lat_ms,
    )


_REWRITE_PROMPT = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            (
                "Rewrite the user's enterprise technical support question into ONE concise, keyword-rich search query.\n"
                "Rules:\n"
                "1. Preserve ALL exact product names, error codes, commands, file/config names, and version numbers.\n"
                "2. Remove conversational filler.\n"
                "3. Output ONLY the rewritten search query text (no markdown, no explanation)."
            ),
        ),
        ("human", "Original question:\n{question}\n\nRewritten search query:"),
    ]
)

_MULTI_QUERY_PROMPT = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            (
                "Generate at most 2 distinct, concise technical search query variants for the user's enterprise IBM support question.\n"
                "Rules:\n"
                "1. Preserve exact product names, error codes, commands, config keys, and version numbers.\n"
                "2. Output strictly a JSON array of 1 to 2 strings, e.g. [\"query 1\", \"query 2\"]. No markdown fences."
            ),
        ),
        ("human", "Original question:\n{question}\n\nJSON array:"),
    ]
)


def _record_transform_to_trace(trace_session: Any | None, res: QueryTransformResult) -> None:
    if trace_session is None:
        return
    trace_session.add_stage_span(
        stage="retrieval",
        latency_ms=res.latency_ms,
        status="warning" if res.fallback_used else "ok",
        from_cache=res.from_cache,
        token_usage={
            "prompt_tokens": res.prompt_tokens,
            "completion_tokens": res.completion_tokens,
            "total_tokens": res.prompt_tokens + res.completion_tokens,
        },
        cost_usd=0.0,
        attributes={
            "query_strategy": res.strategy,
            "original_query": res.original_query,
            "transformed_queries": res.transformed_queries,
            "identifier_preservation_rate": res.identifier_preservation_rate,
            "fallback_used": res.fallback_used,
            "additional_est_cost_usd": res.est_cost_usd,
        },
        error=res.error_detail,
    )


def rewrite_query_llm(
    query: str,
    *,
    chat_model: PinnedChatModel,
    breaker: ProviderCircuitBreaker,
    cache: QueryTransformCache | None = None,
    trace_session: Any | None = None,
) -> QueryTransformResult:
    """Single-call LLM query rewrite with identifier re-attachment and safe fallback to original query."""
    identifiers = extract_technical_identifiers(query)
    c_key = hashlib.sha256(f"Q2_llm_rewrite::{chat_model.config.model_id}::{query}".encode()).hexdigest()
    if cache is not None:
        hit = cache.get(c_key)
        if hit is not None:
            res = QueryTransformResult.model_validate({**hit, "from_cache": True})
            _record_transform_to_trace(trace_session, res)
            return res

    t0 = time.perf_counter()
    try:
        breaker.check_allowed()
        ai_msg, rec = chat_model.invoke(_REWRITE_PROMPT.format_messages(question=query))
        breaker.record_success()
        raw = " ".join(str(getattr(ai_msg, "content", ai_msg) or "").split()).strip().strip('"')
        if not raw or len(raw) < 4:
            raise ValueError("Empty or malformed LLM rewrite output")
        rewritten = _reattach_missing_identifiers(raw, identifiers)
        p_tok = int(rec.prompt_tokens or 0)
        c_tok = int(rec.completion_tokens or 0)
        est_cost = round(((p_tok * 0.15) + (c_tok * 0.60)) / 1_000_000.0, 6)
        res = QueryTransformResult(
            strategy="Q2_llm_rewrite",
            original_query=query,
            transformed_queries=[rewritten],
            preserved_identifiers=identifiers,
            identifier_preservation_rate=_preservation_rate([rewritten], identifiers),
            fallback_used=False,
            llm_calls=1,
            prompt_tokens=p_tok,
            completion_tokens=c_tok,
            latency_ms=round((time.perf_counter() - t0) * 1000.0, 2),
            est_cost_usd=est_cost,
        )
        if cache is not None:
            cache.put(c_key, res.model_dump())
    except Exception as exc:  # noqa: BLE001
        breaker.record_failure(exc)
        res = QueryTransformResult(
            strategy="Q2_llm_rewrite",
            original_query=query,
            transformed_queries=[query],
            preserved_identifiers=identifiers,
            identifier_preservation_rate=1.0,
            fallback_used=True,
            error_detail=f"{type(exc).__name__}: {exc}",
            llm_calls=0,
            latency_ms=round((time.perf_counter() - t0) * 1000.0, 2),
        )
    _record_transform_to_trace(trace_session, res)
    return res


def _parse_json_variants(raw_text: str, *, max_variants: int = 2) -> list[str]:
    txt = raw_text.strip()
    if txt.startswith("```"):
        txt = re.sub(r"^```(?:json)?\s*|\s*```$", "", txt, flags=re.DOTALL).strip()
    parsed = json.loads(txt)
    if not isinstance(parsed, list):
        raise TypeError("Multi-query output is not a JSON list")
    out: list[str] = []
    for item in parsed:
        if isinstance(item, str) and item.strip():
            out.append(" ".join(item.split()))
        if len(out) >= max_variants:
            break
    if not out:
        raise ValueError("Multi-query JSON list contained zero valid strings")
    return out


def generate_multi_queries_llm(
    query: str,
    *,
    chat_model: PinnedChatModel,
    breaker: ProviderCircuitBreaker,
    cache: QueryTransformCache | None = None,
    max_variants: int = 2,
    trace_session: Any | None = None,
) -> QueryTransformResult:
    """Bounded multi-query retrieval: original query + at most 2 generated variants with safe fallback."""
    identifiers = extract_technical_identifiers(query)
    c_key = hashlib.sha256(
        f"Q3_multi_query::{chat_model.config.model_id}::{max_variants}::{query}".encode()
    ).hexdigest()
    if cache is not None:
        hit = cache.get(c_key)
        if hit is not None:
            res = QueryTransformResult.model_validate({**hit, "from_cache": True})
            _record_transform_to_trace(trace_session, res)
            return res

    t0 = time.perf_counter()
    try:
        breaker.check_allowed()
        ai_msg, rec = chat_model.invoke(_MULTI_QUERY_PROMPT.format_messages(question=query))
        breaker.record_success()
        raw = str(getattr(ai_msg, "content", ai_msg) or "")
        variants = _parse_json_variants(raw, max_variants=max_variants)
        enriched = [_reattach_missing_identifiers(v, identifiers) for v in variants]
        # Always retain original query first, plus up to 2 distinct variants
        all_qs: list[str] = [query]
        seen = {" ".join(query.split()).lower()}
        for v in enriched:
            if v.lower() not in seen:
                seen.add(v.lower())
                all_qs.append(v)
        p_tok = int(rec.prompt_tokens or 0)
        c_tok = int(rec.completion_tokens or 0)
        est_cost = round(((p_tok * 0.15) + (c_tok * 0.60)) / 1_000_000.0, 6)
        res = QueryTransformResult(
            strategy="Q3_multi_query",
            original_query=query,
            transformed_queries=all_qs,
            preserved_identifiers=identifiers,
            identifier_preservation_rate=_preservation_rate(all_qs, identifiers),
            fallback_used=False,
            llm_calls=1,
            prompt_tokens=p_tok,
            completion_tokens=c_tok,
            latency_ms=round((time.perf_counter() - t0) * 1000.0, 2),
            est_cost_usd=est_cost,
        )
        if cache is not None:
            cache.put(c_key, res.model_dump())
    except Exception as exc:  # noqa: BLE001
        breaker.record_failure(exc)
        res = QueryTransformResult(
            strategy="Q3_multi_query",
            original_query=query,
            transformed_queries=[query],
            preserved_identifiers=identifiers,
            identifier_preservation_rate=1.0,
            fallback_used=True,
            error_detail=f"{type(exc).__name__}: {exc}",
            llm_calls=0,
            latency_ms=round((time.perf_counter() - t0) * 1000.0, 2),
        )
    _record_transform_to_trace(trace_session, res)
    return res
