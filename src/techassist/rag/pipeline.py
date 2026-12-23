"""Single configurable LangChain LCEL RAG pipeline serving both V0 control and V1 baseline."""

from __future__ import annotations

import hashlib
import inspect
import time
from pathlib import Path
from typing import Any

import yaml
from langchain_core.documents import Document
from langchain_core.runnables import RunnableLambda
from qdrant_client import QdrantClient

from techassist.chunking.chunker import ChunkerSettings, ConfigurableChunker
from techassist.chunking.tokenizer import EmbeddingTokenizer
from techassist.config import get_settings
from techassist.indexing.qdrant_index import QdrantIndexer, build_collection_name
from techassist.llm.adapter import PinnedChatModel
from techassist.llm.models import LLMPinConfig
from techassist.observability.security import scan_for_prompt_injection
from techassist.rag.models import BaselinePipelineConfig, RAGAnswer, RetrievedChunk
from techassist.rag.prompts import (
    DEFAULT_SERVING_PROMPT_VARIANT,
    PROMPT_VARIANTS,
    PROMPT_VERSION,  # noqa: F401  # Re-exported for historical Phase 8 script compatibility
    assemble_context,
    build_grounded_prompt,  # noqa: F401  # Re-exported for historical Phase 8 script compatibility
    build_prompt_variant,
    compute_prompt_sha256,  # noqa: F401  # Re-exported for historical Phase 8 script compatibility
    compute_prompt_variant_sha256,
    config_sha256,
    extract_citations_detailed,
)


def load_baseline_config(path: Path | str) -> BaselinePipelineConfig:
    """Load and validate a frozen V0 or V1 YAML configuration."""
    raw = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    return BaselinePipelineConfig.model_validate(raw)


def load_llm_pin_config(path: Path | str) -> LLMPinConfig:
    """Load and validate the pinned LLM configuration referenced by V0/V1."""
    raw = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    return LLMPinConfig.model_validate(raw)


class EmptyGenerationError(RuntimeError):
    """The generator returned no usable answer or an error completion."""


class UngroundedGenerationError(EmptyGenerationError):
    """A substantive answer was generated without any supplied evidence."""


class ConfigurableRAGPipeline:
    """Single configurable LCEL pipeline executing V0 (naive dense) or V1 (hybrid RRF)."""

    def __init__(
        self,
        config: BaselinePipelineConfig,
        *,
        corpus_id: str,
        collection_name: str | None = None,
        qdrant_client: QdrantClient | None = None,
        chat_model: Any | None = None,
        observability: Any | None = None,
        repo_root: Path | None = None,
        prompt_variant: str = DEFAULT_SERVING_PROMPT_VARIANT,
        decision_client: Any | None = None,
    ) -> None:
        self.repo_root = (repo_root or Path.cwd()).resolve()
        self.config = config
        self.corpus_id = corpus_id
        self.cfg_sha = config_sha256(config.model_dump())
        self.collection_name = collection_name or build_collection_name(
            config=config, corpus_id=corpus_id, cfg_sha=self.cfg_sha
        )
        self.tokenizer = EmbeddingTokenizer(
            model_name="BAAI/bge-small-en-v1.5" if config.pipeline_id == "v2_doc2" else config.embedding.model_name,
            max_input_tokens=512 if config.pipeline_id == "v2_doc2" else config.embedding.max_input_tokens,
        )
        self.chunker = ConfigurableChunker(
            ChunkerSettings(
                strategy=config.chunking.strategy,
                chunk_size_tokens=config.chunking.chunk_size_tokens,
                chunk_overlap_tokens=config.chunking.chunk_overlap_tokens,
                hard_max_tokens=config.chunking.hard_max_tokens,
                preserve_boundaries=config.chunking.preserve_boundaries,
                include_title_and_breadcrumbs=bool(
                    config.chunking.include_title_and_breadcrumbs
                ),
            ),
            tokenizer=self.tokenizer,
        )
        from techassist.rag.v2_retrieval import V2CandidateIndexer
        indexer_class = V2CandidateIndexer if config.pipeline_id == "v2_doc2" else QdrantIndexer
        self.indexer = indexer_class(
            config,
            client=qdrant_client,
            tokenizer=self.tokenizer,
            repo_root=self.repo_root,
        )
        pin_path = Path(config.llm_pin_config)
        if not pin_path.is_absolute():
            pin_path = self.repo_root / pin_path
        self.llm_pin = load_llm_pin_config(pin_path)
        self._chat_model = chat_model
        self._decision_client = decision_client
        self.observability = observability
        if prompt_variant not in PROMPT_VARIANTS:
            raise ValueError(
                f"Unknown prompt variant '{prompt_variant}'. Expected one of {sorted(PROMPT_VARIANTS)}."
            )
        self.prompt_variant = prompt_variant
        self.prompt_version = PROMPT_VARIANTS[prompt_variant]["prompt_version"]
        self.prompt = build_prompt_variant(prompt_variant)
        self.prompt_sha256 = compute_prompt_variant_sha256(prompt_variant)

        # Single configurable LCEL runnable composition for both V0 and V1.
        self._lcel_chain = (
            RunnableLambda(self._stage_retrieve_and_context)
            | RunnableLambda(self._stage_prompt_and_generate)
        )

    def _get_chat_model(self) -> Any:
        if self._chat_model is None:
            settings = get_settings()
            if self.llm_pin.gateway_name == "freellmapi":
                if settings.freellmapi_api_key is None:
                    raise RuntimeError(
                        "FREELLMAPI_API_KEY is required in environment/.env to run live generation."
                    )
                api_key = settings.freellmapi_api_key.get_secret_value()
            else:
                api_key = "ollama"
            self._chat_model = PinnedChatModel(config=self.llm_pin, api_key=api_key)
        return self._chat_model

    @classmethod
    def from_yaml(
        cls,
        config_path: Path | str,
        *,
        corpus_id: str,
        collection_name: str | None = None,
        qdrant_client: QdrantClient | None = None,
        chat_model: Any | None = None,
        observability: Any | None = None,
        repo_root: Path | None = None,
        prompt_variant: str = DEFAULT_SERVING_PROMPT_VARIANT,
        decision_client: Any | None = None,
    ) -> ConfigurableRAGPipeline:
        """Instantiate pipeline directly from a frozen YAML config file."""
        root = (repo_root or Path.cwd()).resolve()
        p = Path(config_path)
        cfg = load_baseline_config(p if p.is_absolute() else (root / p))
        return cls(
            cfg,
            corpus_id=corpus_id,
            collection_name=collection_name,
            qdrant_client=qdrant_client,
            chat_model=chat_model,
            observability=observability,
            repo_root=root,
            prompt_variant=prompt_variant,
            decision_client=decision_client,
        )

    def chunk_and_index(
        self,
        documents: list[Document],
        *,
        fail_after_batches: int | None = None,
    ) -> dict[str, Any]:
        """Chunk ingested Documents with zero-truncation enforcement and index into Qdrant."""
        if self.config.pipeline_id == "v2_doc2":
            raise ValueError(
                "v2_doc2 is query-only via ConfigurableRAGPipeline.chunk_and_index() because "
                "voyage-4-nano requires Ollama rather than FastEmbed. Build V2 collections with "
                "techassist.experiments.v2_phase6_full_corpus_eval.build_v2_candidate_collections()."
            )
        t0 = time.perf_counter()
        chunks = self.chunker.chunk_documents(documents)
        chunk_s = time.perf_counter() - t0
        index_summary = self.indexer.index_chunks(
            chunks,
            corpus_id=self.corpus_id,
            collection_name=self.collection_name,
            fail_after_batches=fail_after_batches,
        )
        token_counts = [int(c.metadata["chunk_total_tokens_with_special"]) for c in chunks]
        index_summary["chunking_wall_time_s"] = round(chunk_s, 4)
        index_summary["input_documents_count"] = len(documents)
        index_summary["chunk_count"] = len(chunks)
        index_summary["max_chunk_total_tokens"] = max(token_counts) if token_counts else 0
        index_summary["avg_chunk_content_tokens"] = (
            round(
                sum(int(c.metadata["chunk_content_tokens"]) for c in chunks) / len(chunks),
                2,
            )
            if chunks
            else 0.0
        )
        return index_summary

    def retrieve_only(self, query: str, *, top_k: int | None = None) -> list[RetrievedChunk]:
        """Run deterministic dense or hybrid-RRF retrieval without calling the LLM."""
        return self.indexer.retrieve(
            self.collection_name,
            query,
            top_k=top_k or self.config.retrieval.top_k,
        )

    def _get_decision_client(self) -> Any:
        if self._decision_client is None:
            from techassist.rag.v2_retrieval import (
                _build_default_decision_client,
                _raise_mapped_decision_error,
            )

            try:
                self._decision_client = _build_default_decision_client(self.repo_root)
            except Exception as exc:
                _raise_mapped_decision_error(exc, stage="decision_client")
                raise
        return self._decision_client

    def _stage_retrieve_and_context(self, payload: dict[str, Any]) -> dict[str, Any]:
        query = str(payload["question"])
        from techassist.observability.privacy import redact_sensitive_text

        query = redact_sensitive_text(query)
        top_k = payload.get("top_k") or self.config.retrieval.top_k
        v3_gated = bool(payload.get("v3_gated"))
        v4_retriever = payload.get("v4_retriever")
        v4_corpus_id = payload.get("v4_corpus_id")
        collection_name_override: str | None = None
        max_ctx_override: int | None = None
        trace_session = payload.get("trace_session")
        siblings_added = 0
        rerank_from_cache = False
        t0 = time.perf_counter()
        if v4_retriever is not None and v4_corpus_id is not None:
            candidates, chunks = v4_retriever.retrieve(v4_corpus_id, query, top_k=top_k)
            collection_name_override = v4_retriever.collection_label_for(v4_corpus_id)
            max_ctx_override = v4_retriever.max_context_tokens_for(v4_corpus_id)
        elif self.config.pipeline_id == "v2_doc2":
            if v3_gated:
                from techassist.indexing.rerankers import dedup_ranked_chunks
                from techassist.rag.v2_retrieval import (
                    expand_target_section_siblings_budget,
                    rerank_candidates_gemini,
                )

                candidates = self.indexer.fused(self.collection_name, query)
                d_client = self._get_decision_client()
                reranked, rerank_from_cache = rerank_candidates_gemini(
                    query, candidates, decision_client=d_client
                )
                is_pdf = bool(self.config.retrieval.pdf_page_dedup) and "redbooks" in self.collection_name
                base_sel = dedup_ranked_chunks(
                    reranked,
                    max_per_doc=self.config.retrieval.max_per_doc,
                    pdf_page_dedup=is_pdf,
                    top_k=top_k,
                )
                if is_pdf:
                    chunks = base_sel
                else:
                    chunks, siblings_added = expand_target_section_siblings_budget(
                        base_sel,
                        self.indexer.get_chunks_by_doc(self.collection_name),
                        rank_limit=2,
                    )
            else:
                candidates, chunks = self.indexer.retrieve_with_candidates(self.collection_name, query, top_k=top_k)
        else:
            chunks = self.retrieve_only(query, top_k=top_k)
            candidates = chunks

        retrieval_ms = (time.perf_counter() - t0) * 1000.0
        if trace_session is not None:
            ret_attrs: dict[str, Any] = {
                "collection_name": collection_name_override or self.collection_name,
                "retrieval_mode": self.config.retrieval.mode,
                "top_k": top_k,
                "retrieved_count": len(chunks),
                "retrieved_chunk_ids": [c.chunk_id for c in chunks],
                "candidate_chunk_ids": [c.chunk_id for c in candidates],
                "retrieved_doc_ids": [c.doc_id for c in chunks],
            }
            if v3_gated:
                from techassist.rag.v2_retrieval import V3_DECISION_MODEL

                ret_attrs["rerank_model"] = V3_DECISION_MODEL
                ret_attrs["siblings_added"] = siblings_added
            trace_session.add_stage_span(
                stage="retrieval",
                latency_ms=retrieval_ms,
                from_cache=rerank_from_cache,
                attributes=ret_attrs,
            )

        tc0 = time.perf_counter()
        effective_max_ctx = max_ctx_override or self.config.generation.max_context_tokens
        ctx_text, included, ctx_tokens = assemble_context(
            chunks,
            tokenizer=self.tokenizer,
            max_context_tokens=effective_max_ctx,
            compact_headers=bool(self.config.generation.compact_context_headers),
        )
        # Redact PII/credentials from packed context BEFORE any external gate/LLM/verifier call.
        ctx_text = redact_sensitive_text(ctx_text)
        security_flags = [
            {"chunk_id": c.chunk_id, "evidence_id": c.evidence_id, **flag}
            for c in included
            for flag in scan_for_prompt_injection(c.page_content)
        ]
        ctx_ms = (time.perf_counter() - tc0) * 1000.0
        if trace_session is not None:
            trace_session.add_stage_span(
                stage="context_assembly",
                latency_ms=ctx_ms,
                status="warning" if security_flags else "ok",
                security_flags=security_flags,
                attributes={
                    "included_chunks_count": len(included),
                    "supplied_chunk_ids": [c.chunk_id for c in included],
                    "packed_context_sha256": hashlib.sha256(ctx_text.encode()).hexdigest(),
                    "context_tokens_used": ctx_tokens,
                    "max_context_tokens": effective_max_ctx,
                },
            )

        gate_p: float | None = None
        gate_tau: float | None = None
        gate_decision: str | None = None
        if v3_gated and included:
            from techassist.rag.v2_retrieval import (
                V3_DECISION_MODEL,
                V3_GATE_TAU,
                evaluate_sufficiency_gate_gemini,
            )

            gate_tau = V3_GATE_TAU
            tg0 = time.perf_counter()
            gate_p, gate_cached = evaluate_sufficiency_gate_gemini(
                query, ctx_text, decision_client=self._get_decision_client()
            )
            gate_ms = (time.perf_counter() - tg0) * 1000.0
            gate_decision = "sufficient" if gate_p >= gate_tau else "insufficient"
            if trace_session is not None:
                trace_session.add_stage_span(
                    stage="sufficiency_gate",
                    latency_ms=gate_ms,
                    status="ok",
                    from_cache=gate_cached,
                    attributes={
                        "gate_model": V3_DECISION_MODEL,
                        "gate_p_sufficient": gate_p,
                        "gate_tau": gate_tau,
                        "gate_decision": gate_decision,
                    },
                )

        return {
            "question": query,
            "start_perf": float(payload["start_perf"]),
            "trace_session": trace_session,
            "retrieved_chunks": chunks,
            "candidate_chunk_ids": [c.chunk_id for c in candidates],
            "included_chunks": included,
            "context": ctx_text,
            "context_tokens_used": ctx_tokens,
            "retrieval_latency_ms": round(retrieval_ms, 2),
            "security_flags": security_flags,
            "prompt_variant": payload.get("prompt_variant"),
            "v3_gated": v3_gated,
            "v4_verify": bool(payload.get("v4_verify")),
            "pipeline_id_override": payload.get("pipeline_id_override"),
            "collection_name_override": collection_name_override,
            "gate_p_sufficient": gate_p,
            "gate_tau": gate_tau,
            "gate_decision": gate_decision,
        }

    def _stage_prompt_and_generate(self, state: dict[str, Any]) -> RAGAnswer:
        trace_session = state.get("trace_session")
        pv = state.get("prompt_variant") or self.prompt_variant
        if pv not in PROMPT_VARIANTS:
            raise ValueError(
                f"Unknown prompt variant '{pv}'. Expected one of {sorted(PROMPT_VARIANTS)}."
            )
        pv_version = PROMPT_VARIANTS[pv]["prompt_version"]
        pv_sha = compute_prompt_variant_sha256(pv)
        pv_prompt = self.prompt if pv == self.prompt_variant else build_prompt_variant(pv)
        effective_pid = state.get("pipeline_id_override") or self.config.pipeline_id
        gate_meta: dict[str, Any] = {}
        if state.get("gate_p_sufficient") is not None:
            gate_meta = {
                "gate_p_sufficient": state["gate_p_sufficient"],
                "gate_tau": state["gate_tau"],
                "gate_decision": state["gate_decision"],
            }
        if not state["included_chunks"] or state.get("gate_decision") == "insufficient":
            is_gate_stop = bool(state["included_chunks"]) and state.get("gate_decision") == "insufficient"
            answer_text = (
                "INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information "
                "to answer this question for the exact product, component, version, or error/stack trace asked."
                if is_gate_stop
                else (
                    "INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information "
                    "to answer this question. No source excerpts were retrieved or fit within the "
                    "context budget."
                )
            )
            finish_reason = "insufficient_evidence_gate" if is_gate_stop else "no_evidence"
            skip_reason = "sufficiency_gate_below_tau" if is_gate_stop else "no_supplied_evidence"
            llm_record_dict = {
                "gateway_name": self.llm_pin.gateway_name,
                "base_url": self.llm_pin.base_url,
                "provider_name": self.llm_pin.provider_name,
                "requested_model": self.llm_pin.model_id,
                "response_model": None,
                "model_pin_verified": True,
                "temperature": self.llm_pin.temperature,
                "max_tokens": self.llm_pin.max_tokens,
                "prompt_tokens": 0,
                "completion_tokens": 0,
                "total_tokens": 0,
                "finish_reason": finish_reason,
                "completion_status": "complete",
                "rate_limit_hits": 0,
                "rate_limit_wait_s": 0.0,
                "cost_usd": 0.0,
                "skipped_llm_call": True,
                **gate_meta,
            }
            trace_id: str | None = None
            if trace_session is not None:
                trace_session.add_stage_span(
                    stage="generation",
                    latency_ms=0.0,
                    status="ok",
                    model_identity={
                        "gateway_name": self.llm_pin.gateway_name,
                        "base_url": self.llm_pin.base_url,
                        "provider_name": self.llm_pin.provider_name,
                        "requested_model": self.llm_pin.model_id,
                        "response_model": None,
                        "temperature": self.llm_pin.temperature,
                        "max_tokens": self.llm_pin.max_tokens,
                    },
                    completion_status="complete",
                    finish_reason=finish_reason,
                    token_usage={"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0},
                    cost_usd=0.0,
                    attributes={
                        "prompt_version": pv_version,
                        "prompt_sha256": pv_sha,
                        "skipped_llm_call": True,
                        "reason": skip_reason,
                        **gate_meta,
                    },
                )
                trace_session.add_stage_span(
                    stage="citation_validation",
                    latency_ms=0.0,
                    status="ok",
                    attributes={
                        "valid_citation_count": 0,
                        "invalid_citation_refs": [],
                        "abstained": True,
                        "cited_evidence_ids": [],
                    },
                )
                trace_id = trace_session.finish().trace_id
            total_ms = (time.perf_counter() - state["start_perf"]) * 1000.0
            return RAGAnswer(
                query=state["question"],
                answer=answer_text,
                abstained=True,
                pipeline_id=effective_pid,
                config_sha256=self.cfg_sha,
                dataset_version=self.config.dataset_version,
                prompt_version=pv_version,
                prompt_sha256=pv_sha,
                collection_name=state.get("collection_name_override") or self.collection_name,
                retrieval_mode=self.config.retrieval.mode,
                model_id=self.llm_pin.model_id,
                response_model=None,
                context_tokens_used=state["context_tokens_used"],
                packed_context=state["context"],
                packed_context_sha256=hashlib.sha256(state["context"].encode()).hexdigest(),
                retrieved_chunks=state["retrieved_chunks"],
                candidate_chunk_ids=state["candidate_chunk_ids"],
                supplied_chunks=state["included_chunks"] if is_gate_stop else [],
                citations=[],
                retrieval_latency_ms=state["retrieval_latency_ms"],
                llm_call_record=llm_record_dict,
                total_latency_ms=round(total_ms, 2),
                trace_id=trace_id,
                invalid_citation_refs=[],
                security_flags=state["security_flags"],
            )

        messages = pv_prompt.format_messages(
            question=state["question"],
            context=state["context"],
        )
        callbacks = trace_session.get_langchain_callbacks() if trace_session is not None else []
        model = self._get_chat_model()

        tg0 = time.perf_counter()
        sig = inspect.signature(model.invoke)
        if callbacks and "callbacks" in sig.parameters:
            ai_msg, record = model.invoke(messages, callbacks=callbacks)
        else:
            ai_msg, record = model.invoke(messages)
        gen_ms = (time.perf_counter() - tg0) * 1000.0

        raw_content = getattr(ai_msg, "content", ai_msg)
        answer_text = raw_content if isinstance(raw_content, str) else str(raw_content)
        # Redact PII/credentials in generated response BEFORE verifier/return/cache.
        from techassist.observability.privacy import redact_sensitive_text

        answer_text = redact_sensitive_text(answer_text)

        if trace_session is not None:
            trace_session.add_stage_span(
                stage="generation",
                latency_ms=gen_ms,
                status="warning" if getattr(record, "completion_status", "complete") != "complete" else "ok",
                model_identity={
                    "gateway_name": record.gateway_name,
                    "base_url": record.base_url,
                    "provider_name": record.provider_name,
                    "requested_model": record.requested_model,
                    "response_model": record.response_model,
                    "temperature": record.temperature,
                    "max_tokens": record.max_tokens,
                },
                completion_status=getattr(record, "completion_status", "complete"),
                finish_reason=getattr(record, "finish_reason", None),
                token_usage={
                    "prompt_tokens": record.prompt_tokens,
                    "completion_tokens": record.completion_tokens,
                    "total_tokens": record.total_tokens,
                    "reasoning_tokens": getattr(record, "reasoning_tokens", None),
                },
                cost_usd=record.cost_usd,
                attributes={"prompt_version": pv_version, "prompt_sha256": pv_sha, **gate_meta},
            )

        tcv0 = time.perf_counter()
        citations, invalid_refs, abstained = extract_citations_detailed(
            answer_text, state["included_chunks"]
        )
        completion_status = str(getattr(record, "completion_status", "complete"))
        if completion_status in {"empty", "error"} or not answer_text.strip():
            raise EmptyGenerationError("Generator returned an empty or error completion")
        if not state["included_chunks"] and not abstained:
            raise UngroundedGenerationError("Generator answered without supplied evidence")
        cv_ms = (time.perf_counter() - tcv0) * 1000.0
        verifier_meta: dict[str, Any] = {}
        finish_reason_override: str | None = None
        if state.get("v4_verify") and state["included_chunks"] and not abstained:
            from techassist.rag.v4_retrieval import (
                POST_GEN_VERIFIER_TAU,
                verify_generated_answer_gemini,
            )

            tv0 = time.perf_counter()
            max4, v_probs, v_cached = verify_generated_answer_gemini(
                state["question"],
                state["context"],
                answer_text,
                decision_client=self._get_decision_client(),
            )
            v_ms = (time.perf_counter() - tv0) * 1000.0
            verifier_flagged = max4 >= POST_GEN_VERIFIER_TAU
            verifier_meta = {
                "verifier_max4": max4,
                "verifier_tau": POST_GEN_VERIFIER_TAU,
                "verifier_flagged": verifier_flagged,
                "verifier_probs": v_probs,
            }
            if trace_session is not None:
                trace_session.add_stage_span(
                    stage="post_gen_verifier",
                    latency_ms=v_ms,
                    status="warning" if verifier_flagged else "ok",
                    from_cache=v_cached,
                    attributes=verifier_meta,
                )
            if verifier_flagged:
                answer_text = (
                    "INSUFFICIENT_EVIDENCE: The provided sources do not contain enough information "
                    "to answer this question reliably based on verified applicability."
                )
                citations = []
                invalid_refs = []
                abstained = True
                finish_reason_override = "insufficient_evidence_verifier"
        trace_id: str | None = None
        if trace_session is not None:
            trace_session.add_stage_span(
                stage="citation_validation",
                latency_ms=cv_ms,
                status="warning" if invalid_refs else "ok",
                attributes={
                    "valid_citation_count": len(citations),
                    "invalid_citation_refs": invalid_refs,
                    "abstained": abstained,
                    "cited_evidence_ids": [c.evidence_id for c in citations],
                },
            )
            trace_record = trace_session.finish()
            trace_id = trace_record.trace_id

        total_ms = (time.perf_counter() - state["start_perf"]) * 1000.0
        rec_dump = {**record.model_dump(), **gate_meta, **verifier_meta}
        if finish_reason_override is not None:
            rec_dump["finish_reason"] = finish_reason_override
        return RAGAnswer(
            query=state["question"],
            answer=answer_text,
            abstained=abstained,
            pipeline_id=effective_pid,
            config_sha256=self.cfg_sha,
            dataset_version=self.config.dataset_version,
            prompt_version=pv_version,
            prompt_sha256=pv_sha,
            collection_name=state.get("collection_name_override") or self.collection_name,
            retrieval_mode=self.config.retrieval.mode,
            model_id=record.requested_model,
            response_model=record.response_model,
            context_tokens_used=state["context_tokens_used"],
            packed_context=state["context"],
            packed_context_sha256=hashlib.sha256(state["context"].encode()).hexdigest(),
            retrieved_chunks=state["retrieved_chunks"],
            candidate_chunk_ids=state["candidate_chunk_ids"],
            supplied_chunks=state["included_chunks"],
            citations=citations,
            retrieval_latency_ms=state["retrieval_latency_ms"],
            llm_call_record=rec_dump,
            total_latency_ms=round(total_ms, 2),
            trace_id=trace_id,
            invalid_citation_refs=invalid_refs,
            security_flags=state["security_flags"],
        )

    def answer(
        self,
        question: str,
        *,
        top_k: int | None = None,
        split: str | None = None,
        prompt_variant: str | None = None,
        v3_gated: bool = False,
        pipeline_id_override: str | None = None,
        v4_retriever: Any | None = None,
        v4_corpus_id: str | None = None,
        v4_verify: bool = False,
    ) -> RAGAnswer:
        """Execute end-to-end LCEL retrieve -> assemble context -> optional gate -> generate cited answer."""
        trace_pid = pipeline_id_override or self.config.pipeline_id
        trace_session = (
            self.observability.start_trace(
                trace_name=f"rag_{trace_pid}",
                pipeline_id=trace_pid,
                config_sha256=self.cfg_sha,
                dataset_version=self.config.dataset_version,
                split=split,
                query_preview=question,
            )
            if self.observability is not None
            else None
        )
        try:
            return self._lcel_chain.invoke(
                {
                    "question": question,
                    "top_k": top_k or self.config.retrieval.top_k,
                    "start_perf": time.perf_counter(),
                    "trace_session": trace_session,
                    "prompt_variant": prompt_variant,
                    "v3_gated": v3_gated,
                    "pipeline_id_override": pipeline_id_override,
                    "v4_retriever": v4_retriever,
                    "v4_corpus_id": v4_corpus_id,
                    "v4_verify": v4_verify,
                }
            )
        except Exception as exc:
            if trace_session is not None:
                stages = [span.stage for span in trace_session.spans]
                err_stage = (
                    "generation"
                    if "sufficiency_gate" in stages or (not v3_gated and "context_assembly" in stages)
                    else "sufficiency_gate"
                    if "context_assembly" in stages
                    else "retrieval"
                    if not stages
                    else "context_assembly"
                )
                trace_session.add_stage_span(
                    stage=err_stage,
                    latency_ms=0.0,
                    status="error",
                    completion_status="error",
                    error=type(exc).__name__,
                )
                trace_session.finish()
            raise
