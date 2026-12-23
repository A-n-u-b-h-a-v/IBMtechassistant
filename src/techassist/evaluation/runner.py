"""Resumable, rate-limit-aware evaluation runner with 6-tuple caching and failure taxonomy."""

from __future__ import annotations

import json
import os
import time
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from langchain_core.messages import AIMessage
from openai import APIConnectionError, APIStatusError, APITimeoutError, RateLimitError

from techassist.chunking.tokenizer import EmbeddingTokenizer
from techassist.evaluation.cache import EvalResponseCache, sha256_text
from techassist.evaluation.circuit_breaker import _extract_retry_after_s
from techassist.evaluation.metrics import (
    aggregate_retrieval_metrics,
    compute_abstention_prf1,
    compute_citation_metrics,
    compute_latency_percentiles,
    compute_product_version_accuracy,
    compute_token_f1_em,
    evaluate_retrieval_for_question,
)
from techassist.evaluation.models import (
    CompletionStatus,
    EvalCondition,
    EvalConfig,
    EvalQuestion,
    EvalSplit,
    FailureCategory,
    PerQuestionResult,
    SuiteRunSummary,
)
from techassist.llm.adapter import ModelPinViolationError, RateLimitExhaustedError
from techassist.llm.models import LLMCallRecord
from techassist.rag.models import RetrievedChunk
from techassist.rag.prompts import (
    assemble_context,
    build_grounded_prompt,
    compute_prompt_sha256,
    config_sha256,
    extract_citations_detailed,
)


def _utc_now() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def _extract_finish_and_reasoning(ai_msg: Any) -> tuple[str | None, int | None]:
    """Extract completion finish_reason and reasoning token usage cleanly."""
    meta = getattr(ai_msg, "response_metadata", None) or {}
    finish_reason = meta.get("finish_reason")
    if finish_reason is not None:
        finish_reason = str(finish_reason)

    reasoning_tokens: int | None = None
    tok_usage = meta.get("token_usage") or {}
    if isinstance(tok_usage, dict):
        details = tok_usage.get("completion_tokens_details") or {}
        if isinstance(details, dict) and details.get("reasoning_tokens") is not None:
            reasoning_tokens = int(details["reasoning_tokens"])

    if reasoning_tokens is None:
        usage_meta = getattr(ai_msg, "usage_metadata", None) or {}
        if isinstance(usage_meta, dict):
            out_det = usage_meta.get("output_token_details") or {}
            if isinstance(out_det, dict) and out_det.get("reasoning") is not None:
                reasoning_tokens = int(out_det["reasoning"])

    return finish_reason, reasoning_tokens


def _classify_infra_exception(exc: Exception) -> FailureCategory:
    if isinstance(exc, ModelPinViolationError):
        return "infra_model_pin_violation"
    if isinstance(exc, APITimeoutError):
        return "infra_timeout"
    if isinstance(exc, RateLimitError) or getattr(exc, "status_code", None) == 429:
        return "infra_rate_limit"
    cause = exc.__cause__
    if cause is not None and cause is not exc:
        if isinstance(cause, RateLimitError) or getattr(cause, "status_code", None) == 429:
            return "infra_rate_limit"
        if isinstance(cause, APITimeoutError):
            return "infra_timeout"
    return "infra_gateway_error"


def _classify_completion_status(answer: str, finish_reason: str | None) -> CompletionStatus:
    if not answer or not answer.strip():
        return "empty"
    if finish_reason and finish_reason.lower() in {"length", "max_tokens"}:
        return "truncated"
    return "complete"


class ResumableEvalRunner:
    """Resumable evaluation engine enforcing rate limits, 6-tuple caching, and failure separation."""

    def __init__(
        self,
        eval_config: EvalConfig,
        *,
        cache: EvalResponseCache | None = None,
        tokenizer: EmbeddingTokenizer | None = None,
        sleep_fn: Callable[[float], None] = time.sleep,
        repo_root: Path | None = None,
    ) -> None:
        self.eval_config = eval_config
        self.repo_root = (repo_root or Path.cwd()).resolve()
        cache_dir = Path(eval_config.execution.cache_dir)
        if not cache_dir.is_absolute():
            cache_dir = self.repo_root / cache_dir
        self.cache = cache or EvalResponseCache(cache_dir / "response_cache.sqlite")
        self.tokenizer = tokenizer or EmbeddingTokenizer(
            "BAAI/bge-small-en-v1.5", max_input_tokens=512
        )
        self.sleep_fn = sleep_fn
        self._last_llm_call_ts = 0.0
        self._prompt = build_grounded_prompt()
        self._prompt_hash = compute_prompt_sha256()

    def _run_dir(self, run_id: str) -> Path:
        runs_root = Path(self.eval_config.execution.runs_dir)
        base = runs_root if runs_root.is_absolute() else (self.repo_root / runs_root)
        return base / run_id

    @staticmethod
    def _load_existing_results(jsonl_path: Path) -> dict[str, PerQuestionResult]:
        done: dict[str, PerQuestionResult] = {}
        if not jsonl_path.is_file():
            return done
        with jsonl_path.open("r", encoding="utf-8") as fh:
            for line in fh:
                s = line.strip()
                if not s:
                    continue
                rec = PerQuestionResult.model_validate(json.loads(s))
                done[rec.question_id] = rec
        return done

    @staticmethod
    def _append_result(jsonl_path: Path, record: PerQuestionResult) -> None:
        jsonl_path.parent.mkdir(parents=True, exist_ok=True)
        with jsonl_path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(record.model_dump(), ensure_ascii=False) + "\n")
            fh.flush()
            os.fsync(fh.fileno())

    def _invoke_with_rate_limit(
        self,
        chat_model: Any,
        messages: list[Any],
    ) -> tuple[AIMessage, LLMCallRecord]:
        """Pace calls and respect Retry-After headers across bounded retries without fallback."""
        exec_cfg = self.eval_config.execution
        elapsed = time.monotonic() - self._last_llm_call_ts
        if exec_cfg.rate_limit_min_interval_s > 0 and elapsed < exec_cfg.rate_limit_min_interval_s:
            self.sleep_fn(exec_cfg.rate_limit_min_interval_s - elapsed)

        attempts = exec_cfg.max_retries + 1
        last_exc: Exception | None = None
        for attempt in range(attempts):
            self._last_llm_call_ts = time.monotonic()
            try:
                return chat_model.invoke(messages)
            except (ModelPinViolationError, RateLimitExhaustedError):
                # PinnedChatModel.invoke already owns the bounded retry budget; never amplify retries.
                raise
            except (
                RateLimitError,
                APITimeoutError,
                APIConnectionError,
                APIStatusError,
            ) as exc:
                last_exc = exc
                status = getattr(exc, "status_code", None)
                cause_status = getattr(exc.__cause__, "status_code", None) if exc.__cause__ else None
                retryable = (
                    isinstance(exc, (RateLimitError, APITimeoutError, APIConnectionError))
                    or status in {429, 500, 502, 503, 504}
                    or cause_status in {429, 500, 502, 503, 504}
                )
                if not retryable or attempt >= attempts - 1:
                    raise
                retry_after = (
                    _extract_retry_after_s(exc)
                    or (_extract_retry_after_s(exc.__cause__) if exc.__cause__ else None)
                )
                delay = (
                    retry_after
                    if (exec_cfg.respect_retry_after and retry_after is not None)
                    else float(exec_cfg.retry_backoff_base_s * (2**attempt))
                )
                self.sleep_fn(delay)
        assert last_exc is not None
        raise last_exc

    def run_retrieval_eval(
        self,
        *,
        run_id: str,
        suite_id: str,
        split: EvalSplit,
        questions: list[EvalQuestion],
        rag_pipeline: Any,
        condition: EvalCondition,
        max_k: int | None = None,
    ) -> dict[str, Any]:
        """Execute deterministic retrieval-only evaluation prior to costly E2E generation."""
        run_dir = self._run_dir(run_id)
        jsonl_path = run_dir / "retrieval_per_question.jsonl"
        existing: dict[str, dict[str, Any]] = {}
        if jsonl_path.is_file():
            with jsonl_path.open("r", encoding="utf-8") as fh:
                for line in fh:
                    if line.strip():
                        row = json.loads(line)
                        existing[str(row["question_id"])] = row

        ks = self.eval_config.execution.retrieval_ks
        k_limit = max_k or max(ks)
        rows: list[dict[str, Any]] = []
        latencies_ms: list[float] = []

        for q in questions:
            if q.question_id in existing:
                row = existing[q.question_id]
                rows.append(row)
                latencies_ms.append(float(row["retrieval_latency_ms"]))
                continue
            t0 = time.perf_counter()
            hits: list[RetrievedChunk] = rag_pipeline.retrieve_only(q.question, top_k=k_limit)
            lat_ms = round((time.perf_counter() - t0) * 1000.0, 2)
            doc_ids = [h.doc_id for h in hits]
            pages = [(h.doc_id, h.page) for h in hits]
            metrics = (
                evaluate_retrieval_for_question(q, doc_ids, pages, ks)
                if not q.is_unanswerable
                else {}
            )
            row = {
                "run_id": run_id,
                "suite_id": suite_id,
                "split": split,
                "condition": condition,
                "question_id": q.question_id,
                "is_unanswerable": q.is_unanswerable,
                "retrieved_doc_ids": doc_ids,
                "retrieved_evidence_ids": [h.evidence_id for h in hits],
                "retrieved_pages": pages,
                "retrieval_latency_ms": lat_ms,
                "metrics": metrics,
            }
            jsonl_path.parent.mkdir(parents=True, exist_ok=True)
            with jsonl_path.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(row, ensure_ascii=False) + "\n")
            rows.append(row)
            latencies_ms.append(lat_ms)

        agg = aggregate_retrieval_metrics([r["metrics"] for r in rows])
        lat_sorted = sorted(latencies_ms)
        summary = {
            "run_id": run_id,
            "suite_id": suite_id,
            "split": split,
            "condition": condition,
            "question_count": len(questions),
            "answerable_evaluated": sum(1 for r in rows if r["metrics"]),
            "retrieval_metrics": agg,
            "retrieval_p50_ms": round(lat_sorted[len(lat_sorted) // 2], 2) if lat_sorted else None,
            "retrieval_p95_ms": (
                round(lat_sorted[min(len(lat_sorted) - 1, int(0.95 * (len(lat_sorted) - 1)))], 2)
                if lat_sorted
                else None
            ),
        }
        tmp = (run_dir / "retrieval_summary.json").with_suffix(".json.tmp")
        tmp.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
        os.replace(tmp, run_dir / "retrieval_summary.json")
        return summary

    def _build_condition_context(
        self,
        *,
        question: EvalQuestion,
        condition: EvalCondition,
        rag_pipeline: Any | None,
        max_context_tokens: int,
    ) -> tuple[str, list[RetrievedChunk], float | None, str]:
        if condition == "closed_book":
            return "(Closed-book evaluation: no external context provided.)", [], None, "closed_book"

        if condition == "oracle_context":
            oracle_chunks: list[RetrievedChunk] = []
            for idx, snippet in enumerate(question.oracle_contexts, start=1):
                doc_id = (
                    question.reference_doc_ids[idx - 1]
                    if idx - 1 < len(question.reference_doc_ids)
                    else (question.reference_doc_ids[0] if question.reference_doc_ids else "oracle_doc")
                )
                ev_id = (
                    question.reference_evidence_ids[idx - 1]
                    if idx - 1 < len(question.reference_evidence_ids)
                    else doc_id
                )
                page_no = (
                    question.reference_pages[idx - 1][1]
                    if idx - 1 < len(question.reference_pages)
                    else None
                )
                oracle_chunks.append(
                    RetrievedChunk(
                        rank=idx,
                        score=1.0,
                        chunk_id=f"{ev_id}::oracle_{idx:02d}",
                        doc_id=doc_id,
                        evidence_id=ev_id,
                        corpus_id=question.suite_id,
                        dataset_version=self.eval_config.dataset_version,
                        source_format="pdf" if page_no is not None else "txt",
                        page=page_no,
                        section="OracleContext" if page_no is None else None,
                        passage_id=f"p{idx:04d}" if page_no is None else None,
                        retrieval_mode="dense",
                        pipeline_id="oracle_context",
                        config_sha256=config_sha256({"condition": "oracle_context"}),
                        page_content=snippet,
                    )
                )
            ctx_text, included, _ = assemble_context(
                oracle_chunks,
                tokenizer=self.tokenizer,
                max_context_tokens=max_context_tokens,
            )
            return ctx_text, included, 0.0, config_sha256({"condition": "oracle_context"})

        if rag_pipeline is None:
            raise ValueError(f"rag_pipeline is required for condition '{condition}'")
        t0 = time.perf_counter()
        retrieved = rag_pipeline.retrieve_only(question.question)
        ret_ms = round((time.perf_counter() - t0) * 1000.0, 2)
        ctx_text, included, _ = assemble_context(
            retrieved,
            tokenizer=self.tokenizer,
            max_context_tokens=max_context_tokens,
        )
        return ctx_text, included, ret_ms, rag_pipeline.cfg_sha

    def run_generation_eval(
        self,
        *,
        run_id: str,
        suite_id: str,
        split: EvalSplit,
        questions: list[EvalQuestion],
        condition: EvalCondition,
        chat_model: Any,
        rag_pipeline: Any | None = None,
        max_context_tokens: int = 3000,
        judge: Any | None = None,
        ragas_embeddings: Any | None = None,
        fail_after_questions: int | None = None,
    ) -> SuiteRunSummary:
        """Execute resumable E2E / closed-book / oracle-context generation evaluation."""
        run_dir = self._run_dir(run_id)
        jsonl_path = run_dir / "per_question.jsonl"
        completed_map = self._load_existing_results(jsonl_path)

        results: list[PerQuestionResult] = []
        retrieval_per_q: list[dict[str, float]] = []
        retrieved_texts_by_qid: dict[str, list[str]] = {}
        processed_new = 0
        model_id = str(getattr(chat_model.config, "model_id", "unknown"))

        for q in questions:
            if q.question_id in completed_map:
                res = completed_map[q.question_id]
                results.append(res)
                if not q.is_unanswerable and res.retrieved_doc_ids:
                    retrieval_per_q.append(
                        evaluate_retrieval_for_question(
                            q,
                            res.retrieved_doc_ids,
                            [(d, p) for d, p in res.retrieved_pages],
                            self.eval_config.execution.retrieval_ks,
                        )
                    )
                continue

            ctx_text, included, ret_ms, pipe_sha = self._build_condition_context(
                question=q,
                condition=condition,
                rag_pipeline=rag_pipeline,
                max_context_tokens=max_context_tokens,
            )
            ctx_hash = sha256_text(ctx_text)
            cached = self.cache.get(
                dataset_version=self.eval_config.dataset_version,
                question_id=q.question_id,
                pipeline_config_sha256=pipe_sha,
                prompt_hash=self._prompt_hash,
                context_hash=ctx_hash,
                model_identity=model_id,
            )

            answer_text = ""
            response_model: str | None = None
            finish_reason: str | None = None
            completion_status: CompletionStatus = "complete"
            reasoning_tokens: int | None = None
            pt: int | None = None
            ct: int | None = None
            tt: int | None = None
            cost_usd = 0.0
            gen_ms: float | None = None
            tot_ms: float | None = None
            from_cache = False
            failure_cat: FailureCategory = "none"
            error_detail: str | None = None

            if cached is not None:
                from_cache = True
                answer_text = str(cached["answer"])
                response_model = cached.get("response_model")
                finish_reason = cached.get("finish_reason")
                completion_status = cached.get("completion_status", "complete")
                reasoning_tokens = cached.get("reasoning_tokens")
                pt = cached.get("prompt_tokens")
                ct = cached.get("completion_tokens")
                tt = cached.get("total_tokens")
                cost_usd = 0.0
            else:
                messages = self._prompt.format_messages(
                    question=q.question,
                    context=ctx_text,
                )
                tg0 = time.perf_counter()
                try:
                    ai_msg, rec = self._invoke_with_rate_limit(chat_model, messages)
                    gen_ms = round((time.perf_counter() - tg0) * 1000.0, 2)
                    tot_ms = round((ret_ms or 0.0) + gen_ms, 2)
                    raw_c = getattr(ai_msg, "content", ai_msg)
                    answer_text = raw_c if isinstance(raw_c, str) else str(raw_c)
                    response_model = rec.response_model
                    pt = rec.prompt_tokens
                    ct = rec.completion_tokens
                    tt = rec.total_tokens
                    cost_usd = float(rec.cost_usd)
                    finish_reason, reasoning_tokens = _extract_finish_and_reasoning(ai_msg)
                    completion_status = _classify_completion_status(answer_text, finish_reason)
                    if completion_status in {"truncated", "empty"}:
                        failure_cat = "quality_truncated"
                    else:
                        self.cache.put(
                            dataset_version=self.eval_config.dataset_version,
                            question_id=q.question_id,
                            pipeline_config_sha256=pipe_sha,
                            prompt_hash=self._prompt_hash,
                            context_hash=ctx_hash,
                            model_identity=model_id,
                            payload={
                                "answer": answer_text,
                                "response_model": response_model,
                                "finish_reason": finish_reason,
                                "completion_status": completion_status,
                                "reasoning_tokens": reasoning_tokens,
                                "prompt_tokens": pt,
                                "completion_tokens": ct,
                                "total_tokens": tt,
                            },
                        )
                except Exception as exc:  # noqa: BLE001
                    completion_status = "infra_error"
                    failure_cat = _classify_infra_exception(exc)
                    error_detail = f"{type(exc).__name__}: {exc}"

            citations, invalid_refs, abstained = extract_citations_detailed(answer_text, included)
            cited_docs = [c.doc_id for c in citations]
            cited_evs = [c.evidence_id for c in citations]
            ret_docs = [c.doc_id for c in included]
            ret_evs = [c.evidence_id for c in included]
            ret_pages = [(c.doc_id, c.page) for c in included]
            retrieved_texts_by_qid[q.question_id] = [c.page_content for c in included]

            f1_val: float | None = None
            em_val: float | None = None
            if (
                completion_status != "infra_error"
                and q.reference_answer
                and not q.is_unanswerable
            ):
                f1_val, em_val = compute_token_f1_em(answer_text, q.reference_answer)

            cite_prec, cite_cov = (None, None)
            if completion_status != "infra_error" and condition != "closed_book":
                cite_prec, cite_cov = compute_citation_metrics(
                    cited_docs,
                    cited_evs,
                    q.reference_doc_ids,
                    q.reference_evidence_ids,
                )

            judge_scores = None
            if (
                judge is not None
                and completion_status == "complete"
                and failure_cat == "none"
            ):
                try:
                    judge_scores, _jrec = judge.score_answer(
                        question=q, answer=answer_text, context=ctx_text
                    )
                except Exception:  # noqa: BLE001
                    judge_scores = None

            if failure_cat == "none":
                if q.is_unanswerable is True and not abstained or q.is_unanswerable is False and abstained:
                    failure_cat = "quality_wrong_abstention"
                elif (
                    condition != "closed_book"
                    and not q.is_unanswerable
                    and q.reference_doc_ids
                    and not any(d in set(q.reference_doc_ids) for d in ret_docs)
                ):
                    failure_cat = "quality_retrieval_miss"
                elif judge_scores is not None and judge_scores.unsupported_claim_rate >= 0.5:
                    failure_cat = "quality_ungrounded"

            res = PerQuestionResult(
                run_id=run_id,
                eval_version=self.eval_config.eval_version,
                dataset_version=self.eval_config.dataset_version,
                suite_id=suite_id,
                split=split,
                condition=condition,
                question_id=q.question_id,
                pipeline_config_sha256=pipe_sha,
                prompt_hash=self._prompt_hash,
                context_hash=ctx_hash,
                model_id=model_id,
                response_model=response_model,
                from_cache=from_cache,
                answer=answer_text,
                abstained=abstained,
                finish_reason=finish_reason,
                completion_status=completion_status,
                reasoning_tokens=reasoning_tokens,
                prompt_tokens=pt,
                completion_tokens=ct,
                total_tokens=tt,
                cost_usd=cost_usd,
                retrieval_latency_ms=ret_ms,
                generation_latency_ms=gen_ms,
                total_latency_ms=tot_ms,
                retrieved_doc_ids=ret_docs,
                retrieved_evidence_ids=ret_evs,
                retrieved_pages=ret_pages,
                cited_evidence_ids=cited_evs,
                valid_citation_count=len(citations),
                total_citation_count=len(citations) + len(invalid_refs),
                is_unanswerable=q.is_unanswerable,
                product_version_tag=q.product_version_tag,
                reference_answer=q.reference_answer,
                token_f1=f1_val,
                exact_match=em_val,
                citation_precision=cite_prec,
                citation_evidence_coverage=cite_cov,
                judge_scores=judge_scores,
                failure_category=failure_cat,
                error_detail=error_detail,
                recorded_at=_utc_now(),
            )
            self._append_result(jsonl_path, res)
            results.append(res)
            if not q.is_unanswerable and ret_docs:
                retrieval_per_q.append(
                    evaluate_retrieval_for_question(
                        q,
                        ret_docs,
                        [(d, p) for d, p in ret_pages],
                        self.eval_config.execution.retrieval_ks,
                    )
                )
            processed_new += 1
            if fail_after_questions is not None and processed_new >= fail_after_questions:
                raise RuntimeError(
                    f"Simulated interruption after {processed_new} new question(s)."
                )

        # Aggregate separating infra failures vs quality failures.
        infra_counts: dict[str, int] = {}
        quality_counts: dict[str, int] = {}
        for r in results:
            if r.failure_category.startswith("infra_"):
                infra_counts[r.failure_category] = infra_counts.get(r.failure_category, 0) + 1
            elif r.failure_category.startswith("quality_"):
                quality_counts[r.failure_category] = quality_counts.get(r.failure_category, 0) + 1

        f1s = [r.token_f1 for r in results if r.token_f1 is not None]
        ems = [r.exact_match for r in results if r.exact_match is not None]
        cprecs = [r.citation_precision for r in results if r.citation_precision is not None]
        ccovs = [
            r.citation_evidence_coverage
            for r in results
            if r.citation_evidence_coverage is not None
        ]
        gen_metrics: dict[str, float] = {}
        if f1s:
            gen_metrics["token_f1"] = round(sum(f1s) / len(f1s), 4)
        if ems:
            gen_metrics["exact_match"] = round(sum(ems) / len(ems), 4)
        if cprecs:
            gen_metrics["citation_precision"] = round(sum(cprecs) / len(cprecs), 4)
        if ccovs:
            gen_metrics["citation_evidence_coverage"] = round(sum(ccovs) / len(ccovs), 4)

        j_rows = [r.judge_scores for r in results if r.judge_scores is not None]
        if j_rows:
            gen_metrics["judge_correctness"] = round(sum(j.correctness for j in j_rows) / len(j_rows), 4)
            gen_metrics["judge_relevance"] = round(sum(j.relevance for j in j_rows) / len(j_rows), 4)
            gen_metrics["judge_faithfulness"] = round(sum(j.faithfulness for j in j_rows) / len(j_rows), 4)
            gen_metrics["judge_completeness"] = round(sum(j.completeness for j in j_rows) / len(j_rows), 4)
            gen_metrics["judge_unsupported_claim_rate"] = round(
                sum(j.unsupported_claim_rate for j in j_rows) / len(j_rows), 4
            )

        ragas_out: dict[str, Any] = {}
        if (
            self.eval_config.ragas.enabled
            and judge is not None
            and ragas_embeddings is not None
            and condition != "closed_book"
        ):
            ragas_samples = [
                {
                    "user_input": q.question,
                    "retrieved_contexts": (
                        retrieved_texts_by_qid.get(q.question_id)
                        or (q.oracle_contexts if condition == "oracle_context" else None)
                        or r.retrieved_evidence_ids
                        or ["none"]
                    ),
                    "response": r.answer,
                    "reference": q.reference_answer or "",
                }
                for q, r in zip(questions, results, strict=True)
                if r.completion_status == "complete" and not r.failure_category.startswith("infra_")
            ][: self.eval_config.ragas.max_sample_size]
            if ragas_samples:
                from techassist.evaluation.ragas_adapter import run_ragas_evaluation

                ragas_out = run_ragas_evaluation(
                    ragas_samples,
                    langchain_llm=judge.pinned_model.as_langchain_model(),
                    embeddings=ragas_embeddings,
                    metric_names=self.eval_config.ragas.metrics,
                )

        summary = SuiteRunSummary(
            run_id=run_id,
            eval_version=self.eval_config.eval_version,
            dataset_version=self.eval_config.dataset_version,
            suite_id=suite_id,
            split=split,
            condition=condition,
            total_questions=len(questions),
            completed_questions=sum(1 for r in results if r.completion_status == "complete"),
            uncached_calls=sum(1 for r in results if not r.from_cache and r.completion_status != "infra_error"),
            cache_hits=sum(1 for r in results if r.from_cache),
            infra_failure_count=sum(infra_counts.values()),
            infra_failures_by_category=infra_counts,
            quality_failure_count=sum(quality_counts.values()),
            quality_failures_by_category=quality_counts,
            retrieval_metrics=aggregate_retrieval_metrics(retrieval_per_q),
            generation_metrics=gen_metrics,
            abstention_metrics=compute_abstention_prf1(results),
            product_version_accuracy=compute_product_version_accuracy(results),
            latency_stats_ms=compute_latency_percentiles(results),
            total_cost_usd=round(sum(r.cost_usd for r in results), 6),
            ragas_scores=ragas_out,
        )
        run_dir.mkdir(parents=True, exist_ok=True)
        tmp = (run_dir / "summary.json").with_suffix(".json.tmp")
        tmp.write_text(json.dumps(summary.model_dump(), indent=2) + "\n", encoding="utf-8")
        os.replace(tmp, run_dir / "summary.json")
        return summary
