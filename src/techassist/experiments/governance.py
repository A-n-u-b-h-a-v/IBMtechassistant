"""Pydantic governance models and durable Codex experiment registry for TASK-EXP-01."""

from __future__ import annotations

import hashlib
import json
import os
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel, Field

DEFAULT_CODEX_OUTPUTS_DIR = Path("/home/anubhav/Documents/Codex/2026-12-11/wh/outputs")


def utc_now() -> str:
    """Return canonical UTC timestamp string."""
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha256_file(path: Path) -> str:
    """Compute SHA-256 hex digest of a file."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def atomic_write_json(path: Path, payload: dict[str, Any]) -> None:
    """Write JSON atomically via temp file + os.replace."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(tmp, path)


def atomic_write_text(path: Path, text: str) -> None:
    """Write text atomically via temp file + os.replace."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)


class ExperimentProposal(BaseModel):
    """Pre-registered hypothesis, single variable, and acceptance gate for one V2 experiment."""

    experiment_id: str
    task_id: str = "TASK-EXP-01"
    track: str
    hypothesis: str
    observed_baseline_evidence: dict[str, Any] = Field(default_factory=dict)
    single_variable_changed: str
    baseline_control_id: str = "v1_baseline"
    split_evaluated: Literal["dev", "validation"] = "dev"
    held_out_locked: bool = True
    primary_metrics: list[str]
    acceptance_thresholds: dict[str, Any] = Field(default_factory=dict)
    pinned_configs: dict[str, str] = Field(default_factory=dict)


class AdoptionDecision(BaseModel):
    """Explicit governed adoption or rejection outcome preserving negative results."""

    experiment_id: str
    variant_id: str
    status: Literal["adopted_candidate_for_v2", "rejected", "inconclusive", "blocked"]
    passes_dev_gate: bool
    passes_validation_gate: bool | None = None
    rationale: str
    decided_at: str = Field(default_factory=utc_now)


class ExperimentResultSummary(BaseModel):
    """Structured outcome record linking proposal, paired metrics, trade-offs, and decision."""

    proposal: ExperimentProposal
    measured_metrics: dict[str, Any]
    tradeoffs: dict[str, Any] = Field(default_factory=dict)
    regression_analysis: dict[str, Any] = Field(default_factory=dict)
    decision: AdoptionDecision


def register_codex_rejected_experiments(
    *,
    repo_root: Path | None = None,
    codex_dir: Path = DEFAULT_CODEX_OUTPUTS_DIR,
    output_path: Path = Path("reports/experiments/codex_v2_rejected_registry_v1.json"),
) -> dict[str, Any]:
    """Archive all external Codex V2 negative results and Gemma retry state durably."""
    root = (repo_root or Path.cwd()).resolve()
    specs = [
        {
            "experiment_id": "CODEX-V2-RERANK-MINILM",
            "filename": "techassist-v2-rerank-results.json",
            "verdict": "rejected",
            "summary": (
                "Local Xenova/ms-marco-MiniLM-L-6-v2 (256 pair tokens, top-24 -> top-8) failed all "
                "3 gates: official Hit@1 -3.60 pp, Hit@8 -1.80 pp, MRR@8 -4.31 pp, added p95 +1412.5 ms."
            ),
        },
        {
            "experiment_id": "CODEX-V2-CONTEXT-DEDUP-1PERDOC",
            "filename": "techassist-v2-context-dedup-results.json",
            "verdict": "rejected",
            "summary": (
                "Global 1-chunk-per-doc rule saved 331.4 tok/Q on official dev (+1 win TRAIN_Q399) "
                "but collapsed provisional Redbooks page Hit -30.30 pp (10 page losses, p=0.0020)."
            ),
        },
        {
            "experiment_id": "CODEX-V2-SLIDING-WINDOW-LONG-QUERY",
            "filename": "techassist-v2-sliding-window-results.json",
            "verdict": "rejected_for_recall_operational_only",
            "summary": (
                "Mean-pooled 448/64 sliding-window BGE fixed 3/3 >512-token crashes on dev, but "
                "recovered 0/2 answerable gold docs in top-8 (+314 to +1051 ms latency)."
            ),
        },
        {
            "experiment_id": "CODEX-V2-ADJACENT-INSERTION",
            "filename": "techassist-v2-adjacent-passage-results.json",
            "verdict": "rejected",
            "summary": (
                "Inline neighbor insertion displaced 408 V1 chunks and 5 official gold docs "
                "(official gold_hit -1.50 pp, p=0.0625)."
            ),
        },
        {
            "experiment_id": "CODEX-V2-ADJACENT-APPEND-EXPANSION",
            "filename": "techassist-v2-adjacent-append-results.json",
            "verdict": "rejected",
            "summary": (
                "Append-only neighbor expansion kept all V1 chunks and recovered DEV_Q206 Cause (+229 "
                "tok/Q dev). Paired 3-case pilot + 12-pair blinded review yielded 0 wins, 11 ties, "
                "1 regression (TRAIN_Q331 dropped conditional license requirement), advance=false."
            ),
        },
        {
            "experiment_id": "CODEX-V2-APPEND-PILOT",
            "filename": "techassist-append-answer-pilot.json",
            "verdict": "diagnostic_pilot",
            "summary": "Unblinded 3-pair SenseNova pilot on DEV_Q206, TRAIN_Q320, train_1 (6 calls).",
        },
        {
            "experiment_id": "CODEX-V2-APPEND-BLIND-REVIEW",
            "filename": "techassist-append-blind-review.json",
            "verdict": "rejected",
            "summary": "12-pair blinded review (24 SenseNova calls): 0 wins, 11 ties, 1 regression, +336.7 tok/Q.",
        },
        {
            "experiment_id": "CODEX-STAGE3-SCORING-RETRY",
            "filename": "techassist-dev-scoring-retry.json",
            "verdict": "blocked",
            "summary": "Gemma 4 31B scoring resume stayed at 102/288 valid (5 length truncations at max_tokens=2048, HTTP 429 on pending items).",
        },
    ]

    entries: list[dict[str, Any]] = []
    for sp in specs:
        fpath = codex_dir / sp["filename"]
        exists = fpath.is_file()
        entries.append(
            {
                **sp,
                "source_path": str(fpath),
                "exists": exists,
                "sha256": sha256_file(fpath) if exists else None,
            }
        )

    payload = {
        "registry_version": "v1",
        "task_id": "TASK-EXP-01",
        "registered_at": utc_now(),
        "default_pipeline_preserved": "v1_baseline",
        "held_out_locked": True,
        "codex_artifacts_dir": str(codex_dir),
        "entries": entries,
    }
    out = output_path if output_path.is_absolute() else (root / output_path)
    atomic_write_json(out, payload)
    return payload
