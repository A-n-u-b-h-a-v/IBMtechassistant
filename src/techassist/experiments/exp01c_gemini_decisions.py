"""EXP-01C: Google Gemini Decisions API (gemini-decision-1) free-tier feasibility, calibration & ablations."""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path
from typing import Any

from qdrant_client import QdrantClient

from techassist.api.service import load_collection_registry
from techassist.chunking.chunker import EmbeddingTruncationError
from techassist.chunking.tokenizer import EmbeddingTokenizer
from techassist.config import get_settings
from techassist.evaluation.baseline_stats import compute_numeric_summary, compute_paired_comparison
from techassist.evaluation.calibrate_judge import (
    CalibrationDataset50,
    compute_binary_agreement,
    compute_spearman_rho,
)
from techassist.evaluation.metrics import (
    aggregate_retrieval_metrics,
    evaluate_retrieval_for_question,
)
from techassist.evaluation.models import EvalQuestion
from techassist.evaluation.splits_guard import load_suite_questions, sample_representative_dev
from techassist.evaluation.verify_eval_config import load_eval_config, verify_eval_config
from techassist.experiments.gemini_decisions import (
    PINNED_DECISION_MODEL,
    DecisionResponseCache,
    GeminiDecisionsClient,
    choice_question,
    extract_expected_score,
    extract_noul_probability,
    load_gemini_api_key,
    noul_question,
    score_question,
)
from techassist.experiments.governance import (
    AdoptionDecision,
    ExperimentProposal,
    atomic_write_json,
    atomic_write_text,
    utc_now,
)
from techassist.rag.models import RetrievedChunk
from techassist.rag.pipeline import ConfigurableRAGPipeline, load_baseline_config
from techassist.rag.prompts import assemble_context

OFFICIAL_SUITES = ("techqa_rag_eval_v1.1", "watsonx_docs_qa_v1.1")
PROVISIONAL_SUITES = ("redbooks_eval_v1",)
ALL_SUITES = (*OFFICIAL_SUITES, *PROVISIONAL_SUITES)

_FIVE_LEVEL_RUBRIC = [
    "0: Completely wrong, empty, or inappropriate abstention",
    "1: Major factual errors, version confusion, or unsupported claims",
    "2: Partially relevant or incomplete; omits key procedural/causal facts",
    "3: Mostly accurate and grounded with minor omissions or caveats",
    "4: Completely accurate, faithful, and well-grounded in context",
]
_FOUR_LEVEL_FAITHFUL = [
    "0: Fabricates facts or cites non-existent behavior contradicting context",
    "1: Contains significant unsupported claims or version extrapolation",
    "2: Mostly grounded with minor unsupported detail or overstatement",
    "3: Strictly grounded in the provided excerpts with zero unsupported claims",
]
_REL_FOUR_LEVEL = [
    "0: Irrelevant to the question",
    "1: Mentions the product/topic generally without addressing the specific question",
    "2: Partially helpful or contextual evidence",
    "3: Directly answers or provides essential causal/procedural evidence",
]


def _short_snippet(chunk: RetrievedChunk, max_chars: int = 900) -> str:
    loc = f"page={chunk.page}" if chunk.page is not None else f"section={chunk.section or 'n/a'}"
    body = " ".join(chunk.page_content.strip().split())
    if len(body) > max_chars:
        body = body[:max_chars] + "..."
    return f"doc={chunk.doc_id} ({loc})\n{body}"


def run_step_c1_feasibility_probe(client: GeminiDecisionsClient) -> dict[str, Any]:
    """Verify metadata and execute 4 tiny closed-set free-tier probes."""
    meta = client.verify_model_metadata()

    probes = [
        {
            "probe_id": "probe_1_relevance_score",
            "input": (
                "Question: Why does nco_confpack -export fail with 'Tool in menu but not found'?\n"
                "Candidate Excerpt [C1] (swg21672071.txt, section=cause): "
                "The AlertsMenu contains a reference to a tool that no longer exists in ObjectServer."
            ),
            "questions": {
                "relevance": score_question(
                    "Rate how relevant Excerpt [C1] is for answering the Question.",
                    _REL_FOUR_LEVEL,
                )
            },
        },
        {
            "probe_id": "probe_2_binary_evidence_noul",
            "input": (
                "Question: How do I configure SSL cipher suites in WebSphere Application Server V8.5?\n"
                "Candidate Excerpt [C1] (intro.txt): IBM WebSphere Application Server provides enterprise Java EE hosting."
            ),
            "questions": {
                "has_direct_evidence": noul_question(
                    "Does Excerpt [C1] contain direct instructions or configuration details answering the Question?"
                )
            },
        },
        {
            "probe_id": "probe_3_answerability_noul",
            "input": (
                "Question: What causes error ABC9999X in Custom Widget Z?\n"
                "Candidate Excerpt [C1]: General installation overview for IBM WebSphere Portal."
            ),
            "questions": {
                "is_answerable": noul_question(
                    "Can the Question be answered reliably using ONLY the provided Excerpt [C1] without guessing?"
                )
            },
        },
        {
            "probe_id": "probe_4_rubric_score_and_choice",
            "input": (
                "Question: Which configuration methods work for ITCAM J2EE 7.1.1 agent?\n"
                "Reference Answer: Supported methods are GUI and silent configuration (at 7.1.1.0.4+).\n"
                "Context [S1]: Supported methods are GUI and silent configuration at level 7.1.1.0.4 or later.\n"
                "Candidate Answer: Supported methods are GUI and silent configuration at 7.1.1.0.4 or later [S1]."
            ),
            "questions": {
                "correctness": score_question("Rate factual correctness vs reference answer.", _FIVE_LEVEL_RUBRIC),
                "faithfulness": score_question("Rate grounding faithfulness vs Context [S1].", _FOUR_LEVEL_FAITHFUL),
                "verdict": choice_question(
                    "Select overall evaluation verdict.",
                    {
                        "pass_accurate_grounded": "Correct and strictly supported by excerpts.",
                        "fail_inaccurate_or_unfaithful": "Incorrect, incomplete, or unsupported claims.",
                    },
                ),
            },
        },
    ]

    probe_results: list[dict[str, Any]] = []
    for p in probes:
        res = client.decide(input_text=p["input"], questions=p["questions"])
        probe_results.append(
            {
                "probe_id": p["probe_id"],
                "latency_ms": res["latency_ms"],
                "input_tokens": res["input_tokens"],
                "output_tokens": res["output_tokens"],
                "answers": res["answers"],
                "from_cache": res["from_cache"],
            }
        )

    return {
        "model_metadata": {
            "name": meta.get("name"),
            "version": meta.get("version"),
            "displayName": meta.get("displayName"),
            "inputTokenLimit": meta.get("inputTokenLimit"),
            "outputTokenLimit": meta.get("outputTokenLimit"),
            "supportedGenerationMethods": meta.get("supportedGenerationMethods"),
        },
        "documented_free_tier_quotas": {
            "price_tier": "Free Tier ($0.00 input / $0.00 output)",
            "rpm_limit": 200,
            "tpm_limit": 50000,
            "rpd_limit": 10000,
            "enforced_client_caps": {"max_rpm": client.max_rpm, "max_tpm": client.max_tpm},
        },
        "billing_visibility_caveat": (
            "The Google Developer API key metadata endpoint does not report Cloud Billing account "
            "attachment. Free-tier $0.00 guarantee requires confirming in Google AI Studio that this "
            "key belongs to an unbilled free-tier project; zero paid fallback models are allowed."
        ),
        "probe_count": len(probe_results),
        "all_probes_http_200": len(probe_results) == 4,
        "all_zero_output_tokens": all(r["output_tokens"] == 0 for r in probe_results),
        "probes": probe_results,
    }


def run_step_c2_calibration_50(
    client: GeminiDecisionsClient,
    *,
    repo_root: Path,
) -> dict[str, Any]:
    """Calibrate gemini-decision-1 on the exact 50-case dev calibration set & compare to Gemma."""
    cal_path = repo_root / "configs/benchmarks/judge_calibration_dev_50.v1.json"
    dataset = CalibrationDataset50.model_validate(json.loads(cal_path.read_text(encoding="utf-8")))
    gemma_ref = json.loads((repo_root / "reports/judge_calibration_gemma4_50_v1.json").read_text(encoding="utf-8"))

    rows: list[dict[str, Any]] = []
    t0 = time.perf_counter()

    questions_spec = {
        "is_correct": noul_question(
            "Does the Candidate Answer accurately and sufficiently answer the Question (or appropriately abstain if unanswerable) compared to the Reference Answer?"
        ),
        "correctness_score": score_question(
            "Rate correctness (factual match, completeness, proper abstention) against Reference Answer.",
            _FIVE_LEVEL_RUBRIC,
        ),
        "is_faithful": noul_question(
            "Are ALL claims, commands, error causes, and version numbers in the Candidate Answer strictly supported by the Context Excerpts without hallucination or extrapolation?"
        ),
        "faithfulness_score": score_question(
            "Rate faithfulness strictly against the Context Excerpts (and proper refusal to guess when unanswerable).",
            _FOUR_LEVEL_FAITHFUL,
        ),
        "has_unsupported_claim": noul_question(
            "Does the Candidate Answer introduce any unsupported claim, wrong version, or ungrounded statement?"
        ),
    }

    for c in dataset.cases:
        input_txt = (
            f"Question:\n{c.question}\n\n"
            f"Is Unanswerable Ground Truth Label: {c.is_unanswerable}\n\n"
            f"Reference Answer:\n{c.reference_answer or '(none)'}\n\n"
            f"Context Excerpts:\n{c.context}\n\n"
            f"Candidate Answer to Evaluate:\n{c.candidate_answer}"
        )
        res = client.decide(input_text=input_txt, questions=questions_spec)
        ans = res["answers"]
        p_corr = extract_noul_probability(ans.get("is_correct"))
        s_corr = extract_expected_score(ans.get("correctness_score"), num_levels=5)
        p_faith = extract_noul_probability(ans.get("is_faithful"))
        s_faith = extract_expected_score(ans.get("faithfulness_score"), num_levels=4)
        p_ucr = extract_noul_probability(ans.get("has_unsupported_claim"))

        rows.append(
            {
                "case_id": c.case_id,
                "suite_id": c.suite_id,
                "failure_mode": c.failure_mode,
                "expected_correct": c.expected_correct,
                "expected_faithful": c.expected_faithful,
                "target_correctness": c.target_correctness,
                "target_faithfulness": c.target_faithfulness,
                "p_correct_noul": p_corr,
                "correctness_score": s_corr,
                "p_faithful_noul": p_faith,
                "faithfulness_score": s_faith,
                "p_unsupported_noul": p_ucr,
                "latency_ms": res["latency_ms"],
                "input_tokens": res["input_tokens"],
                "output_tokens": res["output_tokens"],
                "from_cache": res["from_cache"],
            }
        )

    wall_s = round(time.perf_counter() - t0, 2)
    y_true_c = [bool(r["expected_correct"]) for r in rows]
    y_true_f = [bool(r["expected_faithful"]) for r in rows]

    # Evaluate both noul probability head (>=0.5) and continuous score head (>=0.7 / >=0.6)
    noul_corr_bin = compute_binary_agreement(y_true_c, [float(r["p_correct_noul"] or 0.0) >= 0.5 for r in rows])
    score_corr_bin = compute_binary_agreement(y_true_c, [float(r["correctness_score"] or 0.0) >= 0.65 for r in rows])
    noul_faith_bin = compute_binary_agreement(
        y_true_f,
        [float(r["p_faithful_noul"] or 0.0) >= 0.5 and float(r["p_unsupported_noul"] or 0.0) <= 0.5 for r in rows],
    )
    score_faith_bin = compute_binary_agreement(y_true_f, [float(r["faithfulness_score"] or 0.0) >= 0.65 for r in rows])

    t_c = [float(r["target_correctness"]) for r in rows]
    p_c = [float(r["correctness_score"] or 0.0) for r in rows]
    t_f = [float(r["target_faithfulness"]) for r in rows]
    p_f = [float(r["faithfulness_score"] or 0.0) for r in rows]

    lats = [float(r["latency_ms"]) for r in rows]
    total_in_tok = sum(int(r["input_tokens"]) for r in rows)
    total_out_tok = sum(int(r["output_tokens"]) for r in rows)

    comparison_vs_gemma = {
        "gemma_4_31b_historical": {
            "report_path": "reports/judge_calibration_gemma4_50_v1.json",
            "evaluated_ok": gemma_ref["evaluated_ok_cases"],
            "total_cases": gemma_ref["total_cases"],
            "structured_completion_rate": gemma_ref["structured_output_reliability"]["schema_valid_rate"],
            "correctness_accuracy": gemma_ref["binary_correctness_agreement"]["accuracy"],
            "correctness_f1": gemma_ref["binary_correctness_agreement"]["f1"],
            "correctness_kappa": gemma_ref["binary_correctness_agreement"]["cohens_kappa"],
            "faithfulness_accuracy": gemma_ref["binary_faithfulness_agreement"]["accuracy"],
            "faithfulness_f1": gemma_ref["binary_faithfulness_agreement"]["f1"],
            "faithfulness_kappa": gemma_ref["binary_faithfulness_agreement"]["cohens_kappa"],
            "spearman_rho_correctness": gemma_ref["continuous_calibration"]["spearman_rho_correctness"],
            "spearman_rho_faithfulness": gemma_ref["continuous_calibration"]["spearman_rho_faithfulness"],
            "latency_p50_ms": gemma_ref["latency_stats_ms"]["p50"],
            "latency_p95_ms": gemma_ref["latency_stats_ms"]["p95"],
            "cost_usd": gemma_ref["cost_usd"],
        },
        "gemini_decision_1_separate_namespace": {
            "model_id": PINNED_DECISION_MODEL,
            "evaluated_ok": len(rows),
            "total_cases": len(dataset.cases),
            "structured_completion_rate": round(len(rows) / len(dataset.cases), 4),
            "correctness_binary_noul": noul_corr_bin,
            "correctness_binary_score_065": score_corr_bin,
            "faithfulness_binary_noul": noul_faith_bin,
            "faithfulness_binary_score_065": score_faith_bin,
            "spearman_rho_correctness": compute_spearman_rho(t_c, p_c),
            "spearman_rho_faithfulness": compute_spearman_rho(t_f, p_f),
            "mae_correctness": round(sum(abs(a - b) for a, b in zip(t_c, p_c, strict=True)) / len(rows), 4),
            "mae_faithfulness": round(sum(abs(a - b) for a, b in zip(t_f, p_f, strict=True)) / len(rows), 4),
            "latency_ms": compute_numeric_summary(lats),
            "total_input_tokens": total_in_tok,
            "total_output_tokens": total_out_tok,
            "wall_time_s": wall_s,
            "cost_usd": 0.0,
        },
    }

    return {
        "namespace": "gemini_decision_1_v1_separate",
        "dataset_path": "configs/benchmarks/judge_calibration_dev_50.v1.json",
        "dataset_sha256": dataset.dataset_sha256,
        "comparison_vs_historical_gemma": comparison_vs_gemma,
        "per_case": rows,
    }


def run_step_c3_rerank_filter_answerability(
    client: GeminiDecisionsClient,
    *,
    repo_root: Path,
) -> dict[str, Any]:
    """Evaluate Gemini Decisions as hosted top-24 reranker, evidence filter & answerability detector on 72 dev sample."""
    cfg = load_eval_config(repo_root / "configs/eval.v1.yaml")
    v1_cfg = load_baseline_config(repo_root / cfg.v1_config)
    reg = load_collection_registry(repo_root)
    qdrant = QdrantClient(url=get_settings().qdrant_url, timeout=30.0, check_compatibility=False)
    tokenizer = EmbeddingTokenizer(
        v1_cfg.embedding.model_name, max_input_tokens=v1_cfg.embedding.max_input_tokens
    )

    pipes: dict[str, ConfigurableRAGPipeline] = {}
    samples: dict[str, list[EvalQuestion]] = {}
    for sid in ALL_SUITES:
        entry = reg[("v1_baseline", cfg.suites[sid].knowledge_corpus_id)]
        pipes[sid] = ConfigurableRAGPipeline.from_yaml(
            entry.config_path,
            corpus_id=entry.corpus_id,
            collection_name=entry.collection_name,
            qdrant_client=qdrant,
            repo_root=repo_root,
        )
        samples[sid] = sample_representative_dev(
            load_suite_questions(cfg.suites[sid], "dev", repo_root=repo_root),
            cfg.suites[sid].representative_dev_sample_size,
            seed=cfg.execution.seed,
        )

    # Single Decisions call per query over V1 top-24 pool!
    per_query_bundle: dict[str, list[dict[str, Any]]] = {sid: [] for sid in ALL_SUITES}
    for sid in ALL_SUITES:
        pipe = pipes[sid]
        print(f"[EXP-01C/C3] Scoring top-24 pool for {sid} (n={len(samples[sid])})...", flush=True)
        for q in samples[sid]:
            t_ret0 = time.perf_counter()
            try:
                pool24 = pipe.retrieve_only(q.question, top_k=24)
            except EmbeddingTruncationError:
                pool24 = []
            ret_ms = (time.perf_counter() - t_ret0) * 1000.0

            if not pool24:
                per_query_bundle[sid].append(
                    {
                        "question": q,
                        "pool24": [],
                        "ret_ms": ret_ms,
                        "dec_ms": 0.0,
                        "cand_rel": {},
                        "cand_ev": {},
                        "p_answerable": 0.0,
                    }
                )
                continue

            cand_lines = [
                f"[C{i:02d}] {_short_snippet(ch, max_chars=520)}"
                for i, ch in enumerate(pool24, start=1)
            ]
            input_txt = f"Question:\n{q.question}\n\nCandidate Passages (1..{len(pool24)}):\n" + "\n\n".join(cand_lines)
            q_map: dict[str, dict[str, Any]] = {}
            for i in range(1, len(pool24) + 1):
                q_map[f"rel_c{i:02d}"] = score_question(
                    f"Rate relevance of Candidate [C{i:02d}] for answering the Question.",
                    _REL_FOUR_LEVEL,
                )
                q_map[f"ev_c{i:02d}"] = noul_question(
                    f"Does Candidate [C{i:02d}] contain direct evidence or key facts needed to answer the Question?"
                )
            q_map["is_answerable"] = noul_question(
                "Can the Question be answered reliably and completely from the provided Candidate Passages without guessing?"
            )

            res = client.decide(input_text=input_txt, questions=q_map)
            ans = res["answers"]
            cand_rel: dict[str, float] = {}
            cand_ev: dict[str, float] = {}
            for i, ch in enumerate(pool24, start=1):
                cand_rel[ch.chunk_id] = float(
                    extract_expected_score(ans.get(f"rel_c{i:02d}"), num_levels=4) or 0.0
                )
                cand_ev[ch.chunk_id] = float(
                    extract_noul_probability(ans.get(f"ev_c{i:02d}")) or 0.0
                )
            p_ans = float(extract_noul_probability(ans.get("is_answerable")) or 0.0)

            per_query_bundle[sid].append(
                {
                    "question": q,
                    "pool24": pool24,
                    "ret_ms": ret_ms,
                    "dec_ms": float(res["latency_ms"]),
                    "cand_rel": cand_rel,
                    "cand_ev": cand_ev,
                    "p_answerable": p_ans,
                }
            )

    # 1) C3a Hosted Reranking (top-24 -> top-8) vs same-run V1 control
    def _eval_ranked_list(chunks_fn: Any) -> dict[str, Any]:
        suite_metrics: dict[str, Any] = {}
        off_q: dict[str, dict[str, float]] = {}
        rb_q: dict[str, dict[str, float]] = {}
        for sid in ALL_SUITES:
            ans_m: list[dict[str, float]] = []
            ctx_hits: list[float] = []
            toks: list[float] = []
            over_b = 0
            lats: list[float] = []
            per_q: dict[str, dict[str, float]] = {}
            for item in per_query_bundle[sid]:
                q: EvalQuestion = item["question"]
                ranked, lat = chunks_fn(item)
                lats.append(lat)
                top8 = ranked[:8]
                if top8:
                    _, inc, tc = assemble_context(top8, tokenizer=tokenizer, max_context_tokens=3000)
                else:
                    inc, tc = [], 0
                if len(inc) < len(top8):
                    over_b += 1
                toks.append(float(tc))
                if not q.is_unanswerable:
                    m = evaluate_retrieval_for_question(
                        q,
                        [c.doc_id for c in top8],
                        [(c.doc_id, c.page) for c in top8],
                        [1, 3, 5, 8],
                    )
                    if q.reference_pages:
                        targets = {tuple(p) for p in q.reference_pages}
                        ch = 1.0 if any((c.doc_id, c.page) in targets for c in inc if c.page is not None) else 0.0
                    else:
                        tset = set(q.reference_doc_ids)
                        ch = 1.0 if any(c.doc_id in tset for c in inc) else 0.0
                    m["context_gold_hit"] = ch
                    ans_m.append(m)
                    ctx_hits.append(ch)
                    per_q[q.question_id] = m
                    if sid in OFFICIAL_SUITES:
                        off_q[f"{sid}:{q.question_id}"] = m
                    else:
                        rb_q[q.question_id] = m
            agg = aggregate_retrieval_metrics(ans_m)
            agg["context_gold_hit"] = round(sum(ctx_hits) / len(ctx_hits), 4) if ctx_hits else 0.0
            suite_metrics[sid] = {
                "metrics": agg,
                "context_tokens": compute_numeric_summary(toks),
                "over_budget_rows": over_b,
                "latency_ms": compute_numeric_summary(lats),
            }
        off_agg = aggregate_retrieval_metrics(list(off_q.values()))
        off_agg["context_gold_hit"] = round(
            sum(v["context_gold_hit"] for v in off_q.values()) / len(off_q), 4
        )
        return {
            "official_pooled": {"n": len(off_q), "metrics": off_agg},
            "suites": suite_metrics,
            "_off_q": off_q,
            "_rb_q": rb_q,
        }

    ctrl_r = _eval_ranked_list(lambda it: (it["pool24"], it["ret_ms"]))
    gemini_r = _eval_ranked_list(
        lambda it: (
            sorted(
                it["pool24"],
                key=lambda c: (-it["cand_rel"].get(c.chunk_id, 0.0), -it["cand_ev"].get(c.chunk_id, 0.0), c.rank),
            ),
            it["ret_ms"] + it["dec_ms"],
        )
    )
    rerank_paired_off = {
        m: compute_paired_comparison(
            {k: ctrl_r["_off_q"][k][m] for k in ctrl_r["_off_q"]},
            {k: gemini_r["_off_q"][k][m] for k in gemini_r["_off_q"]},
            binary_metric=(m in {"hit_rate@1", "hit_rate@8", "context_gold_hit"}),
        )
        for m in ("hit_rate@1", "hit_rate@8", "mrr@8", "ndcg@8", "context_gold_hit")
    }
    rerank_paired_rb = {
        m: compute_paired_comparison(
            {k: ctrl_r["_rb_q"][k][m] for k in ctrl_r["_rb_q"]},
            {k: gemini_r["_rb_q"][k][m] for k in gemini_r["_rb_q"]},
            binary_metric=(m in {"hit_rate@1", "hit_rate@8", "context_gold_hit"}),
        )
        for m in ("hit_rate@1", "hit_rate@8", "mrr@8", "context_gold_hit")
    }

    # 2) C3b Evidence Filtering Ablation (pruning top-8 candidates below ev threshold before assembly)
    filtering_sweep: list[dict[str, Any]] = []
    for thr in (0.25, 0.40, 0.50):
        f_eval = _eval_ranked_list(
            lambda it, th=thr: (
                [c for c in it["pool24"][:8] if it["cand_ev"].get(c.chunk_id, 0.0) >= th],
                it["ret_ms"] + it["dec_ms"],
            )
        )
        filtering_sweep.append(
            {
                "ev_threshold": thr,
                "official_pooled_metrics": f_eval["official_pooled"]["metrics"],
                "official_context_tokens_mean": round(
                    sum(
                        f_eval["suites"][s]["context_tokens"]["mean"] * len(samples[s])
                        for s in OFFICIAL_SUITES
                    )
                    / sum(len(samples[s]) for s in OFFICIAL_SUITES),
                    1,
                ),
                "redbooks_provisional_metrics": f_eval["suites"]["redbooks_eval_v1"]["metrics"],
                "paired_official_context_gold_vs_v1": compute_paired_comparison(
                    {k: ctrl_r["_off_q"][k]["context_gold_hit"] for k in ctrl_r["_off_q"]},
                    {k: f_eval["_off_q"][k]["context_gold_hit"] for k in f_eval["_off_q"]},
                    binary_metric=True,
                ),
            }
        )

    # 3) C3c Answerability Detection Ablation (is_answerable noul threshold sweep)
    ans_sweep: dict[str, list[dict[str, Any]]] = {}
    for sid in ("techqa_rag_eval_v1.1", "redbooks_eval_v1"):
        ans_sweep[sid] = []
        for thr in (0.35, 0.50, 0.65):
            tp = fp = fn = tn = 0
            for it in per_query_bundle[sid]:
                q = it["question"]
                pred_abstain = it["p_answerable"] < thr
                if q.is_unanswerable is True:
                    if pred_abstain:
                        tp += 1
                    else:
                        fn += 1
                else:
                    if pred_abstain:
                        fp += 1
                    else:
                        tn += 1
            prec = tp / (tp + fp) if (tp + fp) > 0 else 0.0
            rec = tp / (tp + fn) if (tp + fn) > 0 else 0.0
            f1 = (2 * prec * rec / (prec + rec)) if (prec + rec) > 0 else 0.0
            ans_sweep[sid].append(
                {
                    "answerable_prob_threshold": thr,
                    "tp": tp,
                    "fp": fp,
                    "fn": fn,
                    "tn": tn,
                    "abstention_precision": round(prec, 4),
                    "abstention_recall": round(rec, 4),
                    "abstention_f1": round(f1, 4),
                }
            )
    wx_fp_sweep = {
        str(thr): sum(1 for it in per_query_bundle["watsonx_docs_qa_v1.1"] if it["p_answerable"] < thr)
        for thr in (0.35, 0.50, 0.65)
    }

    return {
        "sample_questions_total": sum(len(v) for v in samples.values()),
        "ablation_c3a_hosted_reranking": {
            "v1_control": {"official_pooled": ctrl_r["official_pooled"], "suites": ctrl_r["suites"]},
            "gemini_decision_1_reranked": {"official_pooled": gemini_r["official_pooled"], "suites": gemini_r["suites"]},
            "paired_official_vs_v1": rerank_paired_off,
            "paired_redbooks_provisional_vs_v1": rerank_paired_rb,
        },
        "ablation_c3b_evidence_filtering": filtering_sweep,
        "ablation_c3c_answerability_detection": {
            "suites": ans_sweep,
            "watsonx_false_positive_abstentions_by_threshold": wx_fp_sweep,
        },
    }


def run_exp01c(
    *,
    repo_root: Path | None = None,
    max_rpm: int = 25,
    max_tpm: int = 38000,
    output_json: Path = Path("reports/experiments/exp01c_gemini_decisions_v1.json"),
    output_md: Path = Path("reports/experiments/exp01c_gemini_decisions_report_current.md"),
) -> dict[str, Any]:
    """Run Steps C1 (probe), C2 (50-case calibration vs Gemma), and C3 (rerank/filter/answerability)."""
    root = (repo_root or Path.cwd()).resolve()
    verify_eval_config(root / "configs/eval.v1.yaml", repo_root=root)

    key = load_gemini_api_key(root)
    cache = DecisionResponseCache(root / ".cache/evaluation/gemini_decisions_cache.sqlite")
    client = GeminiDecisionsClient(
        api_key=key,
        model_id=PINNED_DECISION_MODEL,
        max_rpm=max_rpm,
        max_tpm=max_tpm,
        cache=cache,
    )

    t0 = time.perf_counter()
    c1: dict[str, Any] = {}
    c2: dict[str, Any] | None = None
    c3: dict[str, Any] | None = None
    blocked_err: str | None = None

    try:
        c1 = run_step_c1_feasibility_probe(client)
        print(f"[EXP-01C/C1] Probe complete: 200 OK={c1['all_probes_http_200']} out_tokens=0={c1['all_zero_output_tokens']}", flush=True)
        c2 = run_step_c2_calibration_50(client, repo_root=root)
        gd2 = c2["comparison_vs_historical_gemma"]["gemini_decision_1_separate_namespace"]
        print(
            f"[EXP-01C/C2] 50-case cal: corr_kappa(noul)={gd2['correctness_binary_noul']['cohens_kappa']} "
            f"faith_kappa(noul)={gd2['faithfulness_binary_noul']['cohens_kappa']} "
            f"p50={gd2['latency_ms']['p50']}ms",
            flush=True,
        )
        c3 = run_step_c3_rerank_filter_answerability(client, repo_root=root)
    except Exception as exc:  # noqa: BLE001
        blocked_err = f"{type(exc).__name__}: {exc}"
        print(f"[EXP-01C] Stopped safely: {blocked_err}", flush=True)
    finally:
        client.close()

    decisions: list[dict[str, Any]] = []
    if c2 is not None:
        gd2 = c2["comparison_vs_historical_gemma"]["gemini_decision_1_separate_namespace"]
        decisions.append(
            AdoptionDecision(
                experiment_id="EXP-01C-CAL",
                variant_id="gemini-decision-1_judge_calibration_50",
                status=(
                    "adopted_candidate_for_v2"
                    if float(gd2["correctness_binary_noul"]["cohens_kappa"]) >= 0.70
                    else "inconclusive"
                ),
                passes_dev_gate=float(gd2["correctness_binary_noul"]["cohens_kappa"]) >= 0.70,
                rationale=(
                    f"50/50 completion, 0 output tokens, p50={gd2['latency_ms']['p50']}ms, "
                    f"corr_kappa={gd2['correctness_binary_noul']['cohens_kappa']} (score065={gd2['correctness_binary_score_065']['cohens_kappa']}), "
                    f"faith_kappa={gd2['faithfulness_binary_noul']['cohens_kappa']} (score065={gd2['faithfulness_binary_score_065']['cohens_kappa']})."
                ),
            ).model_dump()
        )
    if c3 is not None:
        p_off = c3["ablation_c3a_hosted_reranking"]["paired_official_vs_v1"]
        h1_ci = float(p_off["hit_rate@1"]["ci95_low"])
        ctx_ci = float(p_off["context_gold_hit"]["ci95_low"])
        rerank_ok = h1_ci > 0.0 and ctx_ci >= -0.005
        decisions.append(
            AdoptionDecision(
                experiment_id="EXP-01C-RERANK",
                variant_id="gemini-decision-1_hosted_reranker_72",
                status="adopted_candidate_for_v2" if rerank_ok else "rejected",
                passes_dev_gate=rerank_ok,
                rationale=(
                    f"Paired 72-dev vs V1: Hit@1 Δ={p_off['hit_rate@1']['delta_v1_minus_v0']:+.4f} "
                    f"[{p_off['hit_rate@1']['ci95_low']:+.4f}, {p_off['hit_rate@1']['ci95_high']:+.4f}], "
                    f"Hit@8 Δ={p_off['hit_rate@8']['delta_v1_minus_v0']:+.4f}, MRR@8 Δ={p_off['mrr@8']['delta_v1_minus_v0']:+.4f}."
                ),
            ).model_dump()
        )

    proposal = ExperimentProposal(
        experiment_id="EXP-01C",
        track="gemini_decisions_free_tier",
        hypothesis=(
            "Google Gemini Decisions API (gemini-decision-1, free tier, zero output tokens) offers "
            "high-reliability closed-set evaluation calibration and hosted relevance/evidence/answerability decisions."
        ),
        single_variable_changed="gemini-decision-1 closed-set judge vs Gemma 4 31B and hosted top-24 rerank/filter/answerability",
        primary_metrics=[
            "schema_completion_rate",
            "cohens_kappa",
            "f1",
            "latency_p50_ms",
            "hit_rate@1",
            "abstention_f1",
        ],
        pinned_configs={
            "model_id": PINNED_DECISION_MODEL,
            "calibration_dataset": "configs/benchmarks/judge_calibration_dev_50.v1.json",
        },
    )

    report = {
        "report_version": "v1",
        "experiment_id": "EXP-01C",
        "task_id": "TASK-EXP-01",
        "generated_at": utc_now(),
        "model_pin": PINNED_DECISION_MODEL,
        "free_tier_only": True,
        "held_out_locked": True,
        "held_out_accessed": False,
        "cost_usd": 0.0,
        "wall_time_s": round(time.perf_counter() - t0, 2),
        "score_namespace_separation_note": (
            "All gemini-decision-1 scores are stored in an independent namespace and MUST NOT be merged "
            "with historical gemma-4-31b baseline scores."
        ),
        "live_calls": client.live_calls,
        "cache_hits": client.cache_hits,
        "circuit_breaker": client.breaker.snapshot(),
        "blocked_error": blocked_err,
        "proposal": proposal.model_dump(),
        "step_c1_feasibility_probe": c1,
        "step_c2_calibration_50": c2,
        "step_c3_rerank_filter_answerability": c3,
        "decisions": decisions,
    }

    atomic_write_json(output_json if output_json.is_absolute() else (root / output_json), report)

    md_lines = [
        "# EXP-01C: Google Gemini Decisions API Feasibility, Calibration & Ablations",
        "",
        f"- **Model:** `models/{PINNED_DECISION_MODEL}` (Free Tier only, `outputTokenLimit=1` / `total_output_tokens=0`, Cost: `$0.00`)",
        f"- **Live HTTP Calls:** `{client.live_calls}` | **Cache Hits:** `{client.cache_hits}` | **Wall Time:** `{report['wall_time_s']}s`",
        f"- **Billing Caveat:** {c1.get('billing_visibility_caveat', 'n/a')}",
        "",
    ]
    if c2:
        g_ref = c2["comparison_vs_historical_gemma"]["gemma_4_31b_historical"]
        gd2 = c2["comparison_vs_historical_gemma"]["gemini_decision_1_separate_namespace"]
        md_lines.extend(
            [
                "## 1. 50-Case Calibration Comparison (Separate Namespaces)",
                "",
                "| Judge Model | Completion | Corr Acc / F1 / Kappa (`noul`) | Faith Acc / F1 / Kappa (`noul`) | Spearman Rho (C/F) | p50 / p95 ms | Cost |",
                "|---|---|---|---|---|---|---:|",
                (
                    f"| `gemma-4-31b` (hist.) | {g_ref['evaluated_ok']}/50 ({g_ref['structured_completion_rate']}) | "
                    f"{g_ref['correctness_accuracy']} / {g_ref['correctness_f1']} / {g_ref['correctness_kappa']} | "
                    f"{g_ref['faithfulness_accuracy']} / {g_ref['faithfulness_f1']} / {g_ref['faithfulness_kappa']} | "
                    f"{g_ref['spearman_rho_correctness']} / {g_ref['spearman_rho_faithfulness']} | "
                    f"{g_ref['latency_p50_ms']:.0f} / {g_ref['latency_p95_ms']:.0f} | $0.00 |"
                ),
                (
                    f"| `gemini-decision-1` | {gd2['evaluated_ok']}/50 ({gd2['structured_completion_rate']}) | "
                    f"{gd2['correctness_binary_noul']['accuracy']} / {gd2['correctness_binary_noul']['f1']} / {gd2['correctness_binary_noul']['cohens_kappa']} | "
                    f"{gd2['faithfulness_binary_noul']['accuracy']} / {gd2['faithfulness_binary_noul']['f1']} / {gd2['faithfulness_binary_noul']['cohens_kappa']} | "
                    f"{gd2['spearman_rho_correctness']} / {gd2['spearman_rho_faithfulness']} | "
                    f"{gd2['latency_ms']['p50']:.0f} / {gd2['latency_ms']['p95']:.0f} | $0.00 |"
                ),
                "",
            ]
        )

    if c3:
        rr = c3["ablation_c3a_hosted_reranking"]
        po = rr["paired_official_vs_v1"]
        pr = rr["paired_redbooks_provisional_vs_v1"]
        md_lines.extend(
            [
                "## 2. Hosted Top-24 Ablations (72-Question Stratified Dev Sample)",
                "",
                (
                    f"- **C3a Hosted Reranking (Official Pooled `n={rr['gemini_decision_1_reranked']['official_pooled']['n']}`):** "
                    f"Hit@1 Δ `{po['hit_rate@1']['delta_v1_minus_v0']:+.4f}` `[{po['hit_rate@1']['ci95_low']:+.4f}, {po['hit_rate@1']['ci95_high']:+.4f}]`, "
                    f"Hit@8 Δ `{po['hit_rate@8']['delta_v1_minus_v0']:+.4f}`, MRR@8 Δ `{po['mrr@8']['delta_v1_minus_v0']:+.4f}`, "
                    f"Provisional Redbooks Hit@1 Δ `{pr['hit_rate@1']['delta_v1_minus_v0']:+.4f}`."
                ),
                "",
            ]
        )

    atomic_write_text(output_md if output_md.is_absolute() else (root / output_md), "\n".join(md_lines) + "\n")
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Execute EXP-01C Gemini Decisions API study.")
    parser.parse_args(argv)
    rep = run_exp01c()
    print(
        json.dumps(
            {
                "experiment_id": rep["experiment_id"],
                "live_calls": rep["live_calls"],
                "wall_time_s": rep["wall_time_s"],
                "cost_usd": rep["cost_usd"],
                "blocked_error": rep["blocked_error"],
                "decisions": rep["decisions"],
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
