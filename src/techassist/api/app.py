"""FastAPI application factory with V0/V1 QA endpoint, corpus discovery, and OpenAPI docs."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from fastapi import FastAPI, Request, Response, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from techassist import __version__
from techassist.api.guardrails import (
    CostBudgetTracker,
    InteractiveResponseCache,
    PaidInferenceBlockedError,
    SlidingWindowRateLimiter,
    check_auth,
    sanitize_user_question,
)
from techassist.api.schemas import (
    AskRequest,
    AskResponse,
    CorporaResponse,
    ErrorDetailResponse,
)
from techassist.api.service import (
    BenchmarkOverrideForbiddenError,
    CollectionUnavailableError,
    CorpusIsolationViolationError,
    EmptyGenerationError,
    HeldOutProtectionError,
    RAGService,
    UngroundedGenerationError,
)
from techassist.chunking.chunker import EmbeddingTruncationError
from techassist.config import Settings, get_settings
from techassist.llm.adapter import (
    ModelPinViolationError,
    ProviderTimeoutError,
    ProviderUnavailableError,
    RateLimitExhaustedError,
)
from techassist.rag.pipeline import load_baseline_config
from techassist.rag.prompts import config_sha256

OPENAPI_TAGS = [
    {"name": "system", "description": "Service health and frozen baseline configuration discovery."},
    {"name": "qa", "description": "Grounded V0/V1 RAG question answering with verifiable citations."},
]


class HealthResponse(BaseModel):
    """Service health response payload."""

    status: str
    service: str
    version: str
    env: str


def _error_json(
    *,
    http_status: int,
    error_code: str,
    message: str,
    req: AskRequest | None = None,
    retryable: bool = False,
) -> JSONResponse:
    payload = ErrorDetailResponse(
        error_code=error_code,
        message=message,
        pipeline_id=req.pipeline_id if req is not None else None,
        corpus_id=req.corpus_id if req is not None else None,
        retryable=retryable,
    )
    return JSONResponse(status_code=http_status, content=payload.model_dump())


def create_app(
    settings: Settings | None = None,
    *,
    rag_service: RAGService | None = None,
    allow_legacy_pipelines: bool = False,
) -> FastAPI:
    """Create the FastAPI application serving the consolidated final v4_large pipeline.

    Legacy V0/V1/V1.2/V2/V3 pipelines are retired from the public API (HTTP 400
    ``legacy_pipeline_retired``) and preserved in Git tag ``freeze/task-final-01``.
    ``allow_legacy_pipelines=True`` is reserved strictly for historical replay tests.
    """
    cfg = settings if settings is not None else get_settings()
    service = rag_service if rag_service is not None else RAGService()
    expected_api_key = cfg.techassist_api_key.get_secret_value().strip() if cfg.techassist_api_key else None
    rate_limiter = SlidingWindowRateLimiter(max_requests_per_minute=cfg.techassist_rate_limit_rpm)
    response_cache = InteractiveResponseCache(
        enabled=cfg.techassist_response_cache_enabled,
        ttl_s=cfg.techassist_response_cache_ttl_s,
        max_entries=cfg.techassist_response_cache_max_entries,
    )
    cost_tracker = CostBudgetTracker(
        max_daily_cost_usd=cfg.techassist_max_daily_cost_usd,
        max_daily_voyage_tokens=cfg.techassist_max_daily_voyage_tokens,
    )
    protected_paths = frozenset({"/ask", "/stats", "/configs"})

    application = FastAPI(
        title="TechAssist AI",
        description=(
            "Evaluation-driven enterprise technical support RAG API defaulting to v4_large unified "
            "global retrieval (voyage-4-large + shared enhanced BM25 + single global RRF + post-gen "
            "verifier) with strict corpus isolation, held-out protection, pinned free-tier LLM "
            "identity, preventive zero-paid controls, and end-to-end observability."
        ),
        version=__version__,
        openapi_tags=OPENAPI_TAGS,
    )

    def _apply_sec_headers(resp: Response, path: str) -> Response:
        resp.headers.setdefault("X-Content-Type-Options", "nosniff")
        resp.headers.setdefault("X-Frame-Options", "DENY")
        resp.headers.setdefault("Referrer-Policy", "no-referrer")
        resp.headers.setdefault("Permissions-Policy", "geolocation=(), microphone=(), camera=()")
        if path in protected_paths:
            resp.headers["Cache-Control"] = "no-store"
        return resp

    @application.middleware("http")
    async def security_and_body_limit_middleware(request: Request, call_next: Any) -> Response:
        path = request.url.path
        if path in protected_paths:
            ok, auth_status, auth_code, auth_msg = check_auth(
                expected_api_key,
                env_name=cfg.techassist_env,
                x_api_key=request.headers.get("x-api-key"),
                authorization=request.headers.get("authorization"),
            )
            if not ok:
                return _apply_sec_headers(
                    _error_json(http_status=auth_status, error_code=auth_code, message=auth_msg),
                    path,
                )

        content_length = request.headers.get("content-length")
        if content_length is not None:
            try:
                cl_val = int(content_length)
            except ValueError:
                return _apply_sec_headers(
                    _error_json(
                        http_status=status.HTTP_400_BAD_REQUEST,
                        error_code="malformed_content_length",
                        message="Content-Length header must be a valid integer.",
                    ),
                    path,
                )
            if cl_val < 0:
                return _apply_sec_headers(
                    _error_json(
                        http_status=status.HTTP_400_BAD_REQUEST,
                        error_code="malformed_content_length",
                        message="Content-Length header must be non-negative.",
                    ),
                    path,
                )
            if cl_val > cfg.techassist_max_request_bytes:
                return _apply_sec_headers(
                    _error_json(
                        http_status=status.HTTP_413_CONTENT_TOO_LARGE,
                        error_code="payload_too_large",
                        message=f"Request body exceeds maximum allowed size ({cfg.techassist_max_request_bytes} bytes).",
                    ),
                    path,
                )

        # Enforce streamed byte limit for chunked/spoofed requests lacking accurate Content-Length.
        if request.method in {"POST", "PUT", "PATCH"}:
            chunks: list[bytes] = []
            total = 0
            while True:
                msg = await request.receive()
                if msg.get("type") != "http.request":
                    break
                body_part = msg.get("body", b"") or b""
                total += len(body_part)
                if total > cfg.techassist_max_request_bytes:
                    return _apply_sec_headers(
                        _error_json(
                            http_status=status.HTTP_413_CONTENT_TOO_LARGE,
                            error_code="payload_too_large",
                            message=f"Request body exceeds maximum allowed size ({cfg.techassist_max_request_bytes} bytes).",
                        ),
                        path,
                    )
                chunks.append(body_part)
                if not msg.get("more_body", False):
                    break
            full_body = b"".join(chunks)
            sent = False

            async def _replay_receive() -> dict[str, Any]:
                nonlocal sent
                if not sent:
                    sent = True
                    return {"type": "http.request", "body": full_body, "more_body": False}
                return {"type": "http.disconnect"}

            request._receive = _replay_receive  # type: ignore[attr-defined]

        response: Response = await call_next(request)
        return _apply_sec_headers(response, path)

    @application.get("/health", response_model=HealthResponse, tags=["system"])
    def health() -> HealthResponse:
        """Return service readiness metadata (zero credentials exposed)."""
        return HealthResponse(
            status="ok",
            service="techassist",
            version=__version__,
            env=cfg.techassist_env,
        )

    @application.get("/configs", tags=["system"])
    def list_frozen_configs() -> dict[str, Any]:
        """Inspect the active final v4_large configuration anchor and archive reference."""
        out: dict[str, Any] = {}
        rels = (
            ("configs/v0_naive.yaml", "configs/v1_baseline.yaml", "configs/v1.2_fixed.yaml", "configs/v2_doc2.yaml")
            if allow_legacy_pipelines
            else ("configs/v2_doc2.yaml",)
        )
        for rel in rels:
            p = service.repo_root / rel
            if not p.is_file():
                p = Path(rel)
            if p.is_file():
                loaded = load_baseline_config(p)
                key_name = loaded.pipeline_id if allow_legacy_pipelines else "v4_large"
                out[key_name] = {
                    "config_path": rel,
                    "config_version": loaded.config_version,
                    "config_sha256": config_sha256(loaded.model_dump()),
                    "frozen": loaded.frozen,
                    "dataset_version": loaded.dataset_version,
                    "chunking": loaded.chunking.model_dump(),
                    "retrieval": loaded.retrieval.model_dump(),
                    "embedding": loaded.embedding.model_dump(),
                }
        return {
            "active_pipeline": "v4_large",
            "legacy_pipelines_status": "enabled_for_replay" if allow_legacy_pipelines else "retired_archived_at_git_tag_freeze/task-final-01",
            "configs": out,
        }

    @application.get("/corpora", response_model=CorporaResponse, tags=["system"])
    def list_corpora() -> CorporaResponse:
        """List isolated knowledge corpora and their locked benchmark suite mappings."""
        return service.list_corpora()

    @application.get("/stats", tags=["system"])
    def runtime_stats() -> dict[str, Any]:
        """Return cache efficiency, rate-limiter, privacy mode, and daily spend counters (zero credentials)."""
        from techassist.observability.privacy import get_privacy_status

        return {
            "rate_limiter": rate_limiter.stats(),
            "response_cache": response_cache.stats(),
            "cost_budget": cost_tracker.stats(),
            "privacy": get_privacy_status(),
        }

    @application.post(
        "/ask",
        response_model=AskResponse,
        tags=["qa"],
        summary="Answer a technical support question using frozen V0 or V1 RAG",
        responses={
            status.HTTP_400_BAD_REQUEST: {
                "model": ErrorDetailResponse,
                "description": "Corpus isolation violation or held-out access blocked.",
            },
            status.HTTP_429_TOO_MANY_REQUESTS: {
                "model": ErrorDetailResponse,
                "description": "Pinned model rate-limit exhausted with zero silent fallback.",
            },
            status.HTTP_502_BAD_GATEWAY: {
                "model": ErrorDetailResponse,
                "description": "Model pin violation or empty LLM response.",
            },
            status.HTTP_503_SERVICE_UNAVAILABLE: {
                "model": ErrorDetailResponse,
                "description": "Qdrant unreachable or target corpus collection missing.",
            },
        },
    )
    def ask_question(payload: AskRequest, request: Request, response: Response) -> AskResponse | JSONResponse:
        """Execute the consolidated v4_large RAG pipeline (or legacy replay if explicitly enabled)."""
        if not allow_legacy_pipelines and payload.pipeline_id != "v4_large":
            return _error_json(
                http_status=status.HTTP_400_BAD_REQUEST,
                error_code="legacy_pipeline_retired",
                message=(
                    f"Pipeline '{payload.pipeline_id}' is retired from the public API. "
                    "Use 'v4_large' (default); historical pipelines are archived at Git tag 'freeze/task-final-01'."
                ),
                req=payload,
                retryable=False,
            )
        client_ip = request.client.host if request.client else "unknown"
        allowed, retry_after = rate_limiter.allow(client_ip)
        if not allowed:
            err = _error_json(
                http_status=status.HTTP_429_TOO_MANY_REQUESTS,
                error_code="api_rate_limit_exceeded",
                message="Too many requests. Please wait before retrying.",
                req=payload,
                retryable=True,
            )
            err.headers["Retry-After"] = str(retry_after)
            return err

        # Preventive zero-paid-inference check BEFORE any outbound HTTP call.
        est_voyage_toks = max(1, len(payload.question) // 4 + 8) if payload.pipeline_id == "v4_large" else 0
        if not cost_tracker.allow(estimated_cost_usd=0.0, estimated_voyage_tokens=est_voyage_toks):
            return _error_json(
                http_status=status.HTTP_429_TOO_MANY_REQUESTS,
                error_code="cost_budget_exceeded",
                message="Daily spend or free-tier token ceiling reached; refusing further external calls.",
                req=payload,
                retryable=False,
            )
        if hasattr(service, "enforce_zero_paid_policy"):
            try:
                service.enforce_zero_paid_policy(max_daily_cost_usd=cfg.techassist_max_daily_cost_usd)
            except PaidInferenceBlockedError as exc:
                return _error_json(
                    http_status=status.HTTP_403_FORBIDDEN,
                    error_code="paid_inference_blocked",
                    message=str(exc),
                    req=payload,
                    retryable=False,
                )

        cleaned_q, user_sec_flags = sanitize_user_question(payload.question)
        if len(cleaned_q) < 3:
            return _error_json(
                http_status=status.HTTP_400_BAD_REQUEST,
                error_code="invalid_question",
                message="Question must contain at least 3 valid characters after sanitization.",
                req=payload,
            )
        # Deterministically block high-confidence direct user-side injection/exfiltration BEFORE LLM I/O.
        blocking_rules = {"instruction_override", "system_prompt_exfiltration", "credential_exfiltration"}
        hit_blocking = [f["rule"] for f in user_sec_flags if f.get("rule") in blocking_rules]
        if hit_blocking:
            return _error_json(
                http_status=status.HTTP_400_BAD_REQUEST,
                error_code="prompt_injection_blocked",
                message=f"Request rejected by input security guardrail ({', '.join(sorted(set(hit_blocking)))}).",
                req=payload,
                retryable=False,
            )
        # Redact PII/credentials BEFORE cache lookup, external embedding, or LLM calls.
        from techassist.observability.privacy import redact_sensitive_text

        safe_q = redact_sensitive_text(cleaned_q)
        if safe_q != payload.question:
            payload = payload.model_copy(update={"question": safe_q})

        cache_meta: dict[str, str] = {}
        if hasattr(service, "cache_identity"):
            try:
                raw_meta = service.cache_identity(payload)
                if isinstance(raw_meta, dict):
                    cache_meta = raw_meta
            except (
                HeldOutProtectionError,
                CorpusIsolationViolationError,
                BenchmarkOverrideForbiddenError,
                ValueError,
                KeyError,
            ):
                cache_meta = {}

        bypass_cache = request.headers.get("x-techassist-no-cache") == "1"
        if not bypass_cache and not user_sec_flags and cache_meta:
            cached_resp = response_cache.get(payload, **cache_meta)
            if cached_resp is not None:
                response.headers["X-TechAssist-Cache"] = "HIT"
                return cached_resp

        try:
            ans = service.answer(payload)
        except PaidInferenceBlockedError as exc:
            return _error_json(
                http_status=status.HTTP_403_FORBIDDEN,
                error_code="paid_inference_blocked",
                message=str(exc),
                req=payload,
                retryable=False,
            )
        except HeldOutProtectionError as exc:
            return _error_json(
                http_status=status.HTTP_400_BAD_REQUEST,
                error_code="held_out_locked",
                message=str(exc),
                req=payload,
            )
        except CorpusIsolationViolationError as exc:
            return _error_json(
                http_status=status.HTTP_400_BAD_REQUEST,
                error_code="corpus_isolation_violation",
                message=str(exc),
                req=payload,
            )
        except BenchmarkOverrideForbiddenError as exc:
            return _error_json(
                http_status=status.HTTP_400_BAD_REQUEST,
                error_code="benchmark_override_forbidden",
                message=str(exc),
                req=payload,
            )
        except EmbeddingTruncationError:
            return _error_json(http_status=400, error_code="query_token_limit",
                               message="Question exceeds the embedding token limit.", req=payload)
        except ProviderTimeoutError:
            return _error_json(http_status=504, error_code="provider_timeout",
                               message="The model provider timed out.", req=payload, retryable=True)
        except ProviderUnavailableError:
            return _error_json(http_status=502, error_code="provider_unavailable",
                               message="The model provider could not complete the request.", req=payload,
                               retryable=True)
        except RateLimitExhaustedError:
            return _error_json(
                http_status=status.HTTP_429_TOO_MANY_REQUESTS,
                error_code="rate_limit_exhausted",
                message="The pinned model provider rate limit was exhausted.",
                req=payload,
                retryable=True,
            )
        except ModelPinViolationError as exc:
            return _error_json(
                http_status=status.HTTP_502_BAD_GATEWAY,
                error_code="model_pin_violation",
                message=str(exc),
                req=payload,
            )
        except UngroundedGenerationError as exc:
            return _error_json(
                http_status=status.HTTP_502_BAD_GATEWAY,
                error_code="ungrounded_generation",
                message=str(exc),
                req=payload,
            )
        except EmptyGenerationError as exc:
            return _error_json(
                http_status=status.HTTP_502_BAD_GATEWAY,
                error_code="empty_generation",
                message=str(exc),
                req=payload,
                retryable=True,
            )
        except CollectionUnavailableError as exc:
            return _error_json(
                http_status=status.HTTP_503_SERVICE_UNAVAILABLE,
                error_code=exc.error_code,
                message=str(exc),
                req=payload,
                retryable=True,
            )

        # Redact any PII/secrets in generated answer BEFORE returning or caching.
        safe_answer = redact_sensitive_text(ans.answer)
        if safe_answer != ans.answer:
            ans = ans.model_copy(update={"answer": safe_answer})
        if user_sec_flags:
            ans.security_flags.extend(user_sec_flags)
            ans.warnings.append(
                f"Prompt-injection indicator(s) detected in user question ({len(user_sec_flags)} flag(s))."
            )
        cost_tracker.record(ans.model_identity.cost_usd, voyage_tokens=est_voyage_toks)
        if not bypass_cache and not user_sec_flags and cache_meta:
            response_cache.put(payload, ans, **cache_meta)
        response.headers["X-TechAssist-Cache"] = "MISS"
        return ans

    return application


app = create_app()
