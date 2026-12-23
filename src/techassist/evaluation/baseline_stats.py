"""Paired statistical comparisons, bootstrap CIs, and failure taxonomy helpers (TASK-BASE-02)."""

from __future__ import annotations

import math
import random
import statistics
from typing import Any


def paired_bootstrap_ci(
    deltas: list[float],
    *,
    n_resamples: int = 10000,
    seed: int = 42,
) -> dict[str, float | int | None]:
    """Compute paired mean delta, 95% percentile bootstrap CI, and win/tie/loss counts."""
    n = len(deltas)
    if n == 0:
        return {
            "n": 0,
            "mean_delta": None,
            "ci95_low": None,
            "ci95_high": None,
            "wins": 0,
            "ties": 0,
            "losses": 0,
        }

    wins = sum(1 for d in deltas if d > 1e-12)
    losses = sum(1 for d in deltas if d < -1e-12)
    ties = n - wins - losses
    mean_d = round(sum(deltas) / n, 4)

    if n == 1:
        return {
            "n": 1,
            "mean_delta": mean_d,
            "ci95_low": mean_d,
            "ci95_high": mean_d,
            "wins": wins,
            "ties": ties,
            "losses": losses,
        }

    rng = random.Random(seed)
    boot_means: list[float] = []
    for _ in range(n_resamples):
        sample_sum = sum(deltas[rng.randrange(n)] for _ in range(n))
        boot_means.append(sample_sum / n)
    boot_means.sort()

    def _interp_quantile(sorted_vals: list[float], q: float) -> float:
        pos = q * (len(sorted_vals) - 1)
        lo = math.floor(pos)
        hi = math.ceil(pos)
        if lo == hi:
            return sorted_vals[lo]
        frac = pos - lo
        return sorted_vals[lo] * (1.0 - frac) + sorted_vals[hi] * frac

    return {
        "n": n,
        "mean_delta": mean_d,
        "ci95_low": round(_interp_quantile(boot_means, 0.025), 4),
        "ci95_high": round(_interp_quantile(boot_means, 0.975), 4),
        "wins": wins,
        "ties": ties,
        "losses": losses,
    }


def holm_bonferroni_adjust(p_values: dict[str, float]) -> dict[str, float]:
    """Apply step-down Holm-Bonferroni multiple-comparison adjustment to named p-values."""
    if not p_values:
        return {}
    m = len(p_values)
    ordered = sorted(p_values.items(), key=lambda kv: float(kv[1]))
    adjusted_ordered: list[tuple[str, float]] = []
    running_max = 0.0
    for idx, (name, raw_p) in enumerate(ordered):
        adj = min(1.0, (m - idx) * float(raw_p))
        running_max = max(running_max, adj)
        adjusted_ordered.append((name, round(running_max, 6)))
    adj_map = dict(adjusted_ordered)
    return {k: adj_map[k] for k in p_values}


def paired_permutation_pvalue(
    deltas: list[float],
    *,
    n_resamples: int = 10000,
    seed: int = 42,
) -> float | None:
    """Two-sided paired sign-flip permutation p-value on per-question score differences."""
    non_zero = [d for d in deltas if abs(d) > 1e-12]
    n = len(non_zero)
    if n == 0:
        return 1.0 if deltas else None

    obs = abs(sum(non_zero) / len(deltas))
    rng = random.Random(seed)
    extreme = 0
    for _ in range(n_resamples):
        signed_sum = sum(d if rng.getrandbits(1) else -d for d in non_zero)
        if abs(signed_sum / len(deltas)) >= obs - 1e-12:
            extreme += 1
    return round((extreme + 1) / (n_resamples + 1), 4)


def exact_mcnemar_pvalue(b: int, c: int) -> float:
    """Two-sided exact binomial test p-value for paired binary discordant counts (b vs c)."""
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    # Sum binomial probabilities for tails <= k cleanly without integer overflow.
    one_side = sum(math.comb(n, i) * (0.5**n) for i in range(k + 1))
    return round(min(1.0, 2.0 * one_side), 6)


def compute_numeric_summary(values: list[float]) -> dict[str, float | int | None]:
    """Summarize numeric distributions cleanly (mean, median, p95, min, max)."""
    if not values:
        return {"count": 0, "mean": None, "p50": None, "p95": None, "min": None, "max": None}
    s = sorted(float(v) for v in values)
    p95_idx = max(0, min(len(s) - 1, int(0.95 * (len(s) - 1))))
    return {
        "count": len(s),
        "mean": round(statistics.mean(s), 4),
        "p50": round(statistics.median(s), 4),
        "p95": round(s[p95_idx], 4),
        "min": round(s[0], 4),
        "max": round(s[-1], 4),
    }


def compute_paired_comparison(
    v0_scores_by_qid: dict[str, float],
    v1_scores_by_qid: dict[str, float],
    *,
    binary_metric: bool = False,
) -> dict[str, Any]:
    """Compute paired V1 - V0 delta statistics across shared question IDs."""
    shared_ids = sorted(set(v0_scores_by_qid.keys()) & set(v1_scores_by_qid.keys()))
    deltas = [float(v1_scores_by_qid[qid]) - float(v0_scores_by_qid[qid]) for qid in shared_ids]
    v0_vals = [float(v0_scores_by_qid[qid]) for qid in shared_ids]
    v1_vals = [float(v1_scores_by_qid[qid]) for qid in shared_ids]

    ci = paired_bootstrap_ci(deltas)
    out: dict[str, Any] = {
        "n": len(shared_ids),
        "v0_mean": round(sum(v0_vals) / len(v0_vals), 4) if v0_vals else None,
        "v1_mean": round(sum(v1_vals) / len(v1_vals), 4) if v1_vals else None,
        "delta_v1_minus_v0": ci["mean_delta"],
        "ci95_low": ci["ci95_low"],
        "ci95_high": ci["ci95_high"],
        "wins_v1": ci["wins"],
        "ties": ci["ties"],
        "losses_v1": ci["losses"],
        "permutation_p_value": paired_permutation_pvalue(deltas),
    }
    if binary_metric:
        b = sum(1 for qid in shared_ids if v1_scores_by_qid[qid] > 0.5 and v0_scores_by_qid[qid] < 0.5)
        c = sum(1 for qid in shared_ids if v0_scores_by_qid[qid] > 0.5 and v1_scores_by_qid[qid] < 0.5)
        out["mcnemar_b_v1_only"] = b
        out["mcnemar_c_v0_only"] = c
        out["mcnemar_p_value"] = exact_mcnemar_pvalue(b, c)
    return out


def classify_failure_tags(
    record: dict[str, Any],
    *,
    judge_record: dict[str, Any] | None = None,
) -> list[str]:
    """Assign granular multi-label baseline failure categories (infra separated from quality)."""
    tags: list[str] = []
    comp_status = str(record.get("completion_status") or "")
    fail_cat = str(record.get("failure_category") or "none")
    if comp_status == "infra_error" or fail_cat.startswith("infra_"):
        tags.append(fail_cat if fail_cat.startswith("infra_") else "infra_error")
        return tags

    if comp_status in {"truncated", "empty"}:
        tags.append(f"generation_{comp_status}")

    is_unans = record.get("is_unanswerable")
    abstained = bool(record.get("abstained"))
    condition = str(record.get("condition") or "")

    if is_unans is False and abstained:
        tags.append("false_positive_abstention")
    elif is_unans is True and not abstained:
        tags.append("false_negative_abstention")

    gold_retrieved = record.get("gold_in_retrieved")
    gold_context = record.get("gold_in_assembled_context")
    if condition in {"v0_naive", "v1_baseline"} and is_unans is False:
        if gold_retrieved is False:
            tags.append("retrieval_miss")
        elif gold_context is False:
            tags.append("context_budget_truncation_miss")

    if record.get("invalid_citation_refs"):
        tags.append("invalid_citation_marker")
    cite_prec = record.get("citation_doc_precision")
    if cite_prec is not None and float(cite_prec) < 1.0:
        tags.append("distractor_or_wrong_doc_citation")

    if (
        record.get("product_version_tag")
        and is_unans is False
        and not abstained
        and record.get("product_version_hit") is False
    ):
        tags.append("product_version_mismatch")

    if judge_record and judge_record.get("judge_status") == "ok":
        scores = judge_record.get("scores") or {}
        if float(scores.get("unsupported_claim_rate", 0.0)) >= 0.5 or float(
            scores.get("faithfulness", 1.0)
        ) < 0.5:
            tags.append("unsupported_claim_or_unfaithful")
        if is_unans is False and not abstained and float(scores.get("correctness", 1.0)) < 0.5:
            if gold_context is True or condition == "oracle_context":
                tags.append("low_correctness_despite_gold_context")
            else:
                tags.append("low_correctness_overall")
    elif judge_record and judge_record.get("judge_status") in {
        "parse_error",
        "truncated",
        "infra_error",
    }:
        tags.append(f"judge_{judge_record['judge_status']}")

    # Context fragmentation heuristic: multiple chunks from same doc or >=3 chunks included
    ret_docs = record.get("retrieved_doc_ids") or []
    if (
        condition in {"v0_naive", "v1_baseline"}
        and len(ret_docs) >= 3
        and len(ret_docs) > len(set(ret_docs))
        and is_unans is False
        and record.get("gold_in_assembled_context")
        and (
            "low_correctness_despite_gold_context" in tags
            or "false_positive_abstention" in tags
        )
    ):
        tags.append("context_fragmentation_suspected")

    return tags
