"""Read-only verification CLI for frozen V0 and V1 baseline configurations."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from techassist.chunking.tokenizer import EmbeddingTokenizer
from techassist.llm.verify_pin import verify_llm_pin
from techassist.rag.models import BaselinePipelineConfig
from techassist.rag.pipeline import load_baseline_config, load_llm_pin_config
from techassist.rag.prompts import PROMPT_VERSION, compute_prompt_sha256, config_sha256


def verify_baseline_configs(
    config_paths: list[Path],
    *,
    repo_root: Path | None = None,
) -> dict[str, Any]:
    """Validate frozen V0/V1 configs, tokenizer limits, pinned LLM, and parity invariants."""
    if not config_paths:
        raise ValueError("Provide at least one baseline YAML config path.")
    root = (repo_root or Path.cwd()).resolve()

    loaded: list[tuple[Path, BaselinePipelineConfig]] = []
    summaries: dict[str, Any] = {}
    tokenizers_checked: dict[str, dict[str, Any]] = {}
    prompt_sha = compute_prompt_sha256()

    for raw_path in config_paths:
        cfg_path = raw_path if raw_path.is_absolute() else (root / raw_path)
        if not cfg_path.is_file():
            raise FileNotFoundError(f"Baseline config not found: {cfg_path}")
        cfg = load_baseline_config(cfg_path)
        if not cfg.frozen:
            raise ValueError(f"Baseline config {raw_path} must have frozen: true.")
        if (
            cfg.v2_features.reranking_enabled
            or cfg.v2_features.query_rewriting_enabled
            or cfg.v2_features.langgraph_enabled
        ):
            raise ValueError(
                f"Baseline config {raw_path} must not enable V2 features (reranking/rewriting/LangGraph)."
            )
        if cfg.prompt_version != PROMPT_VERSION:
            raise ValueError(
                f"Prompt version mismatch in {raw_path}: {cfg.prompt_version} != {PROMPT_VERSION}"
            )
        if cfg.embedding.dimension != 384 or cfg.embedding.model_name != "BAAI/bge-small-en-v1.5":
            raise ValueError(
                f"Baseline config {raw_path} must use 384-d BAAI/bge-small-en-v1.5 per TASK-HW-01 ADR."
            )

        tok = EmbeddingTokenizer(
            model_name=cfg.embedding.model_name,
            max_input_tokens=cfg.embedding.max_input_tokens,
        )
        tok_validation = tok.validate_chunk_params(
            cfg.chunking.chunk_size_tokens, cfg.chunking.chunk_overlap_tokens
        )
        if cfg.chunking.hard_max_tokens != tok.max_input_tokens:
            raise ValueError(
                f"hard_max_tokens ({cfg.chunking.hard_max_tokens}) != "
                f"tokenizer max_input_tokens ({tok.max_input_tokens})"
            )
        if tok.special_tokens_overhead != cfg.embedding.special_tokens_overhead:
            raise ValueError(
                f"special_tokens_overhead mismatch: config={cfg.embedding.special_tokens_overhead}, "
                f"actual={tok.special_tokens_overhead}"
            )
        tokenizers_checked[cfg.pipeline_id] = tok_validation

        pin_rel = Path(cfg.llm_pin_config)
        pin_abs = pin_rel if pin_rel.is_absolute() else (root / pin_rel)
        pin_errors = verify_llm_pin(pin_abs, repo_root=root)
        if pin_errors:
            raise ValueError(f"LLM pin verification failed for {pin_abs}: {pin_errors}")
        pin_cfg = load_llm_pin_config(pin_abs)

        if cfg.pipeline_id == "v0_naive":
            if cfg.chunking.strategy != "fixed_token" or cfg.retrieval.mode != "dense":
                raise ValueError("v0_naive must use fixed_token chunking and dense retrieval.")
            if cfg.retrieval.sparse_enabled or cfg.retrieval.fusion != "none":
                raise ValueError("v0_naive must not enable sparse retrieval or RRF fusion.")
        elif cfg.pipeline_id == "v1_baseline":
            if cfg.chunking.strategy != "boundary_aware" or cfg.retrieval.mode != "hybrid_rrf":
                raise ValueError("v1_baseline must use boundary_aware chunking and hybrid_rrf.")
            if not cfg.retrieval.sparse_enabled or cfg.retrieval.fusion != "rrf":
                raise ValueError("v1_baseline must enable sparse BM25 + RRF fusion.")

        loaded.append((raw_path, cfg))
        summaries[cfg.pipeline_id] = {
            "config_path": str(raw_path),
            "config_sha256": config_sha256(cfg.model_dump()),
            "ingestion_profile": cfg.ingestion_profile,
            "chunking": cfg.chunking.model_dump(),
            "retrieval": cfg.retrieval.model_dump(),
            "llm_model_id": pin_cfg.model_id,
            "llm_pin_sha256": config_sha256(pin_cfg.model_dump()),
            "tokenizer_validation": tok_validation,
        }

    # Verify experimental comparability invariants when V0 and V1 are verified together.
    by_id = {cfg.pipeline_id: cfg for _, cfg in loaded}
    if "v0_naive" in by_id and "v1_baseline" in by_id:
        v0, v1 = by_id["v0_naive"], by_id["v1_baseline"]
        if v0.dataset_version != v1.dataset_version:
            raise ValueError("v0_naive and v1_baseline must use the same dataset_version.")
        if v0.embedding.model_dump() != v1.embedding.model_dump():
            raise ValueError("v0_naive and v1_baseline must share identical embedding settings.")
        if v0.retrieval.top_k != v1.retrieval.top_k:
            raise ValueError("v0_naive and v1_baseline must share identical final retrieval depth top_k.")
        if v0.generation.max_context_tokens != v1.generation.max_context_tokens:
            raise ValueError("v0_naive and v1_baseline must share identical generation context budget.")
        if v0.llm_pin_config != v1.llm_pin_config:
            raise ValueError("v0_naive and v1_baseline must reference the same llm_pin_config.")
        if v0.prompt_version != v1.prompt_version:
            raise ValueError("v0_naive and v1_baseline must use the same prompt_version.")

    return {
        "status": "verified",
        "prompt_version": PROMPT_VERSION,
        "prompt_sha256": prompt_sha,
        "configs": summaries,
    }


def main(argv: list[str] | None = None) -> int:
    """Read-only CLI verification entrypoint for Genesis baseline-config-freeze gate."""
    parser = argparse.ArgumentParser(
        description="Verify frozen V0 and V1 baseline configurations read-only."
    )
    parser.add_argument("configs", nargs="+", type=Path, help="YAML config paths to verify.")
    args = parser.parse_args(argv)
    result = verify_baseline_configs(args.configs)
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
