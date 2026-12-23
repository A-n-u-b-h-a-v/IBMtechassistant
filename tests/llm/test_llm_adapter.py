"""Offline unit tests for pinned LangChain LLM adapter and pin verification."""

from __future__ import annotations

import hashlib
from pathlib import Path
from unittest.mock import MagicMock

import httpx
import pytest
from langchain_core.messages import AIMessage, HumanMessage
from langchain_openai import ChatOpenAI
from openai import RateLimitError

from techassist.llm import (
    LLMPinConfig,
    ModelPinViolationError,
    PinnedChatModel,
    RateLimitExhaustedError,
)
from techassist.llm.models import LLMFeasibilityReport, ModelProbeResult
from techassist.llm.verify_pin import verify_llm_pin


def _sample_pin(tmp_path: Path, report_sha: str) -> LLMPinConfig:
    return LLMPinConfig(
        config_version="v1",
        gateway_name="freellmapi",
        provider_name="freellmapi_gateway",
        base_url="http://127.0.0.1:3001/v1",
        model_id="llama-3.3-70b-versatile",
        accepted_response_models=[],
        temperature=0.0,
        max_tokens=512,
        seed=42,
        timeout_s=60.0,
        max_retries=2,
        allow_fallback=False,
        cost_tier="free",
        verified_at="2026-12-05T00:00:00Z",
        feasibility_report_path="reports/llm_feasibility.json",
        feasibility_report_sha256=report_sha,
    )


def _write_feasibility(tmp_path: Path, live_ok: bool = True, pin_match: bool = True) -> tuple[Path, str]:
    rep_path = tmp_path / "reports" / "llm_feasibility.json"
    rep_path.parent.mkdir(parents=True, exist_ok=True)
    rep = LLMFeasibilityReport(
        generated_at="2026-12-05T00:00:00Z",
        freellmapi_assessment={"status": "verified"},
        ollama_assessment={"status": "available"},
        probes=[
            ModelProbeResult(
                gateway_name="freellmapi",
                base_url="http://127.0.0.1:3001/v1",
                provider_name="freellmapi_gateway",
                model_id="llama-3.3-70b-versatile",
                context_window=128000,
                live_call_ok=live_ok,
                response_model="llama-3.3-70b-versatile" if pin_match else "other-model",
                model_pin_match=pin_match,
                structured_json_ok=True,
                usage_accounting_ok=True,
                prompt_tokens=12,
                completion_tokens=8,
                latency_ms=250.0,
                cost_tier="free",
            )
        ],
    )
    rep_path.write_text(rep.model_dump_json(indent=2), encoding="utf-8")
    return rep_path, hashlib.sha256(rep_path.read_bytes()).hexdigest()


def test_pinned_chat_model_wraps_langchain_chatopenai(tmp_path: Path) -> None:
    _, sha = _write_feasibility(tmp_path)
    pin = _sample_pin(tmp_path, sha)
    wrapper = PinnedChatModel(config=pin, api_key="dummy-key")
    lc_model = wrapper.as_langchain_model()
    assert isinstance(lc_model, ChatOpenAI)
    assert lc_model.model_name == "llama-3.3-70b-versatile"
    assert lc_model.temperature == 0.0
    assert lc_model.max_retries == 0


def test_pinned_chat_model_rejects_silent_model_substitution(tmp_path: Path) -> None:
    _, sha = _write_feasibility(tmp_path)
    pin = _sample_pin(tmp_path, sha)

    mock_client = MagicMock(spec=ChatOpenAI)
    mock_client.invoke.return_value = AIMessage(
        content="hi",
        response_metadata={"model_name": "gpt-4o-mini"},
        usage_metadata={"input_tokens": 5, "output_tokens": 1, "total_tokens": 6},
    )
    wrapper = PinnedChatModel(config=pin, api_key="dummy-key", client=mock_client)

    with pytest.raises(ModelPinViolationError, match="Silent model substitution"):
        wrapper.invoke([HumanMessage(content="hello")])


def test_pinned_chat_model_retries_same_model_on_rate_limit(tmp_path: Path) -> None:
    _, sha = _write_feasibility(tmp_path)
    pin = _sample_pin(tmp_path, sha)

    req = httpx.Request("POST", "http://127.0.0.1:3001/v1/chat/completions")
    resp_429 = httpx.Response(429, request=req)
    rl_exc = RateLimitError("rate limit", response=resp_429, body=None)

    mock_client = MagicMock(spec=ChatOpenAI)
    mock_client.invoke.side_effect = [
        rl_exc,
        AIMessage(
            content='{"status":"ok"}',
            response_metadata={"model_name": "llama-3.3-70b-versatile"},
            usage_metadata={"input_tokens": 10, "output_tokens": 5, "total_tokens": 15},
        ),
    ]
    sleeps: list[float] = []
    wrapper = PinnedChatModel(
        config=pin, api_key="dummy-key", sleep_fn=sleeps.append, client=mock_client
    )
    msg, rec = wrapper.invoke([HumanMessage(content="ping")])

    assert msg.content == '{"status":"ok"}'
    assert sleeps == [1.0]
    assert rec.model_pin_verified is True
    assert rec.total_tokens == 15

    # Exhausting retries raises RateLimitExhaustedError with zero fallback.
    mock_client.invoke.side_effect = [rl_exc, rl_exc, rl_exc]
    with pytest.raises(RateLimitExhaustedError, match="zero fallback"):
        wrapper.invoke([HumanMessage(content="ping")])


def test_verify_llm_pin_checks_sha_live_probe_and_pin_match(tmp_path: Path) -> None:
    import yaml

    rep_path, sha = _write_feasibility(tmp_path, live_ok=True, pin_match=True)
    pin = _sample_pin(tmp_path, sha)
    cfg_path = tmp_path / "configs" / "llm_pin.yaml"
    cfg_path.parent.mkdir(parents=True, exist_ok=True)
    cfg_path.write_text(yaml.safe_dump(pin.model_dump(), sort_keys=False), encoding="utf-8")

    assert verify_llm_pin(cfg_path, repo_root=tmp_path) == []

    # Tamper report -> SHA mismatch
    rep_path.write_text(rep_path.read_text(encoding="utf-8") + " ", encoding="utf-8")
    errs = verify_llm_pin(cfg_path, repo_root=tmp_path)
    assert any("SHA-256 mismatch" in e for e in errs)

    # Unverified model_id -> rejected
    bad_pin = pin.model_copy(update={"model_id": "unprobed-model"})
    cfg_path.write_text(yaml.safe_dump(bad_pin.model_dump(), sort_keys=False), encoding="utf-8")
    errs2 = verify_llm_pin(cfg_path, repo_root=tmp_path)
    assert any("no probe record" in e for e in errs2)

    # Disallowed router alias -> rejected
    router_pin = pin.model_copy(update={"model_id": "auto"})
    cfg_path.write_text(yaml.safe_dump(router_pin.model_dump(), sort_keys=False), encoding="utf-8")
    errs3 = verify_llm_pin(cfg_path, repo_root=tmp_path)
    assert any("disallowed router/alias slot" in e for e in errs3)


def test_real_configs_llm_pin_passes_verification() -> None:
    repo_root = Path(__file__).resolve().parent.parent.parent
    cfg_path = repo_root / "configs" / "llm_pin.yaml"
    assert cfg_path.is_file(), "configs/llm_pin.yaml must exist"
    errors = verify_llm_pin(cfg_path, repo_root=repo_root)
    assert errors == [], f"LLM pin verification failed: {errors}"


@pytest.mark.parametrize("kind", ["timeout", "server"])
def test_phase9_provider_failure_types(tmp_path, kind):
    from openai import APIStatusError, APITimeoutError

    from techassist.llm.adapter import ProviderTimeoutError, ProviderUnavailableError

    request = httpx.Request("POST", "http://localhost/v1/chat/completions")
    if kind == "timeout":
        error = APITimeoutError(request=request)
        expected = ProviderTimeoutError
    else:
        error = APIStatusError("unavailable", response=httpx.Response(503, request=request), body=None)
        expected = ProviderUnavailableError
    mock_client = MagicMock()
    mock_client.invoke.side_effect = error
    pin = _sample_pin(tmp_path, "a" * 64).model_copy(update={"max_retries": 0})
    wrapper = PinnedChatModel(config=pin, api_key="dummy-key", client=mock_client)
    with pytest.raises(expected):
        wrapper.invoke([HumanMessage(content="test")])
