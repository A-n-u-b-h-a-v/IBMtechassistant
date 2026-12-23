"""Complementary Ragas integration strictly using pinned judge LLM and local embeddings."""

from __future__ import annotations

import warnings
from typing import Any

from ragas import EvaluationDataset, SingleTurnSample, evaluate
from ragas.embeddings import LangchainEmbeddingsWrapper
from ragas.llms import LangchainLLMWrapper
from ragas.run_config import RunConfig

from techassist.indexing.embeddings import CachedFastEmbedEmbeddings


def _build_ragas_metrics(metric_names: list[str]) -> list[Any]:
    # Ragas 0.4.x LangchainLLMWrapper pairs cleanly with ragas.metrics classes;
    # collections expects InstructorBaseRagasLLM instead. Suppress deprecation noise cleanly.
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", DeprecationWarning)
        from ragas.metrics import (
            Faithfulness,
            LLMContextPrecisionWithReference,
            LLMContextRecall,
            ResponseRelevancy,
        )

    registry = {
        "faithfulness": Faithfulness(),
        "answer_relevancy": ResponseRelevancy(),
        "context_precision": LLMContextPrecisionWithReference(),
        "context_recall": LLMContextRecall(),
    }
    selected = []
    for name in metric_names:
        if name not in registry:
            raise ValueError(f"Unsupported Ragas metric '{name}'. Allowed: {sorted(registry)}")
        selected.append(registry[name])
    return selected


def run_ragas_evaluation(
    samples: list[dict[str, Any]],
    *,
    langchain_llm: Any,
    embeddings: CachedFastEmbedEmbeddings | Any,
    metric_names: list[str] | None = None,
    max_workers: int = 1,
    timeout_s: int = 60,
) -> dict[str, Any]:
    """Run complementary Ragas metrics over prepared SingleTurnSample dictionaries."""
    if not samples:
        return {"status": "skipped", "reason": "empty_samples", "scores": {}}

    names = metric_names or [
        "faithfulness",
        "answer_relevancy",
        "context_precision",
        "context_recall",
    ]
    st_samples = [
        SingleTurnSample(
            user_input=str(s["user_input"]),
            retrieved_contexts=[str(c) for c in (s.get("retrieved_contexts") or [""])],
            response=str(s["response"]),
            reference=str(s.get("reference") or ""),
        )
        for s in samples
    ]
    dataset = EvaluationDataset(samples=st_samples)

    try:
        ragas_llm = LangchainLLMWrapper(langchain_llm)
        ragas_emb = LangchainEmbeddingsWrapper(embeddings)
        metrics = _build_ragas_metrics(names)
        run_cfg = RunConfig(
            timeout=timeout_s,
            max_retries=2,
            max_wait=30,
            max_workers=max_workers,
        )
        result = evaluate(
            dataset=dataset,
            metrics=metrics,
            llm=ragas_llm,
            embeddings=ragas_emb,
            run_config=run_cfg,
            raise_exceptions=False,
            show_progress=False,
        )
        df = result.to_pandas()
        col_aliases = {
            "faithfulness": ("faithfulness",),
            "answer_relevancy": ("answer_relevancy", "response_relevancy"),
            "context_precision": ("context_precision", "llm_context_precision_with_reference"),
            "context_recall": ("context_recall", "llm_context_recall"),
        }
        summary: dict[str, float | None] = {}
        valid_counts: dict[str, int] = {}
        nan_failed_counts: dict[str, int] = {}
        completion_rates: dict[str, float] = {}
        total_valid = 0
        total_rows = len(df)
        for name in names:
            col = next((c for c in col_aliases.get(name, (name,)) if c in df.columns), None)
            if col is not None:
                vals = [float(v) for v in df[col].dropna().tolist()]
                v_cnt = len(vals)
                n_fail = max(0, total_rows - v_cnt)
                valid_counts[name] = v_cnt
                nan_failed_counts[name] = n_fail
                completion_rates[name] = round(v_cnt / max(total_rows, 1), 4)
                total_valid += v_cnt
                summary[name] = round(sum(vals) / v_cnt, 4) if vals else None
            else:
                valid_counts[name] = 0
                nan_failed_counts[name] = total_rows
                completion_rates[name] = 0.0
                summary[name] = None

        if total_valid == 0:
            return {
                "status": "infra_error",
                "reason": "all_metrics_nan_or_blocked_provider_limit",
                "sample_count": len(st_samples),
                "scores": summary,
                "valid_counts": valid_counts,
                "nan_failed_counts": nan_failed_counts,
                "completion_rates": completion_rates,
            }
        return {
            "status": "ok",
            "sample_count": len(st_samples),
            "scores": summary,
            "valid_counts": valid_counts,
            "nan_failed_counts": nan_failed_counts,
            "completion_rates": completion_rates,
            "per_sample": df.to_dict(orient="records"),
        }
    except Exception as exc:  # noqa: BLE001
        return {
            "status": "infra_error",
            "sample_count": len(st_samples),
            "scores": {},
            "error": f"{type(exc).__name__}: {exc}",
        }
