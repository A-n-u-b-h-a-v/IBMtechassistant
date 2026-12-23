"""Strictly read-only verifier for frozen configs/eval.v1.yaml and benchmark integrity."""

from __future__ import annotations

import argparse
import importlib.metadata
import json
import sys
from pathlib import Path
from typing import Any

import yaml

from techassist.evaluation.models import EvalConfig
from techassist.evaluation.redbooks_suite import verify_redbooks_suite
from techassist.llm.verify_pin import verify_llm_pin
from techassist.rag.pipeline import load_llm_pin_config
from techassist.rag.verify_baseline_config import verify_baseline_configs


def load_eval_config(path: Path | str) -> EvalConfig:
    """Load and validate an evaluation harness YAML configuration."""
    raw = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    return EvalConfig.model_validate(raw)


def verify_eval_config(
    config_path: Path = Path("configs/eval.v1.yaml"),
    *,
    repo_root: Path | None = None,
) -> dict[str, Any]:
    """Verify frozen evaluation config, pinned generator/judge, suites, and held-out lock."""
    root = (repo_root or Path.cwd()).resolve()
    cfg_abs = config_path if config_path.is_absolute() else (root / config_path)
    if not cfg_abs.is_file():
        raise FileNotFoundError(f"Evaluation config not found: {cfg_abs}")

    cfg = load_eval_config(cfg_abs)
    if not cfg.frozen:
        raise ValueError(f"Evaluation config {config_path} must have frozen: true.")
    if cfg.held_out_policy.allow_held_out_access:
        raise ValueError("held_out_policy.allow_held_out_access must remain False until TASK-FINAL-01.")
    if set(cfg.conditions) != {"closed_book", "oracle_context", "v0_naive", "v1_baseline"}:
        raise ValueError(f"Unexpected evaluation conditions: {cfg.conditions}")

    # Verify generator & judge pins, ensuring separate model identity and free/local cost tier.
    gen_pin_path = root / cfg.generator_pin_config
    judge_pin_path = root / cfg.judge_pin_config
    gen_errs = verify_llm_pin(gen_pin_path, repo_root=root)
    judge_errs = verify_llm_pin(judge_pin_path, repo_root=root)
    if gen_errs:
        raise ValueError(f"Generator LLM pin check failed: {gen_errs}")
    if judge_errs:
        raise ValueError(f"Judge LLM pin check failed: {judge_errs}")

    gen_pin = load_llm_pin_config(gen_pin_path)
    judge_pin = load_llm_pin_config(judge_pin_path)
    if gen_pin.model_id == judge_pin.model_id:
        raise ValueError(
            "Judge model must be separately pinned from generator model to avoid self-preference bias."
        )

    # Verify V0 & V1 frozen baseline configs cleanly.
    v0_abs = root / cfg.v0_config
    v1_abs = root / cfg.v1_config
    baseline_res = verify_baseline_configs([v0_abs, v1_abs], repo_root=root)

    # Verify Ragas pin if enabled.
    ragas_installed = importlib.metadata.version("ragas")
    if cfg.ragas.enabled and ragas_installed != cfg.ragas.ragas_version_pin:
        raise ValueError(
            f"Ragas version mismatch: installed={ragas_installed}, pinned={cfg.ragas.ragas_version_pin}"
        )

    # Verify every benchmark suite manifest, held-out lock, and corpus isolation.
    suite_summaries: dict[str, Any] = {}
    corpora_seen: set[str] = set()
    for suite_id, s_cfg in cfg.suites.items():
        if not s_cfg.held_out_locked or not s_cfg.excluded_from_knowledge_index:
            raise ValueError(
                f"Suite '{suite_id}' must enforce held_out_locked and excluded_from_knowledge_index."
            )
        if s_cfg.knowledge_corpus_id in corpora_seen:
            raise ValueError(
                f"Corpus isolation violated: '{s_cfg.knowledge_corpus_id}' shared across suites."
            )
        corpora_seen.add(s_cfg.knowledge_corpus_id)

        m_path = root / s_cfg.manifest_path
        if not m_path.is_file():
            raise FileNotFoundError(f"Suite manifest missing for '{suite_id}': {m_path}")

        if s_cfg.eval_format == "redbooks_suite":
            rb = verify_redbooks_suite(m_path, repo_root=root, verify_pdf_anchors=True)
            suite_summaries[suite_id] = {
                "total_questions": rb.total_questions,
                "splits": rb.counts_by_split,
                "categories": rb.counts_by_category,
                "suite_sha256": rb.suite_sha256,
            }
        else:
            raw = json.loads(m_path.read_text(encoding="utf-8"))
            if not raw.get("held_out_locked") or not raw.get("excluded_from_knowledge_index"):
                raise ValueError(f"Split manifest '{m_path}' lacks held_out_locked/isolation flags.")
            suite_summaries[suite_id] = {
                "counts": raw.get("counts"),
                "split_sha256": raw.get("split_sha256"),
            }

    return {
        "status": "verified",
        "eval_version": cfg.eval_version,
        "dataset_version": cfg.dataset_version,
        "generator_model_id": gen_pin.model_id,
        "judge_model_id": judge_pin.model_id,
        "ragas_version": ragas_installed,
        "conditions": cfg.conditions,
        "baseline_configs_verified": list(baseline_res["configs"].keys()),
        "suites": suite_summaries,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Verify frozen evaluation configuration read-only.")
    parser.add_argument(
        "config",
        nargs="?",
        type=Path,
        default=Path("configs/eval.v1.yaml"),
        help="Path to frozen eval config YAML.",
    )
    args = parser.parse_args(argv)
    res = verify_eval_config(args.config)
    print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
