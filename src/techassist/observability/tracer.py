"""End-to-end RAG observability manager with fault-isolated Langfuse and canonical local JSONL."""

from __future__ import annotations

import inspect
import json
import os
import resource
import time
import uuid
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import httpx
import yaml
from langchain_core.callbacks import BaseCallbackHandler
from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

from techassist.observability.models import (
    ObservabilityConfig,
    StageSpanRecord,
    TraceRecord,
    TraceStage,
)
from techassist.observability.security import TraceSanitizer, redact_held_out_payload


def _utc_now() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def _iso_to_unix_nano(iso_ts: str | None, fallback_ns: int) -> int:
    if not iso_ts:
        return fallback_ns
    try:
        dt = datetime.fromisoformat(iso_ts)
        return int(dt.timestamp() * 1_000_000_000)
    except ValueError:
        return fallback_ns


def _to_otlp_attr(key: str, value: Any) -> dict[str, Any]:
    if isinstance(value, bool):
        return {"key": key, "value": {"boolValue": value}}
    if isinstance(value, int):
        return {"key": key, "value": {"intValue": str(value)}}
    if isinstance(value, float):
        return {"key": key, "value": {"doubleValue": value}}
    if isinstance(value, str):
        return {"key": key, "value": {"stringValue": value}}
    return {"key": key, "value": {"stringValue": json.dumps(value, ensure_ascii=False)}}


def _build_otlp_trace_payload(payload: dict[str, Any]) -> dict[str, Any]:
    """Build OTLP/HTTP JSON resourceSpans preserving trace_id, stage spans, and metadata."""
    now_ns = time.time_ns()
    trace_id = str(payload["trace_id"])
    root_span_id = uuid.uuid5(uuid.NAMESPACE_OID, f"{trace_id}:root").hex[:16]
    trace_start_ns = _iso_to_unix_nano(payload.get("created_at"), now_ns)
    total_ms = float(payload.get("total_latency_ms") or 1.0)
    trace_end_ns = max(trace_start_ns + 1_000_000, trace_start_ns + int(total_ms * 1_000_000))

    trace_meta = {
        "trace_id": trace_id,
        "pipeline_id": payload.get("pipeline_id"),
        "config_sha256": payload.get("config_sha256"),
        "dataset_version": payload.get("dataset_version"),
        "eval_version": payload.get("eval_version"),
        "split": payload.get("split"),
        "original_query": payload.get("original_query") or payload.get("query_preview"),
        "prompt_version": payload.get("prompt_version"),
        "prompt_sha256": payload.get("prompt_sha256"),
        "from_cache": payload.get("from_cache"),
        "model_identity": payload.get("model_identity"),
        "completion_status": payload.get("completion_status"),
        "finish_reason": payload.get("finish_reason"),
        "token_usage": payload.get("token_usage"),
        "cost_usd": payload.get("cost_usd"),
        "estimated_production_cost_usd": payload.get("estimated_production_cost_usd"),
        "pricing_assumptions": payload.get("pricing_assumptions"),
        "evaluation_scores": payload.get("evaluation_scores"),
        "provider_events": payload.get("provider_events"),
        "security_flags": payload.get("security_flags"),
    }
    root_attrs = [
        _to_otlp_attr("langfuse.trace.name", str(payload["trace_name"])),
        _to_otlp_attr("langfuse.observation.type", "span"),
        *[
            _to_otlp_attr(f"langfuse.observation.metadata.{k}", v)
            for k, v in trace_meta.items()
            if v is not None
        ],
    ]
    otlp_spans: list[dict[str, Any]] = [
        {
            "traceId": trace_id,
            "spanId": root_span_id,
            "name": str(payload["trace_name"]),
            "kind": 1,
            "startTimeUnixNano": str(trace_start_ns),
            "endTimeUnixNano": str(trace_end_ns),
            "attributes": root_attrs,
        }
    ]

    for idx, sp in enumerate(payload.get("spans", []), start=1):
        sp_start = _iso_to_unix_nano(sp.get("started_at"), trace_start_ns)
        sp_ms = float(sp.get("latency_ms") or 1.0)
        sp_end = max(sp_start + 500_000, sp_start + int(sp_ms * 1_000_000))
        sp_id = str(sp.get("span_id") or "")
        if len(sp_id) != 16:
            sp_id = uuid.uuid5(uuid.NAMESPACE_OID, f"{trace_id}:sp:{idx}").hex[:16]
        sp_meta = {
            "latency_ms": sp.get("latency_ms"),
            "status": sp.get("status"),
            "from_cache": sp.get("from_cache"),
            "attributes": sp.get("attributes"),
            "security_flags": sp.get("security_flags"),
        }
        sp_is_gen = sp.get("stage") == "generation"
        sp_attrs = [
            _to_otlp_attr("langfuse.observation.type", "generation" if sp_is_gen else "span"),
            *[
                _to_otlp_attr(f"langfuse.observation.metadata.{k}", v)
                for k, v in sp_meta.items()
                if v is not None
            ],
        ]
        if sp_is_gen:
            mi = sp.get("model_identity") or {}
            model_name = mi.get("response_model") or mi.get("requested_model")
            if model_name:
                sp_attrs.append(_to_otlp_attr("langfuse.observation.model.name", str(model_name)))
            tu = sp.get("token_usage") or {}
            usage_details = {
                k: int(v)
                for k, v in (
                    ("input", tu.get("prompt_tokens")),
                    ("output", tu.get("completion_tokens")),
                    ("total", tu.get("total_tokens")),
                )
                if v is not None
            }
            if usage_details:
                sp_attrs.append(
                    _to_otlp_attr("langfuse.observation.usage_details", json.dumps(usage_details))
                )
        otlp_spans.append(
            {
                "traceId": trace_id,
                "spanId": sp_id,
                "parentSpanId": root_span_id,
                "name": f"stage:{sp['stage']}",
                "kind": 1,
                "startTimeUnixNano": str(sp_start),
                "endTimeUnixNano": str(sp_end),
                "attributes": sp_attrs,
            }
        )

    return {
        "resourceSpans": [
            {
                "resource": {
                    "attributes": [
                        _to_otlp_attr("service.name", "techassist-rag"),
                    ]
                },
                "scopeSpans": [
                    {
                        "scope": {"name": "techassist.observability", "version": "1.0.0"},
                        "spans": otlp_spans,
                    }
                ],
            }
        ]
    }


def _peak_rss_mib() -> float:
    return round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 2)


def load_observability_config(path: Path | str = Path("configs/observability.v1.yaml")) -> ObservabilityConfig:
    """Load and validate frozen observability configuration."""
    raw = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    return ObservabilityConfig.model_validate(raw)


class ObservabilityEnvSettings(BaseSettings):
    """Loads optional Langfuse credentials safely from environment/.env without exposing values."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    langfuse_host: str | None = Field(default=None)
    langfuse_base_url: str | None = Field(default=None)
    langfuse_public_key: SecretStr | None = Field(default=None)
    langfuse_secret_key: SecretStr | None = Field(default=None)


class SafeCallbackProxy(BaseCallbackHandler):
    """Wraps a LangChain callback handler so callback exceptions never break RAG generation."""

    def __init__(self, inner: BaseCallbackHandler, errors_out: list[str]) -> None:
        super().__init__()
        self._inner = inner
        self._errors_out = errors_out

    def _safe(self, method: str, *args: Any, **kwargs: Any) -> Any:
        fn = getattr(self._inner, method, None)
        if fn is None:
            return None
        try:
            return fn(*args, **kwargs)
        except Exception as exc:  # noqa: BLE001
            self._errors_out.append(f"LangChain callback '{method}' error: {type(exc).__name__}: {exc}")
            return None

    def on_llm_start(self, *args: Any, **kwargs: Any) -> Any:
        return self._safe("on_llm_start", *args, **kwargs)

    def on_chat_model_start(self, *args: Any, **kwargs: Any) -> Any:
        return self._safe("on_chat_model_start", *args, **kwargs)

    def on_llm_end(self, *args: Any, **kwargs: Any) -> Any:
        return self._safe("on_llm_end", *args, **kwargs)

    def on_llm_error(self, *args: Any, **kwargs: Any) -> Any:
        return self._safe("on_llm_error", *args, **kwargs)

    def on_chain_start(self, *args: Any, **kwargs: Any) -> Any:
        return self._safe("on_chain_start", *args, **kwargs)

    def on_chain_end(self, *args: Any, **kwargs: Any) -> Any:
        return self._safe("on_chain_end", *args, **kwargs)

    def on_chain_error(self, *args: Any, **kwargs: Any) -> Any:
        return self._safe("on_chain_error", *args, **kwargs)

    def on_retriever_start(self, *args: Any, **kwargs: Any) -> Any:
        return self._safe("on_retriever_start", *args, **kwargs)

    def on_retriever_end(self, *args: Any, **kwargs: Any) -> Any:
        return self._safe("on_retriever_end", *args, **kwargs)

    def on_retriever_error(self, *args: Any, **kwargs: Any) -> Any:
        return self._safe("on_retriever_error", *args, **kwargs)


class LocalJSONLTraceSink:
    """Canonical structured JSONL trace sink with secret sanitization."""

    def __init__(self, path: Path | str, sanitizer: TraceSanitizer) -> None:
        self.path = Path(path)
        self.sanitizer = sanitizer

    def write(self, trace: TraceRecord) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        clean_dict = self.sanitizer.sanitize_value(trace.model_dump())
        with self.path.open("a", encoding="utf-8") as fh:
            import json

            fh.write(json.dumps(clean_dict, ensure_ascii=False) + "\n")
            fh.flush()
            os.fsync(fh.fileno())


class LangfuseBridge:
    """Optional hosted Langfuse connector enforcing isolation, timeout, and held-out masking."""

    def __init__(
        self,
        cfg: ObservabilityConfig,
        sanitizer: TraceSanitizer,
        *,
        env_settings: ObservabilityEnvSettings | None = None,
        client_override: Any | None = None,
        callback_override: BaseCallbackHandler | None = None,
    ) -> None:
        self.cfg = cfg
        self.sanitizer = sanitizer
        self._env = env_settings or ObservabilityEnvSettings()
        self._client: Any | None = client_override
        self._public_key: str | None = None
        self._secret_key: str | None = None
        self._callback_override = callback_override
        self.status = "disabled_by_config"
        self.init_error: str | None = None
        self.resolved_host: str | None = None

        if client_override is not None:
            self.status = "active_override"
            return

        if not cfg.langfuse.enabled or cfg.langfuse.mode == "disabled":
            self.status = "disabled_by_config"
            return

        pub = self._env.langfuse_public_key.get_secret_value().strip() if self._env.langfuse_public_key else ""
        sec = self._env.langfuse_secret_key.get_secret_value().strip() if self._env.langfuse_secret_key else ""
        host = (
            self._env.langfuse_host
            or self._env.langfuse_base_url
            or "https://cloud.langfuse.com"
        ).strip()
        self.resolved_host: str | None = host

        if not pub or not sec:
            self.status = "disabled_no_credentials"
            return

        # Never allow self-hosted local URL if self_hosted_enabled=False.
        if not cfg.langfuse.self_hosted_enabled and any(
            local_tok in host.lower() for local_tok in ("localhost", "127.0.0.1", "0.0.0.0")
        ):
            self.status = "disabled_self_hosted_prohibited"
            return

        try:
            from langfuse import Langfuse

            client = Langfuse(
                public_key=pub,
                secret_key=sec,
                base_url=host,
                host=host,
                timeout=int(cfg.langfuse.timeout_s),
                mask=sanitizer.hosted_mask,
            )
            if not client.auth_check():
                self.status = "disabled_auth_failed"
                client.shutdown()
                return
            self._client = client
            self._public_key = pub
            self._secret_key = sec
            self.status = "active_hosted"
        except Exception as exc:  # noqa: BLE001
            self.status = "disabled_auth_failed"
            self.init_error = f"{type(exc).__name__}: {exc}"
            self._client = None

    def get_langchain_callbacks(
        self, errors_out: list[str], *, trace_id: str
    ) -> list[BaseCallbackHandler]:
        """Return Langfuse LangChain CallbackHandler wrapped for zero-impact fault isolation."""
        if self._callback_override is not None:
            return [SafeCallbackProxy(self._callback_override, errors_out)]
        if self._client is None or self.status not in {"active_hosted", "active_override"}:
            return []
        try:
            from langfuse.langchain import CallbackHandler

            handler = CallbackHandler(
                public_key=self._public_key,
                update_trace=False,
                trace_context={"trace_id": trace_id},
            )
            return [SafeCallbackProxy(handler, errors_out)]
        except Exception as exc:  # noqa: BLE001
            errors_out.append(f"Langfuse CallbackHandler init failed: {type(exc).__name__}: {exc}")
            return []

    def record_trace_safely(self, trace: TraceRecord, errors_out: list[str]) -> None:
        """Export sanitized stage spans to Langfuse without ever raising on remote failures."""
        if self._client is None:
            return
        try:
            payload = self.sanitizer.sanitize_value(trace.model_dump())
            if self.cfg.langfuse.redact_held_out_references:
                payload = redact_held_out_payload(payload, force_for_hosted=True)

            # Hosted Langfuse Cloud v4 ingests live spans deterministically via OTLP/HTTP JSON.
            if (
                self.status == "active_hosted"
                and self.resolved_host
                and self._public_key
                and self._secret_key
            ):
                otlp_body = _build_otlp_trace_payload(payload)
                resp = httpx.post(
                    f"{self.resolved_host.rstrip('/')}/api/public/otel/v1/traces",
                    json=otlp_body,
                    auth=(self._public_key, self._secret_key),
                    timeout=float(self.cfg.langfuse.timeout_s),
                )
                if resp.status_code >= 400:
                    errors_out.append(
                        f"Langfuse OTLP export HTTP {resp.status_code}: {resp.text[:200]}"
                    )
                return

            span_kwargs: dict[str, Any] = {
                "name": payload["trace_name"],
                "metadata": {
                    "trace_id": payload["trace_id"],
                    "pipeline_id": payload.get("pipeline_id"),
                    "config_sha256": payload.get("config_sha256"),
                    "dataset_version": payload.get("dataset_version"),
                    "eval_version": payload.get("eval_version"),
                    "split": payload.get("split"),
                    "from_cache": payload.get("from_cache"),
                    "model_identity": payload.get("model_identity"),
                    "completion_status": payload.get("completion_status"),
                    "finish_reason": payload.get("finish_reason"),
                    "token_usage": payload.get("token_usage"),
                    "cost_usd": payload.get("cost_usd"),
                    "security_flags": payload.get("security_flags"),
                },
            }
            try:
                sig = inspect.signature(self._client.start_as_current_span)
                if "trace_context" in sig.parameters or any(
                    p.kind == inspect.Parameter.VAR_KEYWORD for p in sig.parameters.values()
                ):
                    span_kwargs["trace_context"] = {"trace_id": payload["trace_id"]}
            except (TypeError, ValueError):
                pass

            with self._client.start_as_current_span(**span_kwargs):
                for sp in payload.get("spans", []):
                    with self._client.start_as_current_span(
                        name=f"stage:{sp['stage']}",
                        metadata={
                            "latency_ms": sp["latency_ms"],
                            "status": sp["status"],
                            "from_cache": sp.get("from_cache"),
                            "attributes": sp.get("attributes"),
                            "security_flags": sp.get("security_flags"),
                        },
                    ):
                        pass
            self._client.flush()
        except Exception as exc:  # noqa: BLE001
            errors_out.append(f"Langfuse export failed: {type(exc).__name__}: {exc}")

    def record_scores_safely(
        self,
        *,
        trace_id: str,
        scores: dict[str, float | str],
        errors_out: list[str],
        comment: str | None = None,
    ) -> list[str]:
        """Export evaluation scores to Langfuse without ever raising on remote failures."""
        if self._client is None or not scores:
            return []
        ingested: list[str] = []
        try:
            clean_scores = self.sanitizer.sanitize_value(scores)
            if (
                self.status == "active_hosted"
                and self.resolved_host
                and self._public_key
                and self._secret_key
            ):
                url = f"{self.resolved_host.rstrip('/')}/api/public/scores"
                for name, val in clean_scores.items():
                    is_num = isinstance(val, (int, float)) and not isinstance(val, bool)
                    body: dict[str, Any] = {
                        "traceId": trace_id,
                        "name": str(name),
                        "value": float(val) if is_num else str(val),
                        "dataType": "NUMERIC" if is_num else "CATEGORICAL",
                    }
                    if comment:
                        body["comment"] = comment
                    resp = httpx.post(
                        url,
                        json=body,
                        auth=(self._public_key, self._secret_key),
                        timeout=float(self.cfg.langfuse.timeout_s),
                    )
                    if resp.status_code >= 400:
                        errors_out.append(
                            f"Langfuse score '{name}' HTTP {resp.status_code}: {resp.text[:200]}"
                        )
                    else:
                        ingested.append(str(name))
                return ingested

            if self.status == "active_override" and hasattr(self._client, "create_score"):
                for name, val in clean_scores.items():
                    self._client.create_score(
                        trace_id=trace_id,
                        name=str(name),
                        value=val,
                        comment=comment,
                    )
                    ingested.append(str(name))
        except Exception as exc:  # noqa: BLE001
            errors_out.append(f"Langfuse score export failed: {type(exc).__name__}: {exc}")
        return ingested


class TraceSession:
    """Mutable per-request trace collector capturing all RAG and evaluation stages."""

    def __init__(
        self,
        *,
        manager: RAGObservabilityManager,
        trace_name: str,
        pipeline_id: str | None = None,
        config_sha256: str | None = None,
        dataset_version: str | None = None,
        eval_version: str | None = None,
        split: str | None = None,
        query_preview: str = "",
        original_query: str | None = None,
        prompt_version: str | None = None,
        prompt_sha256: str | None = None,
        pricing_assumptions: dict[str, Any] | None = None,
    ) -> None:
        self._manager = manager
        self.trace_id = uuid.uuid4().hex
        self.trace_name = trace_name
        self.pipeline_id = pipeline_id
        self.config_sha256 = config_sha256
        self.dataset_version = dataset_version or manager.config.dataset_version
        self.eval_version = eval_version or manager.config.eval_version
        self.split = split
        self.original_query = original_query if original_query is not None else query_preview
        self.query_preview = (query_preview or self.original_query)[:160]
        self.prompt_version = prompt_version
        self.prompt_sha256 = prompt_sha256
        self._start_perf = time.perf_counter()
        self.created_at = _utc_now()
        self.spans: list[StageSpanRecord] = []
        self.errors: list[str] = []
        self.security_flags: list[dict[str, str]] = []
        self.model_identity: dict[str, Any] = {}
        self.completion_status: str | None = None
        self.finish_reason: str | None = None
        self.token_usage: dict[str, Any] = {}
        self.cost_usd: float = 0.0
        self.estimated_production_cost_usd: float | None = None
        self.pricing_assumptions: dict[str, Any] = dict(pricing_assumptions or {})
        self.evaluation_scores: dict[str, float | str] = {}
        self.provider_events: list[dict[str, Any]] = []
        self.from_cache: bool = False

    def record_provider_event(
        self,
        event_type: str,
        *,
        detail: str,
        attempt: int | None = None,
        sleep_s: float | None = None,
        checkpoint_resumed: bool = False,
    ) -> None:
        """Record provider errors, retries, cooldowns, or checkpoint resumptions."""
        ev: dict[str, Any] = {
            "timestamp": _utc_now(),
            "event_type": event_type,
            "detail": detail,
            "checkpoint_resumed": checkpoint_resumed,
        }
        if attempt is not None:
            ev["attempt"] = attempt
        if sleep_s is not None:
            ev["sleep_s"] = sleep_s
        self.provider_events.append(ev)

    def set_evaluation_scores(self, scores: dict[str, float | str]) -> None:
        """Attach evaluation scores to be persisted locally and ingested into Langfuse."""
        self.evaluation_scores.update(scores)

    def set_estimated_production_cost(
        self,
        cost_usd: float,
        pricing_assumptions: dict[str, Any],
    ) -> None:
        """Attach estimated paid-production inference cost and explicit pricing assumptions."""
        self.estimated_production_cost_usd = round(float(cost_usd), 6)
        self.pricing_assumptions = dict(pricing_assumptions)

    def get_langchain_callbacks(self) -> list[BaseCallbackHandler]:
        """Get fault-isolated LangChain callbacks tied to this trace."""
        return self._manager.langfuse.get_langchain_callbacks(
            self.errors, trace_id=self.trace_id
        )

    def add_stage_span(
        self,
        *,
        stage: TraceStage,
        latency_ms: float,
        started_at: str | None = None,
        ended_at: str | None = None,
        status: str = "ok",
        from_cache: bool = False,
        model_identity: dict[str, Any] | None = None,
        completion_status: str | None = None,
        finish_reason: str | None = None,
        token_usage: dict[str, Any] | None = None,
        cost_usd: float = 0.0,
        security_flags: list[dict[str, str]] | None = None,
        attributes: dict[str, Any] | None = None,
        error: str | None = None,
    ) -> StageSpanRecord:
        now = _utc_now()
        flags = security_flags or []
        if flags:
            self.security_flags.extend(flags)
        if from_cache:
            self.from_cache = True
        if model_identity:
            self.model_identity = dict(model_identity)
        if completion_status is not None:
            self.completion_status = completion_status
        if finish_reason is not None:
            self.finish_reason = finish_reason
        if token_usage:
            self.token_usage = dict(token_usage)
        self.cost_usd += float(cost_usd)

        span = StageSpanRecord(
            trace_id=self.trace_id,
            span_id=uuid.uuid4().hex[:16],
            stage=stage,
            started_at=started_at or now,
            ended_at=ended_at or now,
            latency_ms=round(float(latency_ms), 2),
            peak_rss_mib=_peak_rss_mib(),
            status=status,  # type: ignore[arg-type]
            pipeline_id=self.pipeline_id,
            config_sha256=self.config_sha256,
            dataset_version=self.dataset_version,
            eval_version=self.eval_version,
            from_cache=from_cache,
            model_identity=model_identity or {},
            completion_status=completion_status,
            finish_reason=finish_reason,
            token_usage=token_usage or {},
            cost_usd=cost_usd,
            security_flags=flags,
            attributes=attributes or {},
            error=error,
        )
        self.spans.append(span)
        return span

    def finish(self) -> TraceRecord:
        """Finalize trace, write canonical local JSONL, and mirror safely to Langfuse."""
        total_ms = round((time.perf_counter() - self._start_perf) * 1000.0, 2)
        if self._manager.langfuse.init_error:
            self.errors.append(f"Langfuse init: {self._manager.langfuse.init_error}")
        record = TraceRecord(
            trace_id=self.trace_id,
            observability_version=self._manager.config.observability_version,
            trace_name=self.trace_name,
            pipeline_id=self.pipeline_id,
            config_sha256=self.config_sha256,
            dataset_version=self.dataset_version,
            eval_version=self.eval_version,
            split=self.split,
            query_preview=self.query_preview,
            original_query=self.original_query,
            prompt_version=self.prompt_version,
            prompt_sha256=self.prompt_sha256,
            from_cache=self.from_cache,
            model_identity=self.model_identity,
            completion_status=self.completion_status,
            finish_reason=self.finish_reason,
            token_usage=self.token_usage,
            cost_usd=round(self.cost_usd, 6),
            estimated_production_cost_usd=self.estimated_production_cost_usd,
            pricing_assumptions=self.pricing_assumptions,
            evaluation_scores=self.evaluation_scores,
            provider_events=self.provider_events,
            total_latency_ms=total_ms,
            peak_rss_mib=_peak_rss_mib(),
            security_flags=self.security_flags,
            spans=self.spans,
            observability_backend_status=self._manager.langfuse.status,
            observability_errors=list(self.errors),
            created_at=self.created_at,
        )
        # Persist before optional network I/O so remote timeouts cannot lose the local trace.
        try:
            if self._manager.config.local_jsonl.enabled:
                self._manager.local_sink.write(record)
        except Exception as exc:  # noqa: BLE001
            record.observability_errors.append(
                f"LocalJSONL write failed: {type(exc).__name__}: {exc}"
            )
        self._manager.langfuse.record_trace_safely(record, record.observability_errors)
        if record.evaluation_scores:
            self._manager.langfuse.record_scores_safely(
                trace_id=record.trace_id,
                scores=record.evaluation_scores,
                errors_out=record.observability_errors,
            )
        return record


class RAGObservabilityManager:
    """Unified observability facade coordinating canonical JSONL and optional hosted Langfuse."""

    def __init__(
        self,
        config: ObservabilityConfig | None = None,
        *,
        repo_root: Path | None = None,
        sanitizer: TraceSanitizer | None = None,
        langfuse_client_override: Any | None = None,
        langfuse_callback_override: BaseCallbackHandler | None = None,
        trace_path_override: Path | str | None = None,
    ) -> None:
        self.repo_root = (repo_root or Path.cwd()).resolve()
        self.config = config or ObservabilityConfig()
        self.sanitizer = sanitizer or TraceSanitizer()

        raw_path = Path(trace_path_override or self.config.local_jsonl.trace_path)
        trace_abs = raw_path if raw_path.is_absolute() else (self.repo_root / raw_path)
        self.local_sink = LocalJSONLTraceSink(trace_abs, self.sanitizer)
        self.langfuse = LangfuseBridge(
            self.config,
            self.sanitizer,
            client_override=langfuse_client_override,
            callback_override=langfuse_callback_override,
        )

    @classmethod
    def from_yaml(
        cls,
        config_path: Path | str = Path("configs/observability.v1.yaml"),
        *,
        repo_root: Path | None = None,
        trace_path_override: Path | str | None = None,
    ) -> RAGObservabilityManager:
        """Build observability manager directly from configs/observability.v1.yaml."""
        root = (repo_root or Path.cwd()).resolve()
        p = Path(config_path)
        cfg = load_observability_config(p if p.is_absolute() else (root / p))
        return cls(cfg, repo_root=root, trace_path_override=trace_path_override)

    def start_trace(
        self,
        *,
        trace_name: str,
        pipeline_id: str | None = None,
        config_sha256: str | None = None,
        dataset_version: str | None = None,
        eval_version: str | None = None,
        split: str | None = None,
        query_preview: str = "",
        original_query: str | None = None,
        prompt_version: str | None = None,
        prompt_sha256: str | None = None,
        pricing_assumptions: dict[str, Any] | None = None,
    ) -> TraceSession:
        """Start a stage-instrumented trace session."""
        return TraceSession(
            manager=self,
            trace_name=trace_name,
            pipeline_id=pipeline_id,
            config_sha256=config_sha256,
            dataset_version=dataset_version,
            eval_version=eval_version,
            split=split,
            query_preview=query_preview,
            original_query=original_query,
            prompt_version=prompt_version,
            prompt_sha256=prompt_sha256,
            pricing_assumptions=pricing_assumptions,
        )
