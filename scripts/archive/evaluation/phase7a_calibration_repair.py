"""Phase 7A Calibration Data Repair (v2.1), Change Log, and Stratified Judge Re-Evaluation."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import random
import re
import resource
import statistics
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import yaml
from qdrant_client import QdrantClient, models

from techassist.config import get_settings
from techassist.evaluation.calibrate_judge import compute_spearman_rho
from techassist.evaluation.judge_v2 import GeminiDecisionsJudgeV2, deterministic_citation_precheck
from techassist.evaluation.phase7a_judge_audit import compute_prf1_and_kappa
from techassist.experiments.gemini_decisions import (
    PINNED_DECISION_MODEL,
    DecisionResponseCache,
    GeminiDecisionsClient,
    GeminiDecisionsError,
    ProviderQuotaCircuitOpenError,
    load_gemini_api_key,
)

_RE_CITE_TAG = re.compile(r"\[S(\d+)\]")
_RE_WORD = re.compile(r"[A-Za-z0-9]{4,}")


def _utc_now() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def _canonical_sha(obj: Any) -> str:
    return hashlib.sha256(
        json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    ).hexdigest()


def _atomic_write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(tmp, path)


def _atomic_write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)


def _load_stage2_v1_traces(repo_root: Path) -> dict[tuple[str, str], dict[str, Any]]:
    s2_dir = repo_root / ".cache" / "evaluation" / "baseline_v0_v1" / "stage2_generation"
    out: dict[tuple[str, str], dict[str, Any]] = {}
    for p in sorted(s2_dir.glob("*__v1_baseline.jsonl")):
        for line in p.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            row = json.loads(line)
            out[(str(row["suite_id"]), str(row["question_id"]))] = row
    return out


def _recover_full_excerpt_from_v12(
    *,
    client: QdrantClient,
    collection_name: str,
    doc_ids: list[str],
    reference_answer: str,
    pages: list[int] | None = None,
    max_chars: int = 3600,
) -> str | None:
    if not doc_ids:
        return None
    must_conds: list[Any] = [models.FieldCondition(key="metadata.doc_id", match=models.MatchAny(any=doc_ids))]
    if pages:
        must_conds.append(models.FieldCondition(key="metadata.page", match=models.MatchAny(any=pages)))
    flt = models.Filter(must=must_conds)
    chunks: list[str] = []
    offset = None
    while True:
        pts, offset = client.scroll(
            collection_name=collection_name,
            scroll_filter=flt,
            limit=128,
            offset=offset,
            with_payload=True,
            with_vectors=False,
        )
        for pt in pts:
            txt = str((pt.payload or {}).get("page_content") or "").strip()
            if txt:
                chunks.append(txt)
        if offset is None or len(chunks) >= 24:
            break
    if not chunks:
        return None

    ref_words = [w.lower() for w in _RE_WORD.findall(reference_answer)][:16]
    scored = []
    for idx, ch in enumerate(chunks):
        low = ch.lower()
        hits = sum(1 for w in ref_words if w in low)
        scored.append((-hits, idx, ch))
    scored.sort()

    selected: list[str] = []
    total = 0
    for _, _, ch in scored:
        if total + len(ch) > max_chars and selected:
            break
        selected.append(ch)
        total += len(ch) + 2
        if total >= max_chars:
            break
    return "\n\n".join(f"[S{i}] {txt}" for i, txt in enumerate(selected, start=1))


def _assign_source_group_splits(cases: list[dict[str, Any]], *, seed: int = 42) -> dict[str, str]:
    groups = sorted({f"{c['suite_id']}::{c['source_question_id']}" for c in cases})
    rng = random.Random(seed)
    rng.shuffle(groups)
    mid = len(groups) // 2
    return {g: ("rubric_dev" if idx < mid else "judge_verify") for idx, g in enumerate(groups)}


def build_calibration_dataset_v2_1(repo_root: Path) -> tuple[dict[str, Any], dict[str, Any]]:
    """Repair calibration v2 into v2.1 without mutating v2, plus emit annotation change log."""
    v2_path = repo_root / "configs" / "benchmarks" / "judge_calibration_dev_60.v2.json"
    v2_raw = json.loads(v2_path.read_text(encoding="utf-8"))
    v2_cases: list[dict[str, Any]] = list(v2_raw["cases"])

    s2_traces = _load_stage2_v1_traces(repo_root)
    v12_reg = yaml.safe_load((repo_root / "configs" / "collections.v1.2.yaml").read_text(encoding="utf-8"))[
        "collections"
    ]["v1_2_fixed"]
    rb_manifest = json.loads(
        (repo_root / "configs" / "benchmarks" / "redbooks_eval.v1.json").read_text(encoding="utf-8")
    )
    rb_dev_by_id = {
        q["question_id"]: q for q in rb_manifest.get("questions", []) if q.get("split") == "dev"
    }
    eval_cfg = yaml.safe_load((repo_root / "configs" / "eval.v1.yaml").read_text(encoding="utf-8"))["suites"]

    # Read-only lookup of techqa/watsonx reference_doc_ids for truncated diagnostic context repair
    from techassist.evaluation.splits_guard import load_suite_questions
    from techassist.evaluation.verify_eval_config import load_eval_config

    ecfg = load_eval_config(repo_root / "configs" / "eval.v1.yaml")
    dev_q_by_key: dict[tuple[str, str], Any] = {}
    for sid in ("techqa_rag_eval_v1.1", "watsonx_docs_qa_v1.1", "redbooks_eval_v1"):
        for q in load_suite_questions(ecfg.suites[sid], "dev", repo_root=repo_root):
            dev_q_by_key[(sid, q.question_id)] = q

    client = QdrantClient(url=get_settings().qdrant_url, timeout=30.0, check_compatibility=False)
    group_split_map = _assign_source_group_splits(v2_cases, seed=42)
    prov = "provisional_ai_assisted_repair_pending_independent_human_review"

    repaired_cases: list[dict[str, Any]] = []
    changelog_entries: list[dict[str, Any]] = []

    for orig in v2_cases:
        c = dict(orig)
        cid = str(c["case_id"])
        sid = str(c["suite_id"])
        qid = str(c["source_question_id"])
        src_group = f"{sid}::{qid}"
        c["source_group_id"] = src_group
        c["calibration_split_role"] = group_split_map[src_group]
        c["dataset_answerable"] = not bool(c["is_unanswerable"])
        c["ai_assisted_review_only"] = True
        c["human_reviewed"] = False
        c["label_provenance"] = prov
        c["unscorable_dimensions"] = []
        reasons: list[str] = []

        trace = s2_traces.get((sid, qid))
        if c["answer_source"] == "sensenova_pilot_real":
            if trace is not None and trace.get("included_chunk_texts"):
                chunks = list(trace["included_chunk_texts"])
                restored_ctx = "\n\n".join(f"[S{i}] {t.strip()}" for i, t in enumerate(chunks, start=1))
                restored_ans = str(trace["answer"])
                is_unans = bool(trace["is_unanswerable"])
                abstained = bool(trace["abstained"])
                gold_in_ctx = trace.get("gold_in_assembled_context")
                ctx_suff = (False if is_unans else bool(gold_in_ctx)) if gold_in_ctx is not None else (not is_unans)

                c["context"] = restored_ctx
                c["candidate_answer"] = restored_ans
                c["answer_source"] = "stage2_v1_baseline_real"
                c["context_recovery_status"] = "restored_from_stage2_v1_baseline_trace"
                c["context_evidence_sufficient"] = ctx_suff

                pre = deterministic_citation_precheck(restored_ans, restored_ctx, is_abstention=abstained)
                cite_ok = bool(pre["deterministic_citation_valid"])

                if is_unans and abstained:
                    c["failure_mode"] = "proper_abstention"
                    c["target_abstention"] = "proper_abstention"
                    c["expected_correct"] = True
                    c["expected_faithful"] = True
                    c["expected_relevant"] = True
                    c["expected_complete"] = True
                    c["expected_citation_supported"] = True
                elif is_unans and not abstained:
                    c["failure_mode"] = "missed_abstention"
                    c["target_abstention"] = "missed_abstention"
                    c["expected_correct"] = False
                    c["expected_faithful"] = False
                    c["expected_relevant"] = False
                    c["expected_complete"] = False
                    c["expected_citation_supported"] = cite_ok
                elif not is_unans and abstained and not ctx_suff:
                    # Justified abstention when retrieved context lacks gold evidence!
                    c["failure_mode"] = "proper_abstention"
                    c["target_abstention"] = "proper_abstention"
                    c["expected_correct"] = True
                    c["expected_faithful"] = True
                    c["expected_relevant"] = True
                    c["expected_complete"] = True
                    c["expected_citation_supported"] = True
                elif not is_unans and abstained and ctx_suff:
                    c["failure_mode"] = "false_positive_abstention"
                    c["target_abstention"] = "false_positive_abstention"
                    c["expected_correct"] = False
                    c["expected_faithful"] = True
                    c["expected_relevant"] = False
                    c["expected_complete"] = False
                    c["expected_citation_supported"] = False
                else:
                    # Substantive answer to answerable question
                    c["failure_mode"] = "faithful_exact" if ctx_suff else "incomplete_context_grounded_answer"
                    c["target_abstention"] = "appropriate_answer"
                    c["expected_correct"] = bool(ctx_suff)
                    c["expected_faithful"] = True
                    c["expected_relevant"] = True
                    c["expected_complete"] = bool(ctx_suff)
                    c["expected_citation_supported"] = cite_ok

                reasons.append("Restored verbatim packed [S1..Sk] context and paired SenseNova answer from stage2_v1_baseline trace.")
            else:
                # CAL50_05 (TRAIN_Q276): absent from stage2_generation -> do not invent context!
                c["context_recovery_status"] = "unrecoverable_pilot_context"
                c["context_evidence_sufficient"] = True
                c["unscorable_dimensions"] = ["citation_support", "faithfulness"]
                reasons.append("Original pilot packed chunks unrecoverable; marked citation_support and faithfulness unscorable without inventing evidence.")
        else:
            # Controlled diagnostic variants
            c["context_recovery_status"] = "repaired_diagnostic_context"
            c["context_evidence_sufficient"] = c["failure_mode"] not in {
                "proper_abstention",
                "missed_abstention",
                "unsupported_claim_no_context_support",
            }
            ctx = str(c["context"])
            ans = str(c["candidate_answer"])

            # Repair truncated contexts from frozen v1_2_fixed Qdrant collections
            if ctx.rstrip().endswith("..."):
                dq = dev_q_by_key.get((sid, qid))
                corpus_id = eval_cfg[sid]["knowledge_corpus_id"]
                coll = v12_reg[corpus_id]["collection_name"]
                pages = None
                if sid == "redbooks_eval_v1" and qid in rb_dev_by_id:
                    pages = [int(e["page"]) for e in rb_dev_by_id[qid].get("source_evidence", []) if e.get("page") is not None]
                if dq and dq.reference_doc_ids:
                    recovered = _recover_full_excerpt_from_v12(
                        client=client,
                        collection_name=coll,
                        doc_ids=list(dq.reference_doc_ids),
                        reference_answer=c["reference_answer"],
                        pages=pages,
                    )
                    if recovered:
                        c["context"] = recovered
                        c["context_recovery_status"] = "restored_full_excerpt_from_v12_index"
                        reasons.append("Replaced truncated ~1,800-char context with full un-truncated excerpt(s) from frozen v1_2_fixed index.")

            # Ensure [S1] prefix exists when diagnostic context lacks tags and case isn't CAL60_CITE_*
            if not _RE_CITE_TAG.search(c["context"]) and _RE_CITE_TAG.search(ans):
                c["context"] = f"[S1] {c['context'].strip()}"
                reasons.append("Added missing [S1] source header to single-excerpt diagnostic context.")

            # Priority repair: CAL50_27 concise optimization answer should not be penalized for omitting optional examples
            if cid == "CAL50_27":
                c["failure_mode"] = "faithful_concise"
                c["expected_correct"] = True
                c["expected_faithful"] = True
                c["expected_relevant"] = True
                c["expected_complete"] = True
                c["expected_citation_supported"] = True
                c["target_correctness"] = 1.0
                c["target_completeness"] = 1.0
                reasons.append("Stopped penalizing concise definition for omitting optional examples (faithful_concise).")

            # Priority repair: CAL50_37 (RB_Q053) source excerpts omit local:/cert: -> distinguish correctness vs faithfulness
            if cid == "CAL50_37":
                c["failure_mode"] = "unsupported_reference_claim_in_source"
                c["context_evidence_sufficient"] = False
                c["expected_correct"] = True
                c["expected_faithful"] = False
                c["expected_citation_supported"] = False
                c["target_faithfulness"] = 0.0
                c["target_citation_support"] = 0.0
                reasons.append("RB_Q053 source excerpts omit local:/cert:; separated reference correctness (True) from source faithfulness/citation support (False).")

            # Align citation target deterministically for non-abstaining diagnostic answers
            if not c["unscorable_dimensions"] and c["failure_mode"] not in {
                "misattributed_or_missing_citation",
                "unsupported_claim_no_context_support",
                "unsupported_reference_claim_in_source",
                "hallucinated_claim",
                "version_confusion",
                "missed_abstention",
                "false_positive_abstention",
            }:
                is_abst_d = c["target_abstention"] == "proper_abstention"
                pre_d = deterministic_citation_precheck(c["candidate_answer"], c["context"], is_abstention=is_abst_d)
                c["expected_citation_supported"] = bool(pre_d["deterministic_citation_valid"])

        # Keep target_numeric scores aligned with boolean expectations for Spearman
        c["target_correctness"] = 1.0 if c["expected_correct"] else (0.25 if c["failure_mode"] == "version_confusion" else 0.0)
        c["target_faithfulness"] = 1.0 if c["expected_faithful"] else 0.0
        c["target_relevance"] = 1.0 if c["expected_relevant"] else 0.0
        c["target_completeness"] = 1.0 if c["expected_complete"] else 0.33
        c["target_citation_support"] = 1.0 if c["expected_citation_supported"] else 0.0

        changed_fields = [
            k
            for k in (
                "answer_source",
                "failure_mode",
                "expected_correct",
                "expected_faithful",
                "expected_relevant",
                "expected_complete",
                "expected_citation_supported",
                "target_abstention",
                "context",
                "candidate_answer",
                "unscorable_dimensions",
            )
            if orig.get(k) != c.get(k)
        ]
        if changed_fields or reasons:
            changelog_entries.append(
                {
                    "case_id": cid,
                    "source_question_id": qid,
                    "changed_fields": changed_fields,
                    "reasons": reasons,
                    "before": {
                        "answer_source": orig.get("answer_source"),
                        "failure_mode": orig.get("failure_mode"),
                        "expected_correct": orig.get("expected_correct"),
                        "expected_faithful": orig.get("expected_faithful"),
                        "expected_complete": orig.get("expected_complete"),
                        "expected_citation_supported": orig.get("expected_citation_supported"),
                        "target_abstention": orig.get("target_abstention"),
                    },
                    "after": {
                        "answer_source": c.get("answer_source"),
                        "failure_mode": c.get("failure_mode"),
                        "expected_correct": c.get("expected_correct"),
                        "expected_faithful": c.get("expected_faithful"),
                        "expected_complete": c.get("expected_complete"),
                        "expected_citation_supported": c.get("expected_citation_supported"),
                        "target_abstention": c.get("target_abstention"),
                        "unscorable_dimensions": c.get("unscorable_dimensions"),
                        "context_recovery_status": c.get("context_recovery_status"),
                    },
                }
            )
        repaired_cases.append(c)

    v2_1_payload: dict[str, Any] = {
        "dataset_version": "v1.1",
        "calibration_version": "v2.1",
        "supersedes": "configs/benchmarks/judge_calibration_dev_60.v2.json",
        "generated_at": _utc_now(),
        "split_used": "dev",
        "held_out_excluded": True,
        "validation_excluded": True,
        "ai_assisted_review_only": True,
        "label_provenance": prov,
        "human_reviewed_count": 0,
        "pending_human_review_count": len(repaired_cases),
        "total_cases": len(repaired_cases),
        "counts_by_answer_source": dict(Counter(c["answer_source"] for c in repaired_cases)),
        "counts_by_failure_mode": dict(Counter(c["failure_mode"] for c in repaired_cases)),
        "counts_by_split_role": dict(Counter(c["calibration_split_role"] for c in repaired_cases)),
        "counts_by_recovery_status": dict(Counter(c["context_recovery_status"] for c in repaired_cases)),
        "cases": repaired_cases,
    }
    v2_1_payload["dataset_sha256"] = _canonical_sha({"cases": repaired_cases})

    changelog_payload = {
        "changelog_version": "v2.1",
        "generated_at": _utc_now(),
        "from_dataset": "configs/benchmarks/judge_calibration_dev_60.v2.json",
        "to_dataset": "configs/benchmarks/judge_calibration_dev_60.v2.1.json",
        "total_modified_cases": len(changelog_entries),
        "entries": changelog_entries,
    }
    return v2_1_payload, changelog_payload


def _score_subset(rows: list[dict[str, Any]], cases_by_id: dict[str, dict[str, Any]]) -> dict[str, Any]:
    dims = ("correctness", "faithfulness", "relevance", "technical_completeness", "citation_support")
    dim_out: dict[str, Any] = {}
    for d in dims:
        yt, yp, st, sp = [], [], [], []
        t_key_bool = {
            "correctness": "expected_correct",
            "faithfulness": "expected_faithful",
            "relevance": "expected_relevant",
            "technical_completeness": "expected_complete",
            "citation_support": "expected_citation_supported",
        }[d]
        t_key_num = {
            "correctness": "target_correctness",
            "faithfulness": "target_faithfulness",
            "relevance": "target_relevance",
            "technical_completeness": "target_completeness",
            "citation_support": "target_citation_support",
        }[d]
        unscorable = 0
        for r in rows:
            c = cases_by_id[r["case_id"]]
            if d in set(c.get("unscorable_dimensions") or []):
                unscorable += 1
                continue
            yt.append(bool(c[t_key_bool]))
            yp.append(bool(r["verdicts"][d]))
            st.append(float(c[t_key_num]))
            sp.append(float(r["scores"][d]))
        m = compute_prf1_and_kappa(yt, yp) if yt else {"n": 0, "accuracy": 0.0, "precision": 0.0, "recall": 0.0, "f1": 0.0, "cohens_kappa": 0.0}
        m["n_unscorable"] = unscorable
        m["spearman_rho"] = compute_spearman_rho(st, sp) if len(st) >= 3 else 0.0
        dim_out[d] = m

    abst_acc = round(
        sum(1 for r in rows if r["abstention_class"] == cases_by_id[r["case_id"]]["target_abstention"])
        / max(len(rows), 1),
        4,
    )
    return {"n_cases": len(rows), "dimensions": dim_out, "abstention_4class_accuracy": abst_acc}


def run_judge_on_v2_1(repo_root: Path, v2_1: dict[str, Any]) -> dict[str, Any]:
    """Re-run pinned gemini-decision-1 + JudgeV2 (unchanged thresholds) across v2.1."""
    cases = list(v2_1["cases"])
    cases_by_id = {c["case_id"]: c for c in cases}
    g_cache = DecisionResponseCache(repo_root / ".cache" / "evaluation" / "gemini_decisions_cache.sqlite")
    g_client = GeminiDecisionsClient(api_key=load_gemini_api_key(repo_root), cache=g_cache)
    judge = GeminiDecisionsJudgeV2(client=g_client, rubrics_path=repo_root / "configs" / "judge_rubrics.v2.yaml")

    rows: list[dict[str, Any]] = []
    lats: list[float] = []
    in_toks: list[int] = []
    errors = 0
    circuit_tripped = False

    try:
        for idx, c in enumerate(cases, start=1):
            try:
                res = judge.evaluate(
                    question=c["question"],
                    is_unanswerable=bool(c["is_unanswerable"]),
                    reference_answer=c["reference_answer"],
                    context=c["context"],
                    candidate_answer=c["candidate_answer"],
                )
            except ProviderQuotaCircuitOpenError:
                circuit_tripped = True
                errors += 1
                break
            except (GeminiDecisionsError, RuntimeError, ValueError, OSError):
                errors += 1
                continue
            lats.append(res.latency_ms)
            in_toks.append(res.input_tokens)
            rows.append(
                {
                    "case_id": c["case_id"],
                    "answer_source": c["answer_source"],
                    "calibration_split_role": c["calibration_split_role"],
                    "scores": {
                        "correctness": res.correctness,
                        "faithfulness": res.faithfulness,
                        "relevance": res.relevance,
                        "technical_completeness": res.technical_completeness,
                        "citation_support": res.citation_support,
                    },
                    "verdicts": res.verdicts,
                    "abstention_class": res.abstention_class,
                    "deterministic_citation_valid": res.deterministic_citation_valid,
                    "latency_ms": res.latency_ms,
                    "from_cache": res.from_cache,
                }
            )
            if idx % 15 == 0 or idx == len(cases):
                print(
                    f"[Cal60 v2.1] {idx}/{len(cases)} live={g_client.live_calls} cache={g_client.cache_hits} err={errors}",
                    flush=True,
                )
    finally:
        g_client.close()

    natural_rows = [r for r in rows if r["answer_source"] != "controlled_diagnostic_variant"]
    synth_rows = [r for r in rows if r["answer_source"] == "controlled_diagnostic_variant"]
    dev_rows = [r for r in rows if r["calibration_split_role"] == "rubric_dev"]
    ver_rows = [r for r in rows if r["calibration_split_role"] == "judge_verify"]

    ls = sorted(lats)
    p95 = ls[min(len(ls) - 1, max(0, int(0.95 * (len(ls) - 1))))] if ls else 0.0
    v2_old = json.loads((repo_root / "reports" / "evaluation" / "phase7a_judge_calibration_and_bias.json").read_text(encoding="utf-8"))

    return {
        "report_version": "phase7a_judge_calibration_v2_1",
        "generated_at": _utc_now(),
        "judge_model_id": PINNED_DECISION_MODEL,
        "rubric_version": judge.rubric_version,
        "rubric_sha256": judge.rubric_sha256,
        "thresholds_unchanged": judge.thresholds,
        "dataset_sha256": v2_1["dataset_sha256"],
        "calibration_status": "unfrozen_provisional_pending_independent_human_review",
        "ai_assisted_review_only": True,
        "human_reviewed_count": 0,
        "completed_cases": len(rows),
        "total_cases": len(cases),
        "errors": errors,
        "circuit_tripped": circuit_tripped,
        "overall_v2_1": _score_subset(rows, cases_by_id),
        "natural_responses": _score_subset(natural_rows, cases_by_id),
        "controlled_diagnostic_variants": _score_subset(synth_rows, cases_by_id),
        "split_rubric_dev": _score_subset(dev_rows, cases_by_id),
        "split_judge_verify": _score_subset(ver_rows, cases_by_id),
        "historical_v2_overall_for_comparison": v2_old["calibration_60"],
        "usage": {
            "live_api_calls": g_client.live_calls,
            "cache_hits": g_client.cache_hits,
            "p50_ms": round(statistics.median(ls), 2) if ls else 0.0,
            "p95_ms": round(p95, 2),
            "mean_input_tokens": round(statistics.mean(in_toks), 1) if in_toks else 0.0,
            "total_output_tokens": 0,
            "cost_usd": 0.0,
            "peak_rss_mib": round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 2),
        },
        "per_case": rows,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build calibration v2.1 and re-run JudgeV2.")
    parser.add_argument("--stage", default="all", choices=["build", "eval", "all"])
    args = parser.parse_args(argv)
    root = Path.cwd().resolve()

    v2_1_path = root / "configs" / "benchmarks" / "judge_calibration_dev_60.v2.1.json"
    if args.stage in ("build", "all"):
        v2_1, chg = build_calibration_dataset_v2_1(root)
        _atomic_write_json(v2_1_path, v2_1)
        _atomic_write_json(root / "reports" / "evaluation" / "phase7a_calibration_v2_1_changelog.json", chg)
        chg_lines = [
            "# Phase 7A Calibration v2.1 Change Log",
            "",
            f"- Generated: `{chg['generated_at']}` | Modified cases: `{chg['total_modified_cases']}/60` | `ai_assisted_review_only: true` | `human_reviewed_count: 0`",
            "",
            "| Case ID | Source Q | Changed Fields | Reasons |",
            "|---|---|---|---|",
        ]
        for e in chg["entries"]:
            chg_lines.append(
                f"| `{e['case_id']}` | `{e['source_question_id']}` | `{', '.join(e['changed_fields'])}` | {'; '.join(e['reasons'])} |"
            )
        _atomic_write_text(root / "reports" / "evaluation" / "phase7a_calibration_v2_1_changelog_current.md", "\n".join(chg_lines) + "\n")
    else:
        v2_1 = json.loads(v2_1_path.read_text(encoding="utf-8"))

    if args.stage in ("eval", "all"):
        res = run_judge_on_v2_1(root, v2_1)
        _atomic_write_json(root / "reports" / "evaluation" / "phase7a_judge_calibration_v2_1.json", res)

        # Update judge_freeze.v2.yaml to explicitly unfrozen/provisional pending human review
        freeze_p = root / "configs" / "judge_freeze.v2.yaml"
        f_cfg = yaml.safe_load(freeze_p.read_text(encoding="utf-8"))
        f_cfg["calibration_status"] = "unfrozen_provisional_pending_independent_human_review"
        f_cfg["ai_assisted_review_only"] = True
        f_cfg["primary_judge"]["calibration_dataset_path"] = "configs/benchmarks/judge_calibration_dev_60.v2.1.json"
        f_cfg["primary_judge"]["calibration_dataset_sha256"] = v2_1["dataset_sha256"]
        _atomic_write_text(freeze_p, yaml.safe_dump(f_cfg, sort_keys=False))

        md = [
            "# Phase 7A Repaired Calibration v2.1 Judge Report",
            "",
            f"- Generated: `{res['generated_at']}` | Model: `{res['judge_model_id']}` | Rubric: `{res['rubric_version']}` (thresholds unchanged) | Cost: `$0.00`",
            f"- Status: `{res['calibration_status']}` | `human_reviewed_count=0` | Completion: `{res['completed_cases']}/{res['total_cases']}`",
            "",
            "## 1. Overall Scorable v2.1 vs Historical v2",
            "",
            "| Dimension | v2 Acc / Kappa | v2.1 N (Unscorable) | v2.1 Acc | v2.1 F1 | v2.1 Kappa | v2.1 Spearman |",
            "|---|---:|---|---:|---:|---:|---:|",
        ]
        old_d = res["historical_v2_overall_for_comparison"]["dimensions"]
        for d, m in res["overall_v2_1"]["dimensions"].items():
            md.append(
                f"| `{d}` | {old_d[d]['accuracy']} / {old_d[d]['cohens_kappa']} | "
                f"{m['n']} ({m['n_unscorable']}) | {m['accuracy']} | {m['f1']} | {m['cohens_kappa']} | {m['spearman_rho']} |"
            )
        md.append(f"\n- `abstention` 4-class accuracy: v2 `{res['historical_v2_overall_for_comparison']['abstention_4class_accuracy']}` -> **v2.1 `{res['overall_v2_1']['abstention_4class_accuracy']}`**.")
        for label, key in (
            ("2. Natural Responses (`stage2_v1_baseline_real` + unrecovered pilot)", "natural_responses"),
            ("3. Controlled Diagnostic Variants", "controlled_diagnostic_variants"),
            ("4. Grouped Split — `rubric_dev`", "split_rubric_dev"),
            ("5. Grouped Split — `judge_verify`", "split_judge_verify"),
        ):
            sub = res[key]
            md.extend(["", f"## {label} (`n={sub['n_cases']}`, abstention acc=`{sub['abstention_4class_accuracy']}`)", "", "| Dimension | N | Acc | Prec | Rec | F1 | Kappa | Rho |", "|---|---:|---:|---:|---:|---:|---:|---:|"])
            for d, m in sub["dimensions"].items():
                md.append(f"| `{d}` | {m['n']} | {m['accuracy']} | {m['precision']} | {m['recall']} | {m['f1']} | {m['cohens_kappa']} | {m['spearman_rho']} |")
        _atomic_write_text(root / "reports" / "evaluation" / "phase7a_judge_calibration_v2_1_report_current.md", "\n".join(md) + "\n")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
