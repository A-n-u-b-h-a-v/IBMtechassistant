"""LangChain-backed pinned OpenAI-compatible chat adapter with zero silent fallback."""

from __future__ import annotations

import time
from collections.abc import Callable, Sequence
from typing import Any

from langchain_core.messages import AIMessage, BaseMessage
from langchain_openai import ChatOpenAI
from openai import APIConnectionError, APIStatusError, APITimeoutError, RateLimitError

from techassist.llm.models import LLMCallRecord, LLMPinConfig


class ModelPinViolationError(RuntimeError):
    """Raised when a gateway omits or silently substitutes a different model."""


class RateLimitExhaustedError(RuntimeError):
    """Raised when retries for the pinned model are exhausted without fallback."""


class ProviderUnavailableError(RuntimeError):
    """Pinned provider could not complete the request."""


class ProviderTimeoutError(ProviderUnavailableError):
    """Pinned provider timed out."""


def _extract_response_model(response: AIMessage) -> str | None:
    meta = response.response_metadata or {}
    val = meta.get("model_name") or meta.get("model")
    if val is None:
        return None
    text = str(val).strip()
    return text or None


def _extract_usage(response: AIMessage) -> tuple[int | None, int | None, int | None]:
    usage = getattr(response, "usage_metadata", None) or {}
    if isinstance(usage, dict) and usage:
        pt = usage.get("input_tokens")
        ct = usage.get("output_tokens")
        tt = usage.get("total_tokens")
        return (
            int(pt) if pt is not None else None,
            int(ct) if ct is not None else None,
            int(tt) if tt is not None else None,
        )
    token_usage = (response.response_metadata or {}).get("token_usage") or {}
    if isinstance(token_usage, dict) and token_usage:
        pt = token_usage.get("prompt_tokens")
        ct = token_usage.get("completion_tokens")
        tt = token_usage.get("total_tokens")
        return (
            int(pt) if pt is not None else None,
            int(ct) if ct is not None else None,
            int(tt) if tt is not None else None,
        )
    return None, None, None


def _extract_finish_and_reasoning(response: AIMessage) -> tuple[str | None, int | None, str]:
    meta = response.response_metadata or {}
    finish = meta.get("finish_reason")
    finish_str = str(finish) if finish is not None else None

    reasoning_tokens: int | None = None
    tok_usage = meta.get("token_usage") or {}
    if isinstance(tok_usage, dict):
        details = tok_usage.get("completion_tokens_details") or {}
        if isinstance(details, dict) and details.get("reasoning_tokens") is not None:
            reasoning_tokens = int(details["reasoning_tokens"])
    if reasoning_tokens is None:
        usage = getattr(response, "usage_metadata", None) or {}
        if isinstance(usage, dict):
            out_det = usage.get("output_token_details") or {}
            if isinstance(out_det, dict) and out_det.get("reasoning") is not None:
                reasoning_tokens = int(out_det["reasoning"])

    content_str = response.content if isinstance(response.content, str) else str(response.content)
    if not content_str.strip():
        comp_status = "empty"
    elif finish_str and finish_str.lower() in {"length", "max_tokens"}:
        comp_status = "truncated"
    else:
        comp_status = "complete"
    return finish_str, reasoning_tokens, comp_status


class PinnedChatModel:
    """Rate-limit-aware LangChain ChatOpenAI wrapper enforcing exact model pinning."""

    def __init__(
        self,
        config: LLMPinConfig,
        api_key: str,
        sleep_fn: Callable[[float], None] = time.sleep,
        client: ChatOpenAI | None = None,
        max_retry_after_s: float = 75.0,
    ) -> None:
        if config.allow_fallback is not False:
            raise ValueError("allow_fallback must remain False for evaluation integrity")
        self.config = config
        self._sleep = sleep_fn
        self._max_retry_after_s = max_retry_after_s
        self._allowed_models = {
            config.model_id.lower(),
            *(m.strip().lower() for m in config.accepted_response_models if m.strip()),
        }
        self._client = client or self._build_langchain_client(api_key)

    def _build_langchain_client(self, api_key: str) -> ChatOpenAI:
        kwargs: dict[str, Any] = {
            "model": self.config.model_id,
            "base_url": self.config.base_url,
            "api_key": api_key,
            "temperature": self.config.temperature,
            "max_tokens": self.config.max_tokens,
            "timeout": self.config.timeout_s,
            # Disable SDK-level retries so our rate-limit loop controls retries explicitly.
            "max_retries": 0,
        }
        if self.config.seed is not None:
            kwargs["seed"] = self.config.seed
        if self.config.reasoning_effort is not None:
            kwargs["reasoning_effort"] = self.config.reasoning_effort
        if self.config.extra_body:
            kwargs["extra_body"] = dict(self.config.extra_body)
        return ChatOpenAI(**kwargs)

    def as_langchain_model(self) -> ChatOpenAI:
        """Expose the configured LangChain ChatOpenAI instance for runnable pipelines."""
        return self._client

    def _verify_model_pin(self, response_model: str | None) -> None:
        if not response_model:
            raise ModelPinViolationError(
                f"Gateway '{self.config.gateway_name}' omitted model identifier in response; "
                f"cannot verify pin to '{self.config.model_id}'."
            )
        if response_model.lower() not in self._allowed_models:
            raise ModelPinViolationError(
                f"Silent model substitution detected on '{self.config.gateway_name}': "
                f"requested '{self.config.model_id}', got '{response_model}'."
            )

    def invoke(
        self,
        messages: Sequence[BaseMessage] | str,
        *,
        callbacks: Sequence[Any] | None = None,
    ) -> tuple[AIMessage, LLMCallRecord]:
        """Invoke the pinned model with bounded same-model retries on 429/transient errors."""
        attempts = self.config.max_retries + 1
        last_exc: Exception | None = None
        rate_limit_hits = 0
        rate_limit_wait_s = 0.0
        captured_rl_headers: dict[str, str] = {}

        for attempt in range(attempts):
            t0 = time.perf_counter()
            try:
                if callbacks:
                    response = self._client.invoke(
                        messages, config={"callbacks": list(callbacks)}
                    )
                else:
                    response = self._client.invoke(messages)
                latency_ms = round((time.perf_counter() - t0) * 1000.0, 2)
                resp_model = _extract_response_model(response)
                self._verify_model_pin(resp_model)
                pt, ct, tt = _extract_usage(response)
                finish_reason, r_toks, comp_status = _extract_finish_and_reasoning(response)
                visible_toks = (
                    max(0, ct - r_toks) if (ct is not None and r_toks is not None) else None
                )
                record = LLMCallRecord(
                    gateway_name=self.config.gateway_name,
                    base_url=self.config.base_url,
                    provider_name=self.config.provider_name,
                    requested_model=self.config.model_id,
                    response_model=resp_model,
                    model_pin_verified=True,
                    temperature=self.config.temperature,
                    max_tokens=self.config.max_tokens,
                    prompt_tokens=pt,
                    completion_tokens=ct,
                    total_tokens=tt,
                    reasoning_tokens=r_toks,
                    visible_answer_tokens=visible_toks,
                    finish_reason=finish_reason,
                    completion_status=comp_status,  # type: ignore[arg-type]
                    latency_ms=latency_ms,
                    rate_limit_headers=captured_rl_headers,
                    rate_limit_hits=rate_limit_hits,
                    rate_limit_wait_s=round(rate_limit_wait_s, 3),
                    cost_usd=0.0,
                    status="ok",
                )
                return response, record
            except ModelPinViolationError:
                raise
            except (RateLimitError, APITimeoutError, APIConnectionError, APIStatusError) as exc:
                last_exc = exc
                status_code = getattr(exc, "status_code", None)
                is_rl = isinstance(exc, RateLimitError) or status_code == 429
                retryable = isinstance(
                    exc, (RateLimitError, APITimeoutError, APIConnectionError)
                ) or (status_code in {429, 500, 502, 503, 504})
                if is_rl:
                    rate_limit_hits += 1
                    resp_obj = getattr(exc, "response", None)
                    raw_headers = getattr(resp_obj, "headers", None) or {}
                    for hk, hv in raw_headers.items():
                        hl = str(hk).lower()
                        if "ratelimit" in hl or hl == "retry-after":
                            captured_rl_headers[hl] = str(hv)
                if not retryable or attempt >= attempts - 1:
                    break
                delay_s = float(2**attempt)
                if is_rl and "retry-after" in captured_rl_headers:
                    try:
                        ra_val = float(captured_rl_headers["retry-after"].strip())
                        if ra_val > self._max_retry_after_s:
                            break
                        delay_s = max(delay_s, ra_val)
                    except ValueError:
                        pass
                if is_rl:
                    rate_limit_wait_s += delay_s
                self._sleep(delay_s)

        error_type = (
            ProviderTimeoutError if isinstance(last_exc, APITimeoutError) else
            RateLimitExhaustedError if isinstance(last_exc, RateLimitError) or getattr(last_exc, "status_code", None) == 429 else
            ProviderUnavailableError
        )
        raise error_type(
            f"Pinned model '{self.config.model_id}' on '{self.config.gateway_name}' failed "
            f"after {attempts} attempt(s) with zero fallback: {type(last_exc).__name__}: {last_exc}"
        ) from last_exc
