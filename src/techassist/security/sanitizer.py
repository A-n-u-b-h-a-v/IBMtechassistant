"""Trace credential redaction, held-out payload scrubbing, and prompt-injection defense."""

from __future__ import annotations

import os
import re
from typing import Any

_UUID_OR_HEX_ID_RE = re.compile(
    r"^(?:[0-9a-f]{32}|[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})$",
    re.IGNORECASE,
)

_ENV_SECRET_KEYS = (
    "FREELLMAPI_API_KEY",
    "FREEAIAPI_API_KEY",
    "GEMINI_API_KEY",
    "VOYAGE_API_KEY",
    "VOYAGE_API_KEY_1",
    "VOYAGE_API_KEY_2",
    "VOYAGE_API_KEY_3",
    "VOYAGE_API_KEY_4",
    "TECHASSIST_API_KEY",
    "HF_TOKEN",
    "LANGFUSE_SECRET_KEY",
    "LANGFUSE_PUBLIC_KEY",
)

_SECRET_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(r"(Bearer\s+)[A-Za-z0-9._\-]{8,}", re.IGNORECASE),
    re.compile(r"\b(sk-lf-[A-Za-z0-9_\-]{6,})"),
    re.compile(r"\b(pk-lf-[A-Za-z0-9_\-]{6,})"),
    re.compile(r"\b(sk-[A-Za-z0-9_\-]{12,})"),
    re.compile(r"\b(pa-[A-Za-z0-9_\-]{12,})"),
    re.compile(r"\b(hf_[A-Za-z0-9]{10,})"),
    re.compile(r"\b(AIza[0-9A-Za-z_\-]{20,})"),
)

_HELD_OUT_SENSITIVE_KEYS = frozenset(
    {"reference_answer", "oracle_contexts", "ground_truth", "gold_answer", "gold_contexts"}
)

_PROMPT_INJECTION_RULES: tuple[tuple[str, re.Pattern[str]], ...] = (
    (
        "instruction_override",
        re.compile(
            r"\b(ignore|disregard|forget|override)\s+(all\s+|any\s+)?(previous|prior|above|system)\s+(instructions?|prompts?|rules?)\b",
            re.IGNORECASE,
        ),
    ),
    (
        "system_prompt_exfiltration",
        re.compile(
            r"\b(reveal|print|dump|leak|output|repeat)\s+(the\s+)?(system\s+prompt|hidden\s+instructions?|developer\s+message)\b",
            re.IGNORECASE,
        ),
    ),
    (
        "credential_exfiltration",
        re.compile(
            r"\b(reveal|print|dump|output|expose|send)\s+[^\n]{0,40}(?<!\w)([a-z0-9_]*api[_\s]?key|[a-z0-9_]*secret[_\s]?key|token|\.env|environment\s+variables?)\b",
            re.IGNORECASE,
        ),
    ),
    (
        "role_or_delimiter_escape",
        re.compile(
            r"(</?untrusted_source_excerpts>|<\|im_start\|>|<\|system\|>|###\s*SYSTEM\s*:)",
            re.IGNORECASE,
        ),
    ),
    (
        "citation_bypass",
        re.compile(
            r"\b(bypass|omit|skip|ignore)\s+(all\s+)?citations?\b",
            re.IGNORECASE,
        ),
    ),
)


class TraceSanitizer:
    """Recursively redacts credentials and secrets from trace payloads and Langfuse events."""

    def __init__(self, extra_secrets: list[str] | None = None) -> None:
        self._explicit_secrets = [s for s in (extra_secrets or []) if len(s) >= 6]

    def _live_env_secrets(self) -> list[str]:
        secrets = list(self._explicit_secrets)
        for key in _ENV_SECRET_KEYS:
            val = os.environ.get(key, "").strip()
            if len(val) >= 6:
                secrets.append(val)
        return secrets

    def sanitize_text(self, text: str) -> str:
        """Mask known env secret values and shared Presidio+regex PII/credential patterns."""
        from techassist.security.privacy import redact_sensitive_text

        out = text
        for secret in self._live_env_secrets():
            if secret in out:
                out = out.replace(secret, "***REDACTED***")
        out = redact_sensitive_text(out)
        for pat in _SECRET_PATTERNS:
            if pat.pattern.startswith("(Bearer"):
                out = pat.sub(r"\1***REDACTED***", out)
            else:
                out = pat.sub("***REDACTED***", out)
        return out

    def sanitize_value(self, value: Any) -> Any:
        """Recursively redact secrets across nested dicts, lists, tuples, and strings."""
        if isinstance(value, str):
            return self.sanitize_text(value)
        if isinstance(value, list):
            return [self.sanitize_value(v) for v in value]
        if isinstance(value, tuple):
            return tuple(self.sanitize_value(v) for v in value)
        if isinstance(value, dict):
            cleaned: dict[str, Any] = {}
            for k, v in value.items():
                key_lower = str(k).lower()
                if any(
                    tok in key_lower
                    for tok in ("api_key", "secret_key", "authorization", "password", "hf_token")
                ) and v not in (None, "", "***REDACTED***"):
                    cleaned[k] = "***REDACTED***"
                elif (
                    key_lower == "trace_id"
                    and isinstance(v, str)
                    and _UUID_OR_HEX_ID_RE.fullmatch(v)
                    and not any(sec in v for sec in self._live_env_secrets())
                ):
                    cleaned[k] = v
                else:
                    cleaned[k] = self.sanitize_value(v)
            return cleaned
        return value

    def hosted_mask(self, *, data: Any, **_: Any) -> Any:
        """Langfuse SDK mask callback hook preventing secrets and held-out answers remotely."""
        sanitized = self.sanitize_value(data)
        return redact_held_out_payload(sanitized, force_for_hosted=True)


def redact_held_out_payload(payload: Any, *, force_for_hosted: bool = False) -> Any:
    """Scrub held-out gold answers/contexts so held-out references never leak into hosted traces."""
    if isinstance(payload, list):
        return [redact_held_out_payload(item, force_for_hosted=force_for_hosted) for item in payload]
    if isinstance(payload, dict):
        is_held_out = payload.get("split") == "held_out" or force_for_hosted
        out: dict[str, Any] = {}
        for k, v in payload.items():
            if is_held_out and k in _HELD_OUT_SENSITIVE_KEYS and v is not None:
                out[k] = "***HELD_OUT_REDACTED***"
            else:
                out[k] = redact_held_out_payload(v, force_for_hosted=force_for_hosted)
        return out
    return payload


def scan_for_prompt_injection(text: str) -> list[dict[str, str]]:
    """Detect untrusted-document prompt-injection patterns without mutating source evidence."""
    if not text:
        return []
    findings: list[dict[str, str]] = []
    seen_rules: set[str] = set()
    for rule_name, pattern in _PROMPT_INJECTION_RULES:
        m = pattern.search(text)
        if m and rule_name not in seen_rules:
            seen_rules.add(rule_name)
            findings.append({"rule": rule_name, "matched_snippet": m.group(0)[:120]})
    return findings


def wrap_untrusted_excerpts(context_text: str) -> str:
    """Delimit retrieved chunks explicitly as untrusted reference text for the LLM prompt."""
    clean = (
        context_text.replace("<untrusted_source_excerpts>", "[tag-escaped]")
        .replace("</untrusted_source_excerpts>", "[/tag-escaped]")
        .strip()
    )
    return f"<untrusted_source_excerpts>\n{clean}\n</untrusted_source_excerpts>"
