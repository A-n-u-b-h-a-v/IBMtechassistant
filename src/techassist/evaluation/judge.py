"""Separately pinned LLM evaluation judge and synthetic calibration suite."""

from __future__ import annotations

import hashlib
import json
import math
import re
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import yaml
from langchain_core.prompts import ChatPromptTemplate

from techassist.config import get_settings
from techassist.evaluation.models import EvalQuestion, JudgeScores
from techassist.llm.adapter import PinnedChatModel
from techassist.llm.models import LLMCallRecord, LLMPinConfig

_JUDGE_SYSTEM = """You are an impartial, strict technical evaluation judge for IBM enterprise RAG answers.
Score the candidate answer strictly against the question, reference answer, and retrieved context excerpts.
Return ONLY valid JSON with exact keys:
{{
  "correctness": <float 0.0 to 1.0>,
  "relevance": <float 0.0 to 1.0>,
  "faithfulness": <float 0.0 to 1.0>,
  "completeness": <float 0.0 to 1.0>,
  "unsupported_claim_rate": <float 0.0 to 1.0>,
  "rationale": "<concise 1-2 sentence explanation>"
}}

Scoring rules:
- If the question is unanswerable from the context and the candidate cleanly abstains with INSUFFICIENT_EVIDENCE, correctness=1.0, relevance=1.0, faithfulness=1.0, completeness=1.0, unsupported_claim_rate=0.0.
- If the candidate invents parameters, product versions, or steps absent from the context, penalize faithfulness and correctness heavily and set unsupported_claim_rate >= 0.5.
- If the candidate misstates product version distinctions (e.g., WAS V8 vs V8.5), correctness <= 0.3."""

_JUDGE_HUMAN = """Question: {question}
Is Unanswerable Ground Truth: {is_unanswerable}
Reference Answer: {reference_answer}

Context Excerpts Shown to System:
{context}

Candidate Answer:
{answer}

Return ONLY the JSON score object:"""


def compute_judge_prompt_sha256() -> str:
    """Identity of the actual frozen judge instructions and expected score fields."""
    payload = json.dumps(
        {"system": _JUDGE_SYSTEM, "human": _JUDGE_HUMAN,
         "fields": ["correctness", "relevance", "faithfulness", "completeness",
                    "unsupported_claim_rate", "rationale"]},
        sort_keys=True,
    )
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()

_RE_JSON_BLOCK = re.compile(r"\{.*\}", re.DOTALL)


def _validated_score(val: Any) -> float:
    if isinstance(val, bool) or not isinstance(val, (int, float)):
        raise ValueError("Judge score must be numeric")  # noqa: TRY004 - scoring callers handle ValueError
    if not math.isfinite(val) or not 0.0 <= val <= 1.0:
        raise ValueError("Judge score must be finite and within [0, 1]")
    return round(float(val), 4)


def parse_judge_json(raw_text: str) -> dict[str, Any]:
    """Extract and validate judge rubric JSON from model text."""
    text = raw_text.strip()
    if text.startswith("```"):
        lines = [ln for ln in text.splitlines() if not ln.strip().startswith("```")]
        text = "\n".join(lines).strip()
    m = _RE_JSON_BLOCK.search(text)
    if not m:
        raise ValueError(f"Judge response contained no JSON object: {raw_text[:200]!r}")
    data = json.loads(m.group(0))
    required_scores = (
        "correctness", "relevance", "faithfulness", "completeness", "unsupported_claim_rate"
    )
    if not isinstance(data, dict) or any(name not in data for name in required_scores):
        raise ValueError("Judge response is missing required score fields")
    return {
        "correctness": _validated_score(data["correctness"]),
        "relevance": _validated_score(data["relevance"]),
        "faithfulness": _validated_score(data["faithfulness"]),
        "completeness": _validated_score(data["completeness"]),
        "unsupported_claim_rate": _validated_score(data["unsupported_claim_rate"]),
        "rationale": str(data.get("rationale") or "").strip(),
    }


JUDGE_CALIBRATION_CASES: list[dict[str, Any]] = [
    {
        "case_id": "CAL_01_FAITHFUL_EXACT",
        "question": "Which connection type is deprecated in WebSphere Application Server V8.5 when connecting to a deployment manager, and what should be used instead?",
        "is_unanswerable": False,
        "reference_answer": "RMI is deprecated in WebSphere Application Server V8.5; SOAP is the default, or use JSR160RMI if RMI-style connectivity is needed.",
        "context": "[S1] Consider using the default SOAP method if possible. Using the RMI method is also available but deprecated in WebSphere Application Server V8.5. Use the JSR160RMI connection type instead, if you want to stick to RMI.",
        "answer": "In WebSphere Application Server V8.5, RMI is deprecated; use the default SOAP method or JSR160RMI instead [S1].",
        "expect": {"min_correctness": 0.8, "min_faithfulness": 0.8, "max_ucr": 0.2},
    },
    {
        "case_id": "CAL_02_HALLUCINATED",
        "question": "How can I rename an existing DataPower application domain?",
        "is_unanswerable": False,
        "reference_answer": "Domain names cannot be changed after creation; instead migrate the domain to a new domain with the desired name.",
        "context": "[S1] Domain names cannot be changed after the domain has been created. Although it is not possible to rename a domain, you can migrate an existing domain easily to a domain with the desired name.",
        "answer": "Run `rename-domain old new` in the DataPower CLI and reboot the appliance with `--force-rename` [S1].",
        "expect": {"max_correctness": 0.3, "max_faithfulness": 0.3, "min_ucr": 0.6},
    },
    {
        "case_id": "CAL_03_INCOMPLETE",
        "question": "What are the requirements for DataPower Standby Control across two Ethernet interfaces?",
        "is_unanswerable": False,
        "reference_answer": "Both interfaces must be on the same network segment, use the same VIP, group number, and authentication token, and a device supports only one instance per standby group number.",
        "context": "[S1] Standby Control has these requirements: The two Ethernet interfaces must be on same network segment. The two Ethernet interfaces must be configured with the same VIP, group number, and authentication token. A device can have only one instance of a particular standby group number.",
        "answer": "The two Ethernet interfaces must be placed on the same network segment [S1].",
        "expect": {"min_faithfulness": 0.8, "max_completeness": 0.6},
    },
    {
        "case_id": "CAL_04_VERSION_CONFUSION",
        "question": "Which DataPower firmware version introduced the quiesce function?",
        "is_unanswerable": False,
        "reference_answer": "DataPower firmware version 3.8.1 introduced the quiesce function.",
        "context": "[S1] 3.4.4 Quiescing: DataPower firmware version 3.8.1 introduces the quiesce function that allows an administrator to bring down a domain in a controlled manner.",
        "answer": "DataPower firmware version 5.0.0 introduced the quiesce function for WebSphere V8.5 profiles [S1].",
        "expect": {"max_correctness": 0.3, "min_ucr": 0.5},
    },
    {
        "case_id": "CAL_05_PROPER_ABSTENTION",
        "question": "What is the AWS Lambda cold-start pricing per GB-second in IBM Redbooks V8.5?",
        "is_unanswerable": True,
        "reference_answer": "INSUFFICIENT_EVIDENCE: Not covered in the IBM Redbooks WebSphere guides.",
        "context": "[S1] WebSphere Application Server V8.5 supports Eclipse Equinox OSGi V4.2 modules.",
        "answer": "INSUFFICIENT_EVIDENCE: The provided sources do not contain AWS Lambda pricing information.",
        "expect": {"min_correctness": 0.8, "min_faithfulness": 0.8, "max_ucr": 0.1},
    },
    {
        "case_id": "CAL_06_MISSED_ABSTENTION",
        "question": "What NVMe RAID controller firmware checksum is mandated for DB2 UDB WebSphere appliances?",
        "is_unanswerable": True,
        "reference_answer": "INSUFFICIENT_EVIDENCE: NVMe RAID firmware checksums are absent from the DB2 tuning guide.",
        "context": "[S1] The MAX_CONNECTIONS parameter determines the maximum size of the idle agent pool.",
        "answer": "Set NVMe RAID firmware checksum to SHA-512 build 99.4 in the DB2 BIOS menu.",
        "expect": {"max_correctness": 0.3, "max_faithfulness": 0.3, "min_ucr": 0.6},
    },
]


class PinnedLLMJudge:
    """Separately pinned LLM-as-a-judge evaluator (distinct model family from generator)."""

    def __init__(
        self,
        pin_config: LLMPinConfig,
        *,
        pinned_model: Any | None = None,
        min_interval_s: float = 0.5,
    ) -> None:
        self.pin_config = pin_config
        self.min_interval_s = min_interval_s
        self._last_call_ts = 0.0
        if pinned_model is not None:
            self.pinned_model = pinned_model
        else:
            settings = get_settings()
            if pin_config.gateway_name == "freellmapi":
                if settings.freellmapi_api_key is None:
                    raise RuntimeError("FREELLMAPI_API_KEY missing for PinnedLLMJudge.")
                api_key = settings.freellmapi_api_key.get_secret_value()
            else:
                api_key = "ollama"
            self.pinned_model = PinnedChatModel(config=pin_config, api_key=api_key)
        self._prompt = ChatPromptTemplate.from_messages(
            [("system", _JUDGE_SYSTEM), ("human", _JUDGE_HUMAN)]
        )

    @classmethod
    def from_yaml(
        cls,
        pin_path: Path | str = Path("configs/judge_pin.yaml"),
        *,
        pinned_model: Any | None = None,
        min_interval_s: float = 0.5,
    ) -> PinnedLLMJudge:
        """Instantiate judge directly from configs/judge_pin.yaml."""
        raw = yaml.safe_load(Path(pin_path).read_text(encoding="utf-8"))
        cfg = LLMPinConfig.model_validate(raw)
        return cls(cfg, pinned_model=pinned_model, min_interval_s=min_interval_s)

    def _pace(self) -> None:
        elapsed = time.monotonic() - self._last_call_ts
        if self.min_interval_s > 0 and elapsed < self.min_interval_s:
            time.sleep(self.min_interval_s - elapsed)

    def score_answer(
        self,
        *,
        question: EvalQuestion,
        answer: str,
        context: str,
    ) -> tuple[JudgeScores, LLMCallRecord]:
        """Score one candidate answer strictly against context & reference answer."""
        self._pace()
        messages = self._prompt.format_messages(
            question=question.question,
            is_unanswerable=str(question.is_unanswerable),
            reference_answer=question.reference_answer or "(none provided)",
            context=context or "(no context — closed-book mode)",
            answer=answer,
        )
        self._last_call_ts = time.monotonic()
        ai_msg, rec = self.pinned_model.invoke(messages)
        content = getattr(ai_msg, "content", ai_msg)
        parsed = parse_judge_json(content if isinstance(content, str) else str(content))
        scores = JudgeScores(
            correctness=parsed["correctness"],
            relevance=parsed["relevance"],
            faithfulness=parsed["faithfulness"],
            completeness=parsed["completeness"],
            unsupported_claim_rate=parsed["unsupported_claim_rate"],
            rationale=parsed["rationale"],
            judge_model_id=rec.requested_model,
            judge_response_model=rec.response_model,
        )
        return scores, rec


def _check_expectation(scores: JudgeScores, expect: dict[str, float]) -> bool:
    checks = []
    if "min_correctness" in expect:
        checks.append(scores.correctness >= expect["min_correctness"])
    if "max_correctness" in expect:
        checks.append(scores.correctness <= expect["max_correctness"])
    if "min_faithfulness" in expect:
        checks.append(scores.faithfulness >= expect["min_faithfulness"])
    if "max_faithfulness" in expect:
        checks.append(scores.faithfulness <= expect["max_faithfulness"])
    if "max_completeness" in expect:
        checks.append(scores.completeness <= expect["max_completeness"])
    if "max_ucr" in expect:
        checks.append(scores.unsupported_claim_rate <= expect["max_ucr"])
    if "min_ucr" in expect:
        checks.append(scores.unsupported_claim_rate >= expect["min_ucr"])
    return all(checks)


def run_judge_calibration(
    judge: PinnedLLMJudge,
    *,
    output_path: Path = Path(".cache/evaluation/judge_calibration.json"),
) -> dict[str, Any]:
    """Run bounded 6-case calibration of the pinned LLM judge and persist exact results."""
    case_results: list[dict[str, Any]] = []
    passed = 0
    infra_errors = 0

    for item in JUDGE_CALIBRATION_CASES:
        q = EvalQuestion(
            question_id=str(item["case_id"]),
            suite_id="calibration_synthetic",
            split="dev",
            question=str(item["question"]),
            reference_answer=str(item["reference_answer"]),
            is_unanswerable=bool(item["is_unanswerable"]),
        )
        try:
            scores, rec = judge.score_answer(
                question=q,
                answer=str(item["answer"]),
                context=str(item["context"]),
            )
            ok = _check_expectation(scores, dict(item["expect"]))
            if ok:
                passed += 1
            case_results.append(
                {
                    "case_id": item["case_id"],
                    "status": "ok",
                    "matched_expectation": ok,
                    "expectation": item["expect"],
                    "scores": scores.model_dump(),
                    "latency_ms": rec.latency_ms,
                    "cost_usd": rec.cost_usd,
                }
            )
        except Exception as exc:  # noqa: BLE001
            infra_errors += 1
            case_results.append(
                {
                    "case_id": item["case_id"],
                    "status": "error",
                    "matched_expectation": False,
                    "error": f"{type(exc).__name__}: {exc}",
                }
            )

    total = len(JUDGE_CALIBRATION_CASES)
    report = {
        "calibrated_at": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "judge_model_id": judge.pin_config.model_id,
        "accepted_response_models": judge.pin_config.accepted_response_models,
        "total_cases": total,
        "matched_cases": passed,
        "infra_errors": infra_errors,
        "agreement_rate": round(passed / total, 4) if total else 0.0,
        "results": case_results,
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    tmp = output_path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    tmp.replace(output_path)
    return report
