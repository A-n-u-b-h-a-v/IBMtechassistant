"""Programmatic held-out split locks, corpus isolation guards, and benchmark suite loaders."""

from __future__ import annotations

import json
import random
from pathlib import Path

import pyarrow.parquet as pq

from techassist.evaluation.models import (
    EvalQuestion,
    EvalSplit,
    EvalSuiteConfig,
    RedbooksSuiteManifest,
)


class HeldOutAccessError(PermissionError):
    """Raised whenever code attempts to read locked held_out data before TASK-FINAL-01."""


class CorpusIsolationError(ValueError):
    """Raised whenever a benchmark suite would be paired with a mismatched or excluded corpus."""


def assert_split_allowed(
    suite_cfg: EvalSuiteConfig,
    split: EvalSplit,
    *,
    allow_held_out: bool = False,
    unlock_reason: str | None = None,
) -> None:
    """Block held-out split reads until explicit authorized TASK-FINAL-01 unlock."""
    if (
        split == "held_out"
        and suite_cfg.held_out_locked
        and not (allow_held_out and unlock_reason)
    ):
        raise HeldOutAccessError(
            f"Benchmark suite '{suite_cfg.suite_id}' held_out split is locked until "
            "TASK-FINAL-01 freeze gate."
        )
    if not suite_cfg.excluded_from_knowledge_index:
        raise CorpusIsolationError(
            f"Benchmark suite '{suite_cfg.suite_id}' must enforce excluded_from_knowledge_index=True."
        )


def assert_corpus_isolated(
    suite_cfg: EvalSuiteConfig,
    *,
    target_corpus_id: str,
    collection_name: str | None = None,
) -> None:
    """Enforce strict benchmark-to-knowledge-corpus isolation."""
    if target_corpus_id != suite_cfg.knowledge_corpus_id:
        raise CorpusIsolationError(
            f"Suite '{suite_cfg.suite_id}' requires isolated corpus "
            f"'{suite_cfg.knowledge_corpus_id}', got '{target_corpus_id}'."
        )
    if collection_name and suite_cfg.knowledge_corpus_id not in collection_name:
        raise CorpusIsolationError(
            f"Collection '{collection_name}' does not match isolated corpus "
            f"'{suite_cfg.knowledge_corpus_id}' for suite '{suite_cfg.suite_id}'."
        )


def _split_for_id(qid: str, manifest: dict[str, object]) -> EvalSplit | None:
    if qid in set(manifest["dev_ids"]):  # type: ignore[index]
        return "dev"
    if qid in set(manifest["validation_ids"]):  # type: ignore[index]
        return "validation"
    if qid in set(manifest["held_out_ids"]):  # type: ignore[index]
        return "held_out"
    return None


def load_suite_questions(
    suite_cfg: EvalSuiteConfig,
    split: EvalSplit,
    *,
    repo_root: Path | None = None,
    allow_held_out: bool = False,
    unlock_reason: str | None = None,
) -> list[EvalQuestion]:
    """Load normalized benchmark questions for an authorized split."""
    assert_split_allowed(
        suite_cfg,
        split,
        allow_held_out=allow_held_out,
        unlock_reason=unlock_reason,
    )
    root = (repo_root or Path.cwd()).resolve()
    manifest_path = Path(suite_cfg.manifest_path)
    if not manifest_path.is_absolute():
        manifest_path = root / manifest_path

    if suite_cfg.eval_format == "redbooks_suite":
        manifest = RedbooksSuiteManifest.model_validate(
            json.loads(manifest_path.read_text(encoding="utf-8"))
        )
        out: list[EvalQuestion] = []
        for item in manifest.questions:
            if item.split != split:
                continue
            out.append(
                EvalQuestion(
                    question_id=item.question_id,
                    suite_id=suite_cfg.suite_id,
                    split=split,
                    question=item.question,
                    reference_answer=item.reference_answer,
                    is_unanswerable=item.is_unanswerable,
                    category=item.category,
                    product_version_tag=item.product_version_tag,
                    reference_doc_ids=list(dict.fromkeys(e.doc_id for e in item.source_evidence)),
                    reference_evidence_ids=[e.evidence_id for e in item.source_evidence],
                    reference_pages=[(e.doc_id, e.page) for e in item.source_evidence],
                    oracle_contexts=[e.verbatim_anchor for e in item.source_evidence],
                )
            )
        return out

    manifest_data = json.loads(manifest_path.read_text(encoding="utf-8"))
    target_ids = set(manifest_data[f"{split}_ids"])

    if suite_cfg.dataset_id == "nvidia_techqa_rag_eval":
        raw_records = json.loads(
            (root / ".cache/datasets/nvidia_techqa_rag_eval/train.json").read_text(
                encoding="utf-8"
            )
        )
        questions: list[EvalQuestion] = []
        for rec in raw_records:
            qid = str(rec["id"])
            if qid not in target_ids:
                continue
            is_imp = bool(rec.get("is_impossible", False))
            contexts = rec.get("contexts") or []
            doc_ids = [str(c["filename"]) for c in contexts if isinstance(c, dict) and c.get("filename")]
            ctx_texts = [str(c["text"]) for c in contexts if isinstance(c, dict) and c.get("text")]
            questions.append(
                EvalQuestion(
                    question_id=qid,
                    suite_id=suite_cfg.suite_id,
                    split=split,
                    question=str(rec["question"]),
                    reference_answer=str(rec.get("answer") or ""),
                    is_unanswerable=is_imp,
                    reference_doc_ids=list(dict.fromkeys(doc_ids)),
                    reference_evidence_ids=list(dict.fromkeys(doc_ids)),
                    oracle_contexts=ctx_texts,
                )
            )
        questions.sort(key=lambda q: q.question_id)
        return questions

    if suite_cfg.dataset_id == "ibm_watsonx_docs_qa":
        questions = []
        for parquet_name in ("train-00000-of-00001.parquet", "test-00000-of-00001.parquet"):
            pq_path = root / ".cache/datasets/ibm_watsonx_docs_qa/question_answers" / parquet_name
            if not pq_path.is_file():
                continue
            for row in pq.read_table(pq_path).to_pylist():
                qid = str(row["question_id"])
                if qid not in target_ids:
                    continue
                raw_doc_ids = row.get("correct_answer_document_ids")
                if isinstance(raw_doc_ids, list):
                    doc_ids = [str(x).strip() for x in raw_doc_ids if str(x).strip()]
                elif raw_doc_ids:
                    doc_ids = [s.strip() for s in str(raw_doc_ids).split(",") if s.strip()]
                else:
                    doc_ids = []
                raw_ctx = row.get("ground_truths_contexts")
                oracle_ctx = (
                    [str(x) for x in raw_ctx if x]
                    if isinstance(raw_ctx, list)
                    else ([str(raw_ctx)] if raw_ctx else [])
                )
                questions.append(
                    EvalQuestion(
                        question_id=qid,
                        suite_id=suite_cfg.suite_id,
                        split=split,
                        question=str(row["question"]),
                        reference_answer=str(row.get("correct_answer") or ""),
                        is_unanswerable=None,
                        reference_doc_ids=list(dict.fromkeys(doc_ids)),
                        reference_evidence_ids=list(dict.fromkeys(doc_ids)),
                        oracle_contexts=oracle_ctx,
                    )
                )
        questions.sort(key=lambda q: q.question_id)
        return questions

    raise ValueError(f"Unsupported suite dataset_id: {suite_cfg.dataset_id}")


def sample_representative_dev(
    questions: list[EvalQuestion],
    n: int,
    *,
    seed: int = 42,
) -> list[EvalQuestion]:
    """Deterministically sample N stratified dev questions preserving answerability/category balance."""
    if n <= 0 or not questions:
        return []
    if n >= len(questions):
        return sorted(questions, key=lambda q: q.question_id)

    rng = random.Random(seed)
    buckets: dict[str, list[EvalQuestion]] = {}
    for q in sorted(questions, key=lambda item: item.question_id):
        key = q.category or ("unanswerable" if q.is_unanswerable else "answerable")
        buckets.setdefault(key, []).append(q)

    for bucket in buckets.values():
        rng.shuffle(bucket)

    selected: list[EvalQuestion] = []
    bucket_keys = sorted(buckets.keys())
    total = len(questions)
    # Allocate proportionally across strata, at least 1 per stratum where n allows.
    quotas: dict[str, int] = {}
    remaining = n
    for k in bucket_keys:
        prop = max(1, round(n * len(buckets[k]) / total)) if n >= len(bucket_keys) else 0
        take = min(len(buckets[k]), prop, remaining)
        quotas[k] = take
        remaining -= take

    for k in bucket_keys:
        selected.extend(buckets[k][: quotas[k]])

    # Top up round-robin if rounding left remaining slots.
    if len(selected) < n:
        leftovers = [
            q
            for k in bucket_keys
            for q in buckets[k][quotas[k] :]
        ]
        selected.extend(leftovers[: n - len(selected)])

    selected.sort(key=lambda q: q.question_id)
    return selected[:n]
