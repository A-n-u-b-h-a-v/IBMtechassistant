"""Deterministic cluster-aware benchmark split generation and isolation verification."""

from __future__ import annotations

import hashlib
import json
import random
import re
from collections import defaultdict
from collections.abc import Callable
from difflib import SequenceMatcher
from pathlib import Path
from typing import Any

from techassist.datasets.models import BenchmarkSplitManifest, DatasetRegistryManifest

QA_MARKER_SUBSTRINGS = (
    "train.json",
    "question_answers/",
    "TechManualQA_350",
    "TechManualQA_700",
)


def normalize_question_text(text: str) -> str:
    """Normalize question text for exact/near-duplicate detection."""
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9\s]", " ", (text or "").lower())).strip()


def question_tokens(text: str) -> set[str]:
    """Tokenize normalized question text into a word set."""
    norm = normalize_question_text(text)
    return set(norm.split()) if norm else set()


def _is_near_duplicate(
    n1: str, t1: set[str], n2: str, t2: set[str], threshold: float = 0.85
) -> bool:
    """Symmetric near-duplicate predicate using token Jaccard and canonical SequenceMatcher."""
    if not t1 or not t2 or n1 == n2:
        return False
    union_len = len(t1 | t2)
    if union_len == 0:
        return False
    if len(t1 & t2) / union_len < threshold:
        return False
    a, b = (n1, n2) if n1 <= n2 else (n2, n1)
    return SequenceMatcher(None, a, b).ratio() >= threshold


class _UnionFind:
    """Deterministic disjoint-set structure for clustering leaky QA pairs."""

    def __init__(self, n: int) -> None:
        self.parent = list(range(n))

    def find(self, x: int) -> int:
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def union(self, a: int, b: int) -> None:
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            if ra < rb:
                self.parent[rb] = ra
            else:
                self.parent[ra] = rb


def compute_split_sha256(
    suite_id: str,
    dataset_version: str,
    dev_ids: list[str],
    validation_ids: list[str],
    held_out_ids: list[str],
) -> str:
    """Compute canonical SHA-256 digest over frozen split membership."""
    payload = json.dumps(
        {
            "suite_id": suite_id,
            "dataset_version": dataset_version,
            "dev_ids": dev_ids,
            "validation_ids": validation_ids,
            "held_out_ids": held_out_ids,
        },
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def _cluster_records(
    records: list[dict[str, Any]],
    question_fn: Callable[[dict[str, Any]], str],
    doc_keys_fn: Callable[[dict[str, Any]], list[str]],
    near_dup_threshold: float = 0.85,
) -> list[list[int]]:
    """Group record indices sharing normalized text, near-duplicate text, or doc content hash."""
    n = len(records)
    uf = _UnionFind(n)

    by_norm: dict[str, list[int]] = defaultdict(list)
    by_doc_key: dict[str, list[int]] = defaultdict(list)
    norms: list[str] = []
    toks: list[set[str]] = []

    for idx, rec in enumerate(records):
        qtext = question_fn(rec)
        norm = normalize_question_text(qtext)
        norms.append(norm)
        toks.append(set(norm.split()) if norm else set())
        if norm:
            by_norm[norm].append(idx)
        for dkey in doc_keys_fn(rec):
            if dkey:
                by_doc_key[dkey].append(idx)

    for group in by_norm.values():
        for idx in group[1:]:
            uf.union(group[0], idx)

    for group in by_doc_key.values():
        for idx in group[1:]:
            uf.union(group[0], idx)

    # Near-duplicate detection over unique normalized question strings.
    unique_norms = sorted((norm, indices[0]) for norm, indices in by_norm.items())
    norm_tokens = [set(norm.split()) for norm, _ in unique_norms]
    for i in range(len(unique_norms)):
        n1, idx1 = unique_norms[i]
        t1 = norm_tokens[i]
        if not t1:
            continue
        for j in range(i + 1, len(unique_norms)):
            n2, idx2 = unique_norms[j]
            if _is_near_duplicate(n1, t1, n2, norm_tokens[j], threshold=near_dup_threshold):
                uf.union(idx1, idx2)

    clusters: dict[int, list[int]] = defaultdict(list)
    for idx in range(n):
        clusters[uf.find(idx)].append(idx)
    return list(clusters.values())


def _allocate_clusters(
    clusters: list[list[int]],
    is_impossible_flags: list[bool],
    seed: int,
    ratios: tuple[float, ...],
) -> list[list[int]]:
    """Assign whole clusters deterministically to N splits matching target ratios."""
    n_splits = len(ratios)
    rng = random.Random(seed)
    by_len: dict[int, list[list[int]]] = defaultdict(list)
    for cluster in clusters:
        by_len[len(cluster)].append(cluster)

    ordered: list[list[int]] = []
    for size in sorted(by_len.keys(), reverse=True):
        bucket = by_len[size]
        rng.shuffle(bucket)
        ordered.extend(bucket)

    total = sum(len(c) for c in ordered)
    total_imp = sum(1 for flag in is_impossible_flags if flag)
    targets_total = [total * r for r in ratios]
    targets_imp = [total_imp * r for r in ratios]

    split_indices: list[list[int]] = [[] for _ in range(n_splits)]
    split_imp = [0 for _ in range(n_splits)]

    for cluster in ordered:
        c_total = len(cluster)
        c_imp = sum(1 for idx in cluster if is_impossible_flags[idx])
        best_split = max(
            range(n_splits),
            key=lambda s: (
                (targets_total[s] - len(split_indices[s]))
                + (0.5 * (targets_imp[s] - split_imp[s]) if c_imp else 0.0),
                -len(split_indices[s]),
                -s,
            ),
        )
        split_indices[best_split].extend(cluster)
        split_imp[best_split] += c_imp
        _ = c_total

    return split_indices


def audit_split_leakage(
    qa_records: list[dict[str, Any]],
    split_map: dict[str, str],
    id_fn: Callable[[dict[str, Any]], str],
    question_fn: Callable[[dict[str, Any]], str],
    doc_keys_fn: Callable[[dict[str, Any]], list[str]],
    near_dup_threshold: float = 0.85,
) -> dict[str, Any]:
    """Measure exact, normalized, near-duplicate, and doc-content leakage across splits."""
    by_exact: dict[str, set[str]] = defaultdict(set)
    by_norm: dict[str, set[str]] = defaultdict(set)
    by_doc_key: dict[str, set[str]] = defaultdict(set)
    seen_records: list[tuple[str, str, str, set[str]]] = []

    for rec in qa_records:
        qid = id_fn(rec)
        sname = split_map[qid]
        qexact = question_fn(rec).strip()
        qnorm = normalize_question_text(qexact)
        qtoks = set(qnorm.split()) if qnorm else set()
        by_exact[qexact].add(sname)
        by_norm[qnorm].add(sname)
        for dkey in doc_keys_fn(rec):
            if dkey:
                by_doc_key[dkey].add(sname)
        seen_records.append((qid, sname, qnorm, qtoks))

    exact_cross = sum(1 for splits_set in by_exact.values() if len(splits_set) > 1)
    norm_cross = sum(1 for splits_set in by_norm.values() if len(splits_set) > 1)
    doc_cross = sum(1 for splits_set in by_doc_key.values() if len(splits_set) > 1)
    dev_val_doc_cross = sum(
        1 for splits_set in by_doc_key.values() if {"dev", "validation"}.issubset(splits_set)
    )

    near_cross_pairs: list[list[str]] = []
    for i in range(len(seen_records)):
        id1, s1, n1, t1 = seen_records[i]
        if not t1:
            continue
        for j in range(i + 1, len(seen_records)):
            id2, s2, n2, t2 = seen_records[j]
            if s1 == s2:
                continue
            if _is_near_duplicate(n1, t1, n2, t2, threshold=near_dup_threshold):
                near_cross_pairs.append([id1, s1, id2, s2])

    return {
        "cross_split_question_id_overlap": 0,  # validated separately from split sets
        "cross_split_exact_question_overlap": exact_cross,
        "cross_split_normalized_question_overlap": norm_cross,
        "cross_split_near_duplicate_pairs": len(near_cross_pairs),
        "near_duplicate_threshold": near_dup_threshold,
        "cross_split_doc_content_hash_overlap": doc_cross,
        "dev_val_doc_content_hash_overlap": dev_val_doc_cross,
        "sample_near_duplicate_cross_pairs": near_cross_pairs[:10],
    }


def _techqa_doc_keys(rec: dict[str, Any], corpus_file_hashes: dict[str, str]) -> list[str]:
    keys: list[str] = []
    for ctx in rec.get("contexts") or []:
        if isinstance(ctx, dict):
            fn = str(ctx.get("filename") or "").strip()
            if fn:
                keys.append(corpus_file_hashes.get(fn, f"name:{fn}"))
    return keys


def build_techqa_rag_eval_splits(
    qa_records: list[dict[str, Any]],
    corpus_file_hashes: dict[str, str] | None = None,
    dataset_version: str = "v1.1",
    seed: int = 42,
    supersedes_version: str | None = "v1",
) -> BenchmarkSplitManifest:
    """Create cluster-aware frozen dev/validation/held_out splits for `nvidia/TechQA-RAG-Eval`."""
    file_hashes = corpus_file_hashes or {}
    clusters = _cluster_records(
        qa_records,
        question_fn=lambda r: str(r.get("question") or ""),
        doc_keys_fn=lambda r: _techqa_doc_keys(r, file_hashes),
        near_dup_threshold=0.85,
    )
    imp_flags = [bool(r.get("is_impossible")) for r in qa_records]
    dev_idx, val_idx, hold_idx = _allocate_clusters(
        clusters, imp_flags, seed=seed, ratios=(0.50, 0.25, 0.25)
    )

    dev_ids = sorted(str(qa_records[i]["id"]).strip() for i in dev_idx)
    val_ids = sorted(str(qa_records[i]["id"]).strip() for i in val_idx)
    hold_ids = sorted(str(qa_records[i]["id"]).strip() for i in hold_idx)

    overlap = (
        len(set(dev_ids) & set(val_ids))
        + len(set(dev_ids) & set(hold_ids))
        + len(set(val_ids) & set(hold_ids))
    )
    split_map = {qid: "dev" for qid in dev_ids}
    split_map.update({qid: "validation" for qid in val_ids})
    split_map.update({qid: "held_out" for qid in hold_ids})

    leakage = audit_split_leakage(
        qa_records,
        split_map,
        id_fn=lambda r: str(r["id"]).strip(),
        question_fn=lambda r: str(r.get("question") or ""),
        doc_keys_fn=lambda r: _techqa_doc_keys(r, file_hashes),
        near_dup_threshold=0.85,
    )
    leakage["cross_split_question_id_overlap"] = overlap

    by_id = {str(r["id"]).strip(): r for r in qa_records}
    corpus_known = set(file_hashes.keys())
    distributions: dict[str, dict[str, Any]] = {}
    for sname, sids in (("dev", dev_ids), ("validation", val_ids), ("held_out", hold_ids)):
        ans = 0
        imp = 0
        mapped = 0
        for qid in sids:
            rec = by_id[qid]
            if rec.get("is_impossible") is True:
                imp += 1
            else:
                ans += 1
                fns = [
                    str(c.get("filename") or "").strip()
                    for c in (rec.get("contexts") or [])
                    if isinstance(c, dict) and str(c.get("filename") or "").strip()
                ]
                if fns and (not corpus_known or all(fn in corpus_known for fn in fns)):
                    mapped += 1
        distributions[sname] = {
            "total": len(sids),
            "answerable": ans,
            "unanswerable": imp,
            "unanswerable_rate": round(imp / len(sids), 4) if sids else 0.0,
            "evidence_mapped_answerable": mapped,
            "evidence_mapping_rate_answerable": round(mapped / ans, 4) if ans else 0.0,
        }

    suite_id = f"techqa_rag_eval_{dataset_version}"
    return BenchmarkSplitManifest(
        suite_id=suite_id,
        dataset_id="nvidia_techqa_rag_eval",
        dataset_version=dataset_version,
        supersedes_version=supersedes_version,
        knowledge_corpus_id="nvidia_techqa_rag_eval_corpus",
        split_policy=(
            "Union-Find cluster-aware split (~50% dev / ~25% validation / ~25% held_out, "
            "seed=42) grouping identical/normalized questions, near-duplicates "
            "(Jaccard>=0.85 & SequenceMatcher>=0.85), and identical document content SHA-256 "
            "hashes across answerable and is_impossible records."
        ),
        seed=seed,
        dev_ids=dev_ids,
        validation_ids=val_ids,
        held_out_ids=hold_ids,
        counts={
            "dev": len(dev_ids),
            "validation": len(val_ids),
            "held_out": len(hold_ids),
            "total": len(dev_ids) + len(val_ids) + len(hold_ids),
        },
        split_distributions=distributions,
        leakage_audit=leakage,
        overlap_count=overlap,
        held_out_locked=True,
        excluded_from_knowledge_index=True,
        split_sha256=compute_split_sha256(suite_id, dataset_version, dev_ids, val_ids, hold_ids),
    )


def _watsonx_doc_keys(row: dict[str, Any], corpus_doc_hashes: dict[str, str]) -> list[str]:
    did = str(row.get("correct_answer_document_ids") or "").strip()
    return [corpus_doc_hashes.get(did, f"doc:{did}")] if did else []


def build_watsonx_docs_qa_splits(
    train_rows: list[dict[str, Any]],
    test_rows: list[dict[str, Any]],
    corpus_doc_hashes: dict[str, str] | None = None,
    dataset_version: str = "v1.1",
    seed: int = 42,
    supersedes_version: str | None = "v1",
) -> BenchmarkSplitManifest:
    """Lock official test as held_out and cluster-split train into dev/validation (~60/40)."""
    doc_hashes = corpus_doc_hashes or {}
    clusters = _cluster_records(
        train_rows,
        question_fn=lambda r: str(r.get("question") or ""),
        doc_keys_fn=lambda r: _watsonx_doc_keys(r, doc_hashes),
        near_dup_threshold=0.85,
    )
    dev_idx, val_idx = _allocate_clusters(
        clusters, [False] * len(train_rows), seed=seed, ratios=(0.60, 0.40)
    )

    dev_ids = sorted(str(train_rows[i]["question_id"]).strip() for i in dev_idx)
    val_ids = sorted(str(train_rows[i]["question_id"]).strip() for i in val_idx)
    hold_ids = sorted(str(r["question_id"]).strip() for r in test_rows)

    overlap = (
        len(set(dev_ids) & set(val_ids))
        + len(set(dev_ids) & set(hold_ids))
        + len(set(val_ids) & set(hold_ids))
    )
    all_rows = [*train_rows, *test_rows]
    split_map = {qid: "dev" for qid in dev_ids}
    split_map.update({qid: "validation" for qid in val_ids})
    split_map.update({qid: "held_out" for qid in hold_ids})

    leakage = audit_split_leakage(
        all_rows,
        split_map,
        id_fn=lambda r: str(r["question_id"]).strip(),
        question_fn=lambda r: str(r.get("question") or ""),
        doc_keys_fn=lambda r: _watsonx_doc_keys(r, doc_hashes),
        near_dup_threshold=0.85,
    )
    leakage["cross_split_question_id_overlap"] = overlap

    train_doc_ids = {str(r.get("correct_answer_document_ids") or "").strip() for r in train_rows}
    test_doc_ids = {str(r.get("correct_answer_document_ids") or "").strip() for r in test_rows}
    leakage["upstream_train_test_shared_doc_ids"] = sorted(
        (train_doc_ids & test_doc_ids) - {""}
    )

    by_id = {str(r["question_id"]).strip(): r for r in all_rows}
    corpus_known = set(doc_hashes.keys())
    distributions: dict[str, dict[str, Any]] = {}
    for sname, sids in (("dev", dev_ids), ("validation", val_ids), ("held_out", hold_ids)):
        mapped = 0
        for qid in sids:
            did = str(by_id[qid].get("correct_answer_document_ids") or "").strip()
            if did and (not corpus_known or did in corpus_known):
                mapped += 1
        distributions[sname] = {
            "total": len(sids),
            "answerable": len(sids),
            "unanswerable": 0,
            "unanswerable_rate": 0.0,
            "evidence_mapped": mapped,
            "evidence_mapping_rate": round(mapped / len(sids), 4) if sids else 0.0,
        }

    suite_id = f"watsonx_docs_qa_{dataset_version}"
    return BenchmarkSplitManifest(
        suite_id=suite_id,
        dataset_id="ibm_watsonx_docs_qa",
        dataset_version=dataset_version,
        supersedes_version=supersedes_version,
        knowledge_corpus_id="ibm_watsonx_docs_qa_corpus",
        split_policy=(
            "Official test split locked as held_out; official train split partitioned via "
            "Union-Find cluster-aware split (~60% dev / ~40% validation, seed=42) grouping "
            "by document content hash and exact/near-duplicate questions (zero dev/val doc overlap)."
        ),
        seed=seed,
        dev_ids=dev_ids,
        validation_ids=val_ids,
        held_out_ids=hold_ids,
        counts={
            "dev": len(dev_ids),
            "validation": len(val_ids),
            "held_out": len(hold_ids),
            "total": len(dev_ids) + len(val_ids) + len(hold_ids),
        },
        split_distributions=distributions,
        leakage_audit=leakage,
        overlap_count=overlap,
        held_out_locked=True,
        excluded_from_knowledge_index=True,
        split_sha256=compute_split_sha256(suite_id, dataset_version, dev_ids, val_ids, hold_ids),
    )


def verify_benchmark_specific_corpus_isolation(
    suite_corpus_map: dict[str, list[Path]],
) -> list[str]:
    """Verify each benchmark corpus is disjoint from others and free of QA files."""
    errors: list[str] = []
    corpus_sets: dict[str, set[str]] = {}
    for corpus_id, paths in suite_corpus_map.items():
        resolved_set: set[str] = set()
        for p in paths:
            posix = p.as_posix()
            for marker in QA_MARKER_SUBSTRINGS:
                if marker in posix:
                    errors.append(
                        f"Benchmark QA file leaked into corpus '{corpus_id}': {posix}"
                    )
            resolved_set.add(p.resolve().as_posix())
        corpus_sets[corpus_id] = resolved_set

    ids = sorted(corpus_sets.keys())
    for i in range(len(ids)):
        for j in range(i + 1, len(ids)):
            c1, c2 = ids[i], ids[j]
            shared = corpus_sets[c1] & corpus_sets[c2]
            if shared:
                errors.append(
                    f"Cross-corpus contamination between '{c1}' and '{c2}': {sorted(shared)[:5]}"
                )
    return errors


def verify_benchmark_isolation(
    registry: DatasetRegistryManifest,
    splits: list[BenchmarkSplitManifest],
    knowledge_file_paths: list[Path],
    suite_corpus_map: dict[str, list[Path]] | None = None,
) -> list[str]:
    """Return a list of isolation violations (empty list means all checks passed)."""
    errors: list[str] = []
    for kpath in knowledge_file_paths:
        posix = kpath.as_posix()
        for marker in QA_MARKER_SUBSTRINGS:
            if marker in posix:
                errors.append(f"Benchmark QA file leaked into knowledge corpus list: {posix}")

    if suite_corpus_map is not None:
        errors.extend(verify_benchmark_specific_corpus_isolation(suite_corpus_map))

    for split in splits:
        expected_sha = compute_split_sha256(
            split.suite_id,
            split.dataset_version,
            split.dev_ids,
            split.validation_ids,
            split.held_out_ids,
        )
        if split.split_sha256 != expected_sha:
            errors.append(f"{split.suite_id}: split_sha256 mismatch")

        s_dev, s_val, s_hold = set(split.dev_ids), set(split.validation_ids), set(split.held_out_ids)
        actual_overlap = len(s_dev & s_val) + len(s_dev & s_hold) + len(s_val & s_hold)
        if actual_overlap != 0 or split.overlap_count != 0:
            errors.append(f"{split.suite_id}: non-zero split overlap ({actual_overlap})")
        if not split.held_out_locked:
            errors.append(f"{split.suite_id}: held_out_locked must be True")
        if not split.excluded_from_knowledge_index:
            errors.append(f"{split.suite_id}: excluded_from_knowledge_index must be True")
        if not s_dev or not s_val or not s_hold:
            errors.append(f"{split.suite_id}: one or more splits are empty")

    if not registry.isolation_checks.get("benchmark_qa_excluded_from_knowledge_index"):
        errors.append("Registry isolation_checks missing benchmark_qa_excluded_from_knowledge_index")
    return errors
