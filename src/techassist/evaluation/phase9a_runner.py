"""Evaluation entry point for the exact same configurable pipeline used by FastAPI."""
from techassist.api.schemas import AskRequest
from techassist.api.service import RAGService
from techassist.evaluation.metrics import (
    compute_citation_metrics,
    compute_token_f1_em,
    evaluate_retrieval_for_question,
)
from techassist.evaluation.models import EvalQuestion
from techassist.rag.prompts import DEFAULT_SERVING_PROMPT_VARIANT


def evaluate_dev_question(service: RAGService, question: EvalQuestion, pipeline_id: str,
                          corpus_id: str, *, prompt_variant: str = DEFAULT_SERVING_PROMPT_VARIANT):
    if question.split != "dev":
        raise PermissionError("Phase 9A evaluation accepts development questions only")
    request = AskRequest(question=question.question, pipeline_id=pipeline_id,
                         prompt_variant=prompt_variant,
                         corpus_id=corpus_id, suite_id=question.suite_id, split="dev")
    _, result = service.execute(request)
    raw = result.retrieved_chunks
    packed = result.supplied_chunks
    def source_pages(chunks):
        return [{(c.doc_id, p) for p in (set(c.source_pages or []) |
                ({c.page} if c.page is not None else set()))}
                for c in chunks]
    def coverage(chunks):
        docs = {c.doc_id for c in chunks}
        pages = set().union(*source_pages(chunks)) if chunks else set()
        return {
            "document_hits": sorted(docs & set(question.reference_doc_ids)),
            "page_hits": sorted(pages & set(question.reference_pages)),
            # Benchmark evidence IDs can identify pages or documents. They have not
            # been adjudicated as answer-bearing passage labels.
            "passage_label_hits": None,
            "passage_labels_available": False,
            "passage_sufficiency": "unverified",
        }
    cite_precision, _ = compute_citation_metrics(
        [c.doc_id for c in result.citations], [c.evidence_id for c in result.citations],
        question.reference_doc_ids, question.reference_evidence_ids,
        invalid_citation_refs=result.invalid_citation_refs,
    )
    f1, _ = compute_token_f1_em(result.answer, question.reference_answer)
    packed_coverage = coverage(packed)
    packed_gold = bool(packed_coverage["page_hits"] if question.reference_pages else packed_coverage["document_hits"])
    return {
        "condition": pipeline_id, "suite_id": question.suite_id,
        "is_unanswerable": question.is_unanswerable,
        "retrieval_status": "ok", "retrieved_doc_ids": [c.doc_id for c in raw],
        "retrieved_pages": [(c.doc_id, c.page) for c in raw],
        "retrieved_source_pages": [sorted(pages) for pages in source_pages(raw)],
        "supplied_doc_ids": [c.doc_id for c in packed],
        "supplied_pages": [(c.doc_id, c.page) for c in packed],
        "supplied_source_pages": [sorted(pages) for pages in source_pages(packed)],
        "gold_in_assembled_context": None if question.is_unanswerable else packed_gold,
        "citation_doc_precision": cite_precision, "token_f1": f1,
        "prompt_tokens": result.llm_call_record.get("prompt_tokens"),
        "completion_tokens": result.llm_call_record.get("completion_tokens"),
        "generation_latency_ms": result.llm_call_record.get("latency_ms"),
        "retrieval_latency_ms": result.retrieval_latency_ms,
        "cost_usd": result.llm_call_record.get("cost_usd"),
        "packed_context_tokens": result.context_tokens_used,
        "split": "dev", "question_id": question.question_id,
        "pipeline_id": pipeline_id, "configuration_sha256": result.config_sha256,
        "prompt_variant": prompt_variant,
        "prompt_version": result.prompt_version,
        "prompt_sha256": result.prompt_sha256,
        "packed_context_sha256": result.packed_context_sha256,
        "packed_context": result.packed_context,
        "completion_status": result.llm_call_record.get("completion_status"),
        "finish_reason": result.llm_call_record.get("finish_reason"),
        "model_id": result.model_id, "response_model": result.response_model,
        "llm_call_record": result.llm_call_record,
        "invalid_citation_refs": result.invalid_citation_refs,
        "candidate_chunk_ids": result.candidate_chunk_ids,
        "retrieved_chunk_ids": [c.chunk_id for c in raw],
        "supplied_chunk_ids": [c.chunk_id for c in packed],
        "retrieval_label_metrics": {} if question.is_unanswerable else evaluate_retrieval_for_question(
            question, [c.doc_id for c in raw], [(c.doc_id, c.page) for c in raw], [1, 3, 5, 8],
            source_page_sets=source_pages(raw),
        ),
        "retrieval_coverage": coverage(raw), "packed_coverage": coverage(packed),
        "citations": [c.model_dump() for c in result.citations],
        "abstained": result.abstained, "answer": result.answer,
        **({k: result.llm_call_record[k] for k in ("gate_p_sufficient", "gate_tau", "gate_decision", "skipped_llm_call")
            if k in result.llm_call_record}),
    }



def run_shared_dev_condition(
    repo_root, pipeline_id, questions, suite_configs, *, client=None,
    prompt_variant: str = DEFAULT_SERVING_PROMPT_VARIANT,
):
    """Run supported configurations with the exact /ask path; legacy reports stay read-only."""
    from pydantic import ValidationError

    from techassist.api.service import CollectionUnavailableError, EmptyGenerationError
    from techassist.chunking.chunker import EmbeddingTruncationError
    from techassist.llm.adapter import (
        ModelPinViolationError,
        ProviderUnavailableError,
        RateLimitExhaustedError,
    )
    service = RAGService(repo_root=repo_root, qdrant_client=client)
    rows = []
    stopped = False
    for question in questions:
        if question.split != "dev":
            raise PermissionError("Phase 9A evaluation accepts development questions only")
        if stopped:
            rows.append({"condition": pipeline_id, "suite_id": question.suite_id,
                         "question_id": question.question_id, "split": "dev",
                         "completion_status": "unattempted", "retrieval_status": "unattempted",
                         "is_unanswerable": question.is_unanswerable,
                         "retrieved_doc_ids": None, "retrieved_pages": None,
                         "gold_in_assembled_context": None, "answer": None,
                         "packed_context": None})
            continue
        try:
            corpus_id = suite_configs[question.suite_id].knowledge_corpus_id
            if prompt_variant == DEFAULT_SERVING_PROMPT_VARIANT:
                row = evaluate_dev_question(service, question, pipeline_id, corpus_id)
            else:
                row = evaluate_dev_question(
                    service, question, pipeline_id, corpus_id, prompt_variant=prompt_variant
                )
        except (EmbeddingTruncationError, ValidationError, ProviderUnavailableError,
                RateLimitExhaustedError, CollectionUnavailableError, EmptyGenerationError,
                ModelPinViolationError) as exc:
            status = ("failed_query_token_limit" if isinstance(exc, EmbeddingTruncationError)
                      else "invalid_query" if isinstance(exc, ValidationError)
                      else "collection_unavailable" if isinstance(exc, CollectionUnavailableError)
                      else "invalid_generation" if isinstance(exc, (EmptyGenerationError, ModelPinViolationError))
                      else "infra_error")
            row = {"condition": pipeline_id, "suite_id": question.suite_id,
                   "question_id": question.question_id, "split": "dev",
                   "completion_status": status, "retrieval_status": "unavailable",
                   "is_unanswerable": question.is_unanswerable,
                   "retrieved_doc_ids": None, "retrieved_pages": None,
                   "gold_in_assembled_context": None,
                   "error_type": type(exc).__name__, "answer": None, "packed_context": None}
        rows.append(row)
        if row["completion_status"] == "infra_error":
            stopped = True  # Preserve an explicit row for every requested question.
    return rows
