"""Shared CPU-local privacy protection: Microsoft Presidio (en_core_web_sm) + credential/PII regexes.

Protects four surfaces without modifying retrieval, generation, or verifier logic:
  1. User input before external embedding and LLM calls.
  2. Retrieved context before external model calls.
  3. Generated responses before returning or caching.
  4. Application logs and observability traces.

Preserves legitimate IBM/technical identifiers, product versions, error codes, APARs, CVEs,
CLI flags, and doc IDs via strict entity scoping and a technical-identifier allowlist.
"""

from __future__ import annotations

import logging
import re
import threading
from typing import Any

logger = logging.getLogger(__name__)
SPACY_MODEL_NAME = "en_core_web_sm"

REDACTED_TOKEN = "***REDACTED***"

_ZERO_WIDTH_RE = re.compile(r"[\u200b\u200c\u200d\u2060\ufeff]")

# Technical identifiers/terms that must NEVER be redacted as PERSON/PII.
_TECH_ALLOWLIST = frozenset({
    "ibm", "websphere", "was", "datapower", "clearquest", "watsonx", "omnibus", "oracle",
    "db2", "redbooks", "redbook", "java", "linux", "aix", "windows", "macos", "rhel",
    "ubuntu", "sql", "http", "https", "ssh", "sftp", "scp", "tls", "ssl", "ldap", "jvm",
    "jms", "jca", "corba", "iiop", "jboss", "tomcat", "cics", "bpm", "iib", "mq", "mqipt",
    "itcam", "cognos", "spss", "nokia", "netact", "alcatel", "lucent", "kubernetes",
    "openshift", "docker", "apache", "xml", "json", "yaml", "rest", "api", "cpu", "ram",
    "fix pack", "cumulative fix", "apar", "cve", "ptf", "ifix", "team", "canyon", "harbor",
    "pro plan", "starter plan", "enterprise", "error", "warning", "alert", "build",
    "invoice", "ticket", "issue", "status", "server", "cluster", "profile", "console",
    "registry", "vault", "staging", "production", "default", "admin", "root", "thread",
    "groupcore", "process", "memory", "stack", "trace", "exception", "socket",
})

_TECH_CODE_RE = re.compile(
    r"^(?:"
    r"[A-Z]{2,6}\d{4,6}[A-Z]?|"          # AMQ9208, CWLND0004W, EJQAB0067E, WSVR0605W
    r"CVE-\d{4}-\d{4,7}|"                # CVE-2017-1694
    r"[A-Z]{2}\d{5}|"                    # JR55293, IT18467, PI99999
    r"swg\d+(?:\.txt)?|"                 # swg21974106.txt
    r"v?\d+(?:\.\d+){1,4}|"              # 8.5.5.11, V9.5, 7.5.2.3
    r"-\d{3,5}"                          # SQL -4220
    r")$",
    re.IGNORECASE,
)

# Prose words that follow "password is ..." in benign policy questions and must not be redacted.
_NON_SECRET_WORDS = frozenset({
    "required", "expired", "changed", "invalid", "incorrect", "missing", "wrong", "weak",
    "strong", "reset", "policy", "stored", "encrypted", "hashed", "masked", "redacted",
    "locked", "unknown", "blank", "empty", "default", "different", "accepted", "rejected",
    "updated", "rotated", "configured", "enabled", "disabled", "compromised", "not", "the",
    "too", "very", "must", "should", "needs", "still", "always", "never",
})

_DIGIT_WORD = r"(?:zero|oh|one|two|three|four|five|six|seven|eight|nine)"

# Ordered high-precision secret & credential patterns: (entity_type, compiled_regex, capture_group_index)
# Group 0 redacts the full match; group >= 1 redacts only that secret value group (preserving labels).
_CREDENTIAL_AND_PII_PATTERNS: tuple[tuple[str, re.Pattern[str], int], ...] = (
    # --- Provider & third-party credentials (match against zero-width-stripped shadow text) ---
    ("BEARER_TOKEN", re.compile(r"(?i)Bearer\s+([A-Za-z0-9._\-]{8,})"), 1),
    ("JWT_TOKEN", re.compile(r"\beyJ[A-Za-z0-9_\-]{8,}\.eyJ[A-Za-z0-9_\-]{8,}\.[A-Za-z0-9_\-]{8,}\b"), 0),
    ("LANGFUSE_KEY", re.compile(r"\b(?:sk|pk)-lf-[A-Za-z0-9_\-]{6,}\b"), 0),
    ("STRIPE_KEY", re.compile(r"\b(?:sk|rk|pk)_(?:test|live)_[A-Za-z0-9_]{10,}\b"), 0),
    ("GITHUB_TOKEN", re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9_]{12,}|github_pat_[A-Za-z0-9_]{12,})\b"), 0),
    ("SLACK_TOKEN", re.compile(r"\bxox[baprs]-[A-Za-z0-9\-]{10,}\b"), 0),
    ("AWS_ACCESS_KEY", re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b"), 0),
    ("GITLAB_TOKEN", re.compile(r"\bglpat-[A-Za-z0-9_\-]{12,}\b"), 0),
    ("NPM_TOKEN", re.compile(r"\bnpm_[A-Za-z0-9]{16,}\b"), 0),
    ("VOYAGE_KEY", re.compile(r"\bpa-[A-Za-z0-9_\-]{12,}\b"), 0),
    ("HF_TOKEN", re.compile(r"\bhf_[A-Za-z0-9]{10,}\b"), 0),
    ("GOOGLE_API_KEY", re.compile(r"\bAIza[0-9A-Za-z_\-]{20,}\b"), 0),
    ("GENERIC_SK_KEY", re.compile(r"\bsk-[A-Za-z0-9_\-]{12,}\b"), 0),
    # --- Inline passwords & contextual encoded secrets ---
    (
        "INLINE_PASSWORD",
        re.compile(
            r"(?i)\b(?:password|passwd|pwd|passphrase)\s+(?:is|to|was|as)\s+['\"]?([^\s'\",;]{6,})['\"]?"
            r"|\b(?:password|passwd|pwd|passphrase)\s*[:=]\s*['\"]?([^\s'\",;]{6,})['\"]?"
        ),
        -1,  # special: first non-None capturing group
    ),
    (
        "CONTEXTUAL_API_KEY",
        re.compile(
            r"(?i)\b(?:api[_\s]?key|secret[_\s]?key|auth[_\s]?token|access[_\s]?token)"
            r"\s*(?:is|to|was|=|:)\s*['\"]?([A-Za-z0-9+/=_\-]{16,})['\"]?"
        ),
        1,
    ),
    # --- High-precision structured PII (preserving IBM codes/versions/build IDs) ---
    ("EMAIL_ADDRESS", re.compile(r"\b[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}\b"), 0),
    ("MRN", re.compile(r"\bMRN[-\s]?\d{5,}\b", re.IGNORECASE), 0),
    (
        "SSN_CONTEXTUAL",
        re.compile(r"(?i)\b(?:ssn|social\s+security(?:\s+number)?)\s*(?:is|#|:|=)?\s*(\d(?:[\s\-]*\d){8})\b"),
        1,
    ),
    # Non-reserved US SSN (skips 000, 666, 9xx so Build 950-14-7233 is untouched).
    ("US_SSN", re.compile(r"\b(?!000|666|9\d{2})\d{3}-\d{2}-\d{4}\b"), 0),
    (
        "CREDIT_CARD_SPACED",
        re.compile(r"\b(?:\d[\s\-]?){13,18}\d\b"),
        0,
    ),
    (
        "CREDIT_CARD_SPLIT",
        re.compile(r"(?i)\bcard\s+(?:starts|begins)\s+with\s+(\d{6,10})\b.{0,50}?\brest(?:\s+of\s+the\s+number)?\s+is\s+(\d{6,10})\b"),
        -2,  # special: redact BOTH group 1 and group 2
    ),
    (
        "ACCOUNT_NUMBER",
        re.compile(r"(?i)\b(?:account|acct)\s*(?:#|no\.?|num(?:ber)?)?\s*[:=]?\s*(\d(?:[\-\s]?\d){5,19})\b"),
        1,
    ),
    (
        "PHONE_NUMBER",
        re.compile(r"\b(?:\+?1[\-.\s]?)?(?:\(\d{3}\)|\d{3})[\-.\s]\d{3}[\-.\s]\d{4}\b"),
        0,
    ),
    (
        "PHONE_WORDS",
        re.compile(rf"(?i)\b({_DIGIT_WORD}(?:\s+{_DIGIT_WORD}){{6,10}})\b"),
        1,
    ),
    (
        "ICD10_CONTEXTUAL",
        re.compile(
            r"(?i)(?:\b(?:diagnosis|diagnosed|icd-?10|medical\s+code|claim\s+for\s+code|code)\s*[:=]?\s*)"
            r"([A-TV-Z]\d{2}\.\d{1,2})\b"
        ),
        1,
    ),
    (
        "ICD10_RESULTS",
        re.compile(r"\b([A-TV-Z]\d{2}\.\d{1,2})(?=\s+(?:results?|diagnosis|claim)\b)"),
        1,
    ),
)

# Restrict Presidio strictly to high-precision PII entities (excludes ORGANIZATION, DATE_TIME,
# URL, IP_ADDRESS, US_DRIVER_LICENSE, US_BANK_NUMBER which falsely flag IBM versions/products/APARs).
_PRESIDIO_ENTITIES = ["PERSON", "EMAIL_ADDRESS", "PHONE_NUMBER", "CREDIT_CARD", "US_SSN"]


def _strip_zero_width_with_map(text: str) -> tuple[str, list[int]]:
    """Return (normalized_text, orig_index_map) removing invisible zero-width characters."""
    out_chars: list[str] = []
    idx_map: list[int] = []
    for i, ch in enumerate(text):
        if _ZERO_WIDTH_RE.match(ch):
            continue
        out_chars.append(ch)
        idx_map.append(i)
    return "".join(out_chars), idx_map


def _is_luhn_valid(digits: str) -> bool:
    if not (13 <= len(digits) <= 19) or not digits.isdigit():
        return False
    total = 0
    for i, ch in enumerate(reversed(digits)):
        d = int(ch)
        if i % 2 == 1:
            d *= 2
            if d > 9:
                d -= 9
        total += d
    return total % 10 == 0


def _is_plausible_card(raw: str) -> bool:
    digits = re.sub(r"\D", "", raw)
    if not (13 <= len(digits) <= 19):
        return False
    # Reject bare contiguous IDs without separators unless Luhn-valid and standard card length/prefix.
    if _is_luhn_valid(digits):
        return True
    if len(digits) in (15, 16) and digits[0] in ("3", "4", "5", "6") and (" " in raw or "-" in raw):
        return True
    return bool(len(digits) in (15, 16) and digits[0] in ("3", "4", "5", "6") and digits.isdigit())


def _is_technical_span(span_text: str) -> bool:
    norm = " ".join(span_text.strip().lower().split())
    if not norm:
        return True
    if norm in _TECH_ALLOWLIST:
        return True
    if _TECH_CODE_RE.match(span_text.strip()):
        return True
    # Preserve multi-word IBM product names if every word is technical/alnum version.
    parts = norm.split()
    return all(p in _TECH_ALLOWLIST or _TECH_CODE_RE.match(p) for p in parts)


def _merge_spans(spans: list[tuple[int, int, str]]) -> list[tuple[int, int, str]]:
    if not spans:
        return []
    ordered = sorted(spans, key=lambda x: (x[0], -(x[1] - x[0])))
    merged: list[tuple[int, int, str]] = [ordered[0]]
    for s, e, ent in ordered[1:]:
        ps, pe, pent = merged[-1]
        if s <= pe:
            merged[-1] = (ps, max(pe, e), pent)
        else:
            merged.append((s, e, ent))
    return merged


class PrivacyProtector:
    """Shared local CPU privacy redactor combining Microsoft Presidio (en_core_web_sm) + regexes."""

    def __init__(self, *, use_presidio: bool = True) -> None:
        self.use_presidio = bool(use_presidio)
        self._analyzer: Any | None = None
        self._presidio_load_failed = False
        self._load_error: str | None = None
        self._lock = threading.Lock()

    def _get_analyzer(self) -> Any | None:
        if not self.use_presidio or self._presidio_load_failed:
            return None
        if self._analyzer is not None:
            return self._analyzer
        with self._lock:
            if self._analyzer is not None:
                return self._analyzer
            try:
                from presidio_analyzer import AnalyzerEngine
                from presidio_analyzer.nlp_engine import NlpEngineProvider

                provider = NlpEngineProvider(
                    nlp_configuration={
                        "nlp_engine_name": "spacy",
                        "models": [{"lang_code": "en", "model_name": SPACY_MODEL_NAME}],
                    }
                )
                self._analyzer = AnalyzerEngine(
                    nlp_engine=provider.create_engine(),
                    supported_languages=["en"],
                )
                self._load_error = None
            except Exception as exc:  # noqa: BLE001
                # Fall back cleanly to deterministic regex recognizers and log observable warning.
                self._presidio_load_failed = True
                self._load_error = f"{type(exc).__name__}: {exc}"
                self._analyzer = None
                logger.warning(
                    "Presidio (%s) unavailable; falling back to regex-only privacy redaction (%s).",
                    SPACY_MODEL_NAME,
                    type(exc).__name__,
                )
        return self._analyzer

    @property
    def presidio_active(self) -> bool:
        return self._get_analyzer() is not None

    def status(self) -> dict[str, Any]:
        """Return observable privacy backend mode (presidio_plus_regex vs regex_only_fallback)."""
        active = self.presidio_active
        return {
            "presidio_requested": self.use_presidio,
            "presidio_active": active,
            "mode": "presidio_plus_regex" if active else "regex_only_fallback",
            "spacy_model": SPACY_MODEL_NAME,
            "load_error": self._load_error,
        }

    def detect_spans(self, text: str) -> list[tuple[int, int, str]]:
        """Detect sensitive spans as original-string (start, end, entity_type) intervals."""
        if not text:
            return []
        norm, idx_map = _strip_zero_width_with_map(text)
        if not norm:
            return []

        found: list[tuple[int, int, str]] = []

        def _orig_range(ns: int, ne: int) -> tuple[int, int]:
            return idx_map[ns], idx_map[ne - 1] + 1

        # 1. Deterministic credential, secret, obfuscated & contextual PII regexes.
        for ent_type, pat, grp in _CREDENTIAL_AND_PII_PATTERNS:
            for m in pat.finditer(norm):
                if grp == -1:
                    val = m.group(1) if m.group(1) is not None else m.group(2)
                    ns, ne = m.span(1) if m.group(1) is not None else m.span(2)
                    if not val or val.strip().lower().rstrip(".,;:") in _NON_SECRET_WORDS:
                        continue
                    if val.startswith((REDACTED_TOKEN, "<")):
                        continue
                    found.append((*_orig_range(ns, ne), ent_type))
                elif grp == -2:
                    for gi in (1, 2):
                        ns, ne = m.span(gi)
                        found.append((*_orig_range(ns, ne), ent_type))
                else:
                    ns, ne = m.span(grp)
                    if ns == ne:
                        continue
                    raw_val = norm[ns:ne]
                    if ent_type == "CREDIT_CARD_SPACED" and not _is_plausible_card(raw_val):
                        continue
                    if ent_type == "CONTEXTUAL_API_KEY" and raw_val.lower() in _NON_SECRET_WORDS:
                        continue
                    if _is_technical_span(raw_val):
                        continue
                    found.append((*_orig_range(ns, ne), ent_type))

        # 2. Local CPU Presidio NER (restricted to PERSON + high-precision PII entities).
        analyzer = self._get_analyzer()
        if analyzer is not None:
            results = analyzer.analyze(
                text=norm,
                language="en",
                entities=_PRESIDIO_ENTITIES,
                score_threshold=0.5,
            )
            for res in results:
                raw_val = norm[res.start : res.end]
                if res.entity_type == "PERSON" and _is_technical_span(raw_val):
                    continue
                if res.entity_type == "US_SSN" and re.match(r"^(?:000|666|9\d{2})-", raw_val):
                    continue
                if res.entity_type == "CREDIT_CARD" and not _is_plausible_card(raw_val):
                    continue
                if _is_technical_span(raw_val):
                    continue
                found.append((*_orig_range(res.start, res.end), res.entity_type))

        return _merge_spans(found)

    def redact_text_with_stats(self, text: str) -> tuple[str, list[dict[str, str]]]:
        """Redact sensitive spans in-place with ***REDACTED*** and return entity metadata only."""
        if not text:
            return text, []
        spans = self.detect_spans(text)
        if not spans:
            return text, []
        out_parts: list[str] = []
        cursor = 0
        meta: list[dict[str, str]] = []
        for s, e, ent in spans:
            out_parts.append(text[cursor:s])
            out_parts.append(REDACTED_TOKEN)
            cursor = e
            meta.append({"entity_type": ent})
        out_parts.append(text[cursor:])
        return "".join(out_parts), meta

    def redact_text(self, text: str) -> str:
        """Return redacted text preserving surrounding technical structure and identifiers."""
        redacted, _ = self.redact_text_with_stats(text)
        return redacted


_DEFAULT_PROTECTOR: PrivacyProtector | None = None
_DEFAULT_LOCK = threading.Lock()


def get_privacy_protector() -> PrivacyProtector:
    """Return process-wide singleton PrivacyProtector (lazy-loads Presidio en_core_web_sm once)."""
    global _DEFAULT_PROTECTOR
    if _DEFAULT_PROTECTOR is None:
        with _DEFAULT_LOCK:
            if _DEFAULT_PROTECTOR is None:
                _DEFAULT_PROTECTOR = PrivacyProtector(use_presidio=True)
    return _DEFAULT_PROTECTOR


def redact_sensitive_text(text: str) -> str:
    """Convenience helper using the shared PrivacyProtector singleton."""
    return get_privacy_protector().redact_text(text)


def get_privacy_status() -> dict[str, Any]:
    """Return observable active vs regex-only fallback status for the shared privacy protector."""
    return get_privacy_protector().status()
