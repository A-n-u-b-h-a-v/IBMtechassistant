"""Bounded RAG execution service bridging FastAPI QA endpoints to frozen V0/V1 pipelines."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import httpx
import yaml
from qdrant_client import QdrantClient
from qdrant_client.http.exceptions import ResponseHandlingException, UnexpectedResponse

from techassist.api.schemas import (
    AllowedCorpusId,
    AllowedSuiteId,
    AskRequest,
    AskResponse,
    CitationItem,
    CorporaResponse,
    CorpusDescriptor,
    EvidenceItem,
    ModelIdentityMetadata,
    PipelineId,
)
from techassist.observability.tracer import RAGObservabilityManager
from techassist.rag.models import RAGAnswer
from techassist.rag.pipeline import (
    ConfigurableRAGPipeline,
    EmptyGenerationError,
    UngroundedGenerationError,
)

SUITE_TO_CORPUS: dict[AllowedSuiteId, AllowedCorpusId] = {
    "watsonx_docs_qa_v1.1": "ibm_watsonx_docs_qa_corpus",
    "techqa_rag_eval_v1.1": "nvidia_techqa_rag_eval_corpus",
    "redbooks_eval_v1": "ibm_redbooks_pdfs",
}

CORPUS_CATALOG: list[CorpusDescriptor] = [
    CorpusDescriptor(
        corpus_id="ibm_watsonx_docs_qa_corpus",
        suite_id="watsonx_docs_qa_v1.1",
        dataset_id="ibm_watsonx_docs_qa",
    ),
    CorpusDescriptor(
        corpus_id="nvidia_techqa_rag_eval_corpus",
        suite_id="techqa_rag_eval_v1.1",
        dataset_id="nvidia_techqa_rag_eval",
    ),
    CorpusDescriptor(
        corpus_id="ibm_redbooks_pdfs",
        suite_id="redbooks_eval_v1",
        dataset_id="ibm_redbooks_pdfs",
    ),
]

PIPELINE_CONFIG_PATHS: dict[PipelineId, str] = {
    "v0_naive": "configs/v0_naive.yaml",
    "v1_baseline": "configs/v1_baseline.yaml",
    "v1_2_fixed": "configs/v1.2_fixed.yaml",
    "v2_doc2": "configs/v2_doc2.yaml",
}

COLLECTION_REGISTRY_PATH = "configs/collections.v1.1.yaml"
BENCHMARK_SPLITS = frozenset({"dev", "validation"})


@dataclass(frozen=True)
class TrustedCollectionEntry:
    """Authoritative v1.1 mapping from (pipeline_id, corpus_id) to frozen Qdrant collection."""

    pipeline_id: str
    corpus_id: str
    collection_name: str
    config_path: str
    config_sha256: str
    dataset_version: str
    ingestion_profile: str
    retrieval_mode: str
    top_k: int
    expected_points: int
    suite_id: str
    benchmark_status: str


def load_collection_registry(
    repo_root: Path,
    registry_rel_path: str = COLLECTION_REGISTRY_PATH,
) -> dict[tuple[str, str], TrustedCollectionEntry]:
    """Load the frozen v1.1 trusted collection-to-corpus registry mapping."""
    reg_path = repo_root / registry_rel_path
    if not reg_path.is_file():
        reg_path = Path(registry_rel_path)
    raw = yaml.safe_load(reg_path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict) or not isinstance(raw.get("collections"), dict):
        raise TypeError(f"Invalid collection registry structure in {reg_path}")

    entries: dict[tuple[str, str], TrustedCollectionEntry] = {}
    for pid, corpora in raw["collections"].items():
        if not isinstance(corpora, dict):
            continue
        for cid, meta in corpora.items():
            if not isinstance(meta, dict):
                continue
            entries[(str(pid), str(cid))] = TrustedCollectionEntry(
                pipeline_id=str(pid),
                corpus_id=str(cid),
                collection_name=str(meta["collection_name"]),
                config_path=str(meta["config_path"]),
                config_sha256=str(meta["config_sha256"]),
                dataset_version=str(meta["dataset_version"]),
                ingestion_profile=str(meta["ingestion_profile"]),
                retrieval_mode=str(meta["retrieval_mode"]),
                top_k=int(meta["top_k"]),
                expected_points=int(meta["expected_points"]),
                suite_id=str(meta["suite_id"]),
                benchmark_status=str(meta["benchmark_status"]),
            )
    return entries


class CorpusIsolationViolationError(ValueError):
    """Raised when suite_id, collection_name, or registry lookup violates corpus isolation."""


class BenchmarkOverrideForbiddenError(ValueError):
    """Raised when benchmark split requests attempt to override top_k or canonical collection."""


class HeldOutProtectionError(PermissionError):
    """Raised whenever a request targets locked held-out benchmark artifacts."""


class CollectionUnavailableError(RuntimeError):
    """Raised when Qdrant is unreachable or the target collection has not been indexed yet."""

    def __init__(self, error_code: str, message: str) -> None:
        super().__init__(message)
        self.error_code = error_code


def _excerpt_preview(text: str, limit: int = 400) -> str:
    compact = " ".join(text.split())
    if len(compact) <= limit:
        return compact
    return compact[: limit - 3] + "..."


class RAGService:
    """Service layer managing frozen V0/V1 pipelines, isolation checks, and observability."""

    def __init__(
        self,
        *,
        repo_root: Path | None = None,
        qdrant_client: QdrantClient | None = None,
        chat_model: Any | None = None,
        observability: RAGObservabilityManager | None = None,
        pipeline_factory: Callable[..., ConfigurableRAGPipeline] | None = None,
        allowed_ephemeral_collections: dict[tuple[str, str], set[str]] | None = None,
        decision_client: Any | None = None,
        v4_retriever: Any | None = None,
    ) -> None:
        self.repo_root = (repo_root or Path.cwd()).resolve()
        self._qdrant_client = qdrant_client
        self._chat_model = chat_model
        self._observability = observability
        self._pipeline_factory = pipeline_factory
        self._decision_client = decision_client
        self._v4_retriever = v4_retriever
        self._pipelines: dict[tuple[str, str, str | None], ConfigurableRAGPipeline] = {}
        self._collection_registry = load_collection_registry(self.repo_root)
        if (self.repo_root / "configs/collections.v1.2.yaml").is_file():
            self._collection_registry.update(load_collection_registry(self.repo_root, "configs/collections.v1.2.yaml"))
        if (self.repo_root / "configs/collections.phase9a.yaml").is_file():
            self._collection_registry.update(load_collection_registry(
                self.repo_root, "configs/collections.phase9a.yaml"
            ))
        self._allowed_ephemeral_collections: dict[tuple[str, str], set[str]] = {
            k: set(v) for k, v in (allowed_ephemeral_collections or {}).items()
        }

    def _get_observability(self) -> RAGObservabilityManager | None:
        if self._observability is None:
            obs_cfg = self.repo_root / "configs" / "observability.v1.yaml"
            if obs_cfg.is_file():
                self._observability = RAGObservabilityManager.from_yaml(
                    obs_cfg, repo_root=self.repo_root
                )
        return self._observability

    def list_corpora(self) -> CorporaResponse:
        """List isolated knowledge corpora and held-out lock status."""
        return CorporaResponse(dataset_version="v1.1", corpora=CORPUS_CATALOG)

    def _get_v4_retriever(self, pipeline: ConfigurableRAGPipeline) -> Any:
        if self._v4_retriever is None:
            from techassist.indexing.embeddings import SQLiteEmbeddingCache
            from techassist.rag.v4_retrieval import (
                V4LargeUnifiedRetriever,
                VoyageLargeQueryEmbedder,
            )

            cache = SQLiteEmbeddingCache(self.repo_root / ".cache" / "embeddings" / "embeddings_cache.sqlite")
            embedder = VoyageLargeQueryEmbedder(cache=cache, repo_root=self.repo_root)
            self._v4_retriever = V4LargeUnifiedRetriever(
                qdrant_client=pipeline.indexer.client,
                embedder=embedder,
                config_sha256=pipeline.cfg_sha,
            )
        return self._v4_retriever

    def cache_identity(self, req: AskRequest) -> dict[str, str]:
        """Resolve exact config/prompt/collection/dataset identity without calling Qdrant or LLMs."""
        from techassist.rag.prompts import compute_prompt_variant_sha256

        trusted = self._lookup_trusted_entry(req.pipeline_id, req.corpus_id)
        if req.pipeline_id == "v4_large":
            from techassist.rag.v4_retrieval import V4LargeUnifiedRetriever

            collection_label = V4LargeUnifiedRetriever.collection_label_for(req.corpus_id)
        else:
            collection_label = req.collection_name or trusted.collection_name
        return {
            "config_sha256": trusted.config_sha256,
            "prompt_sha256": compute_prompt_variant_sha256(req.prompt_variant),
            "collection_name": collection_label,
            "dataset_version": trusted.dataset_version,
        }

    def enforce_zero_paid_policy(self, *, max_daily_cost_usd: float) -> None:
        """Preventively verify the pinned LLM gateway obeys zero-paid-inference policy before HTTP I/O."""
        from techassist.api.guardrails import assert_zero_paid_endpoint
        from techassist.rag.pipeline import load_llm_pin_config

        if max_daily_cost_usd > 0.0:
            return
        pin_path = self.repo_root / "configs" / "llm_pin.yaml"
        if not pin_path.is_file():
            pin_path = Path("configs/llm_pin.yaml")
        pin = load_llm_pin_config(pin_path)
        assert_zero_paid_endpoint(
            base_url=pin.base_url,
            cost_tier=pin.cost_tier,
            max_daily_cost_usd=max_daily_cost_usd,
        )

    def _lookup_trusted_entry(
        self, pipeline_id: str, corpus_id: str
    ) -> TrustedCollectionEntry:
        # v3_gated and v4_large share the frozen v2_doc2 config anchor (no frozen config mutation).
        registry_pid = "v2_doc2" if pipeline_id in ("v3_gated", "v4_large") else pipeline_id
        registry_cid = "nvidia_techqa_rag_eval_corpus" if (pipeline_id == "v4_large" and corpus_id == "all") else corpus_id
        entry = self._collection_registry.get((registry_pid, registry_cid))
        if entry is None:
            raise CorpusIsolationViolationError(
                f"No trusted collection mapping registered for pipeline='{pipeline_id}', "
                f"corpus='{corpus_id}'."
            )
        return entry

    def validate_request_isolation(self, req: AskRequest) -> str:
        """Enforce held-out lock, corpus isolation, trusted collection mapping, and benchmark override guards."""
        if "held_out" in req.split.lower() or (
            req.collection_name and "held_out" in req.collection_name.lower()
        ):
            raise HeldOutProtectionError(
                "Held-out splits and held-out references are strictly locked until TASK-FINAL-01."
            )

        if req.corpus_id == "all":
            if req.pipeline_id != "v4_large":
                raise CorpusIsolationViolationError(
                    "Unified retrieval (corpus_id='all') is only enabled with pipeline_id='v4_large'."
                )
            if req.suite_id is not None:
                raise CorpusIsolationViolationError(
                    f"Corpus isolation violated: suite '{req.suite_id}' cannot run against corpus_id='all'."
                )
            if req.split in BENCHMARK_SPLITS:
                raise BenchmarkOverrideForbiddenError(
                    f"Unified retrieval (corpus_id='all') is forbidden on frozen benchmark split '{req.split}'."
                )

        if req.suite_id is not None:
            expected_corpus = SUITE_TO_CORPUS[req.suite_id]
            if req.corpus_id != expected_corpus:
                raise CorpusIsolationViolationError(
                    f"Corpus isolation violated: suite '{req.suite_id}' requires isolated corpus "
                    f"'{expected_corpus}', got '{req.corpus_id}'."
                )

        trusted = self._lookup_trusted_entry(req.pipeline_id, req.corpus_id)
        if req.pipeline_id == "v4_large":
            from techassist.rag.v4_retrieval import V4LargeUnifiedRetriever

            v4_label = V4LargeUnifiedRetriever.collection_label_for(req.corpus_id)
            if req.split in BENCHMARK_SPLITS and req.top_k is not None:
                raise BenchmarkOverrideForbiddenError(
                    f"Request-level top_k override ({req.top_k}) is forbidden on frozen "
                    f"benchmark split '{req.split}'."
                )
            if req.collection_name is not None and req.collection_name != v4_label:
                raise CorpusIsolationViolationError(
                    f"Untrusted collection '{req.collection_name}' rejected for v4_large corpus='{req.corpus_id}'."
                )
            return v4_label

        if req.split in BENCHMARK_SPLITS:
            if req.top_k is not None:
                raise BenchmarkOverrideForbiddenError(
                    f"Request-level top_k override ({req.top_k}) is forbidden on frozen "
                    f"benchmark split '{req.split}'."
                )
            if req.collection_name is not None and req.collection_name != trusted.collection_name:
                raise BenchmarkOverrideForbiddenError(
                    f"Request-level collection override '{req.collection_name}' is forbidden on "
                    f"frozen benchmark split '{req.split}'; trusted canonical collection is "
                    f"'{trusted.collection_name}'."
                )

        if req.collection_name is not None:
            if req.collection_name == trusted.collection_name:
                return trusted.collection_name
            ephemeral_allowed = self._allowed_ephemeral_collections.get(
                (req.pipeline_id, req.corpus_id), set()
            )
            if req.split == "interactive" and req.collection_name in ephemeral_allowed:
                return req.collection_name
            raise CorpusIsolationViolationError(
                f"Untrusted or mismatched collection '{req.collection_name}' rejected for "
                f"pipeline='{req.pipeline_id}', corpus='{req.corpus_id}'; expected trusted "
                f"collection '{trusted.collection_name}'."
            )

        return trusted.collection_name

    def get_pipeline(self, req: AskRequest) -> ConfigurableRAGPipeline:
        """Return cached frozen V0 or V1 ConfigurableRAGPipeline verified against the trusted registry."""
        trusted = self._lookup_trusted_entry(req.pipeline_id, req.corpus_id)
        eff_corpus_id = trusted.corpus_id
        target_collection = (
            trusted.collection_name
            if req.pipeline_id == "v4_large"
            else (req.collection_name or trusted.collection_name)
        )
        key = (trusted.pipeline_id, eff_corpus_id, target_collection)
        if key not in self._pipelines:
            cfg_rel = trusted.config_path
            obs = self._get_observability()
            if self._pipeline_factory is not None:
                pipe = self._pipeline_factory(
                    cfg_rel,
                    corpus_id=eff_corpus_id,
                    collection_name=target_collection,
                    qdrant_client=self._qdrant_client,
                    chat_model=self._chat_model,
                    observability=obs,
                    repo_root=self.repo_root,
                )
            else:
                pipe = ConfigurableRAGPipeline.from_yaml(
                    cfg_rel,
                    corpus_id=eff_corpus_id,
                    collection_name=target_collection,
                    qdrant_client=self._qdrant_client,
                    chat_model=self._chat_model,
                    observability=obs,
                    repo_root=self.repo_root,
                    decision_client=self._decision_client,
                )
            if pipe.cfg_sha != trusted.config_sha256:
                raise CorpusIsolationViolationError(
                    f"Pipeline config hash mismatch for '{req.pipeline_id}': "
                    f"{pipe.cfg_sha} != {trusted.config_sha256}"
                )
            if req.collection_name is None and pipe.collection_name != trusted.collection_name:
                raise CorpusIsolationViolationError(
                    f"Resolved collection '{pipe.collection_name}' mismatches trusted registry "
                    f"'{trusted.collection_name}'."
                )
            self._pipelines[key] = pipe
        return self._pipelines[key]

    def _record_pre_pipeline_failure_trace(
        self,
        req: AskRequest,
        *,
        stage: str,
        error_code: str,
        config_sha256: str = "",
        dataset_version: str = "v1.1",
    ) -> None:
        """Emit a fault-isolated failure trace for errors raised before pipeline.answer()."""
        obs = self._get_observability()
        if obs is None:
            return
        try:
            session = obs.start_trace(
                trace_name=f"rag_{req.pipeline_id}",
                pipeline_id=req.pipeline_id,
                config_sha256=config_sha256,
                dataset_version=dataset_version,
                split=req.split,
                query_preview=req.question,
            )
            session.add_stage_span(
                stage=stage,
                latency_ms=0.0,
                status="error",
                completion_status="error",
                error=error_code,
            )
            session.finish()
        except Exception:  # noqa: BLE001
            # Observability must never mask the structured API error response.
            return

    def execute(self, req: AskRequest) -> tuple[ConfigurableRAGPipeline, RAGAnswer]:
        """Validate isolation and execute the shared answer path."""
        try:
            self.validate_request_isolation(req)
        except HeldOutProtectionError:
            self._record_pre_pipeline_failure_trace(req, stage="validation", error_code="held_out_locked")
            raise
        except CorpusIsolationViolationError:
            self._record_pre_pipeline_failure_trace(
                req, stage="validation", error_code="corpus_isolation_violation"
            )
            raise
        except BenchmarkOverrideForbiddenError:
            self._record_pre_pipeline_failure_trace(
                req, stage="validation", error_code="benchmark_override_forbidden"
            )
            raise

        try:
            pipeline = self.get_pipeline(req)
        except CorpusIsolationViolationError:
            self._record_pre_pipeline_failure_trace(
                req, stage="validation", error_code="corpus_isolation_violation"
            )
            raise

        target_cols: list[str]
        v4_ret: Any | None = None
        if req.pipeline_id == "v4_large":
            from techassist.rag.v4_retrieval import V4_LARGE_COLLECTIONS, V4LargeUnifiedRetriever

            v4_ret = self._get_v4_retriever(pipeline)
            target_cols = [V4_LARGE_COLLECTIONS[c] for c in V4LargeUnifiedRetriever.target_corpora(req.corpus_id)]
        else:
            target_cols = [pipeline.collection_name]

        for col_name in target_cols:
            try:
                exists = pipeline.indexer.client.collection_exists(col_name)
            except (
                ConnectionError,
                OSError,
                httpx.HTTPError,
                UnexpectedResponse,
                ResponseHandlingException,
            ) as exc:
                self._record_pre_pipeline_failure_trace(
                    req,
                    stage="retrieval",
                    error_code="qdrant_unavailable",
                    config_sha256=pipeline.cfg_sha,
                    dataset_version=pipeline.config.dataset_version,
                )
                raise CollectionUnavailableError(
                    "qdrant_unavailable",
                    f"Qdrant vector store is unreachable for collection '{col_name}': {type(exc).__name__}",
                ) from exc

            if not exists:
                self._record_pre_pipeline_failure_trace(
                    req,
                    stage="retrieval",
                    error_code="collection_not_found",
                    config_sha256=pipeline.cfg_sha,
                    dataset_version=pipeline.config.dataset_version,
                )
                raise CollectionUnavailableError(
                    "collection_not_found",
                    f"Qdrant collection '{col_name}' for corpus '{req.corpus_id}' does not exist yet.",
                )

        rag_ans: RAGAnswer = pipeline.answer(
            req.question,
            top_k=req.top_k,
            split=req.split,
            prompt_variant=req.prompt_variant,
            v3_gated=(req.pipeline_id == "v3_gated"),
            pipeline_id_override=req.pipeline_id,
            v4_retriever=v4_ret,
            v4_corpus_id=(req.corpus_id if req.pipeline_id == "v4_large" else None),
            v4_verify=(req.pipeline_id == "v4_large"),
        )
        llm_rec = rag_ans.llm_call_record
        comp_status = str(llm_rec.get("completion_status") or "complete")

        if comp_status in {"empty", "error"} or not rag_ans.answer.strip():
            raise EmptyGenerationError(
                f"Pinned model '{rag_ans.model_id}' returned completion_status={comp_status!r} with empty output."
            )
        if not rag_ans.supplied_chunks and not rag_ans.abstained:
            raise UngroundedGenerationError("Generator answered without supplied evidence")

        return pipeline, rag_ans

    def answer(self, req: AskRequest) -> AskResponse:
        pipeline, rag_ans = self.execute(req)
        llm_rec = rag_ans.llm_call_record
        comp_status = str(llm_rec.get("completion_status") or "complete")
        finish_reason = llm_rec.get("finish_reason")
        is_truncated = (comp_status == "truncated") or (
            isinstance(finish_reason, str) and finish_reason.lower() in {"length", "max_tokens"}
        )
        warnings: list[str] = []
        if is_truncated:
            warnings.append(
                f"Response truncated by completion token budget (finish_reason={finish_reason!r}, "
                f"max_tokens={llm_rec.get('max_tokens')}); answer_complete=False."
            )
        if rag_ans.invalid_citation_refs:
            warnings.append(
                f"Invalid out-of-range citation reference(s) detected: {rag_ans.invalid_citation_refs}"
            )
        if rag_ans.security_flags:
            warnings.append(
                f"Prompt-injection pattern indicator(s) scanned in retrieved excerpts ({len(rag_ans.security_flags)} flag(s))."
            )

        model_meta = ModelIdentityMetadata(
            gateway_name=str(llm_rec.get("gateway_name") or pipeline.llm_pin.gateway_name),
            provider_name=str(llm_rec.get("provider_name") or pipeline.llm_pin.provider_name),
            requested_model=rag_ans.model_id,
            response_model=rag_ans.response_model,
            model_pin_verified=bool(llm_rec.get("model_pin_verified", True)),
            temperature=float(llm_rec.get("temperature", pipeline.llm_pin.temperature)),
            max_tokens=int(llm_rec.get("max_tokens", pipeline.llm_pin.max_tokens)),
            prompt_tokens=llm_rec.get("prompt_tokens"),
            completion_tokens=llm_rec.get("completion_tokens"),
            reasoning_tokens=llm_rec.get("reasoning_tokens"),
            visible_answer_tokens=llm_rec.get("visible_answer_tokens"),
            finish_reason=finish_reason,
            completion_status="truncated" if is_truncated else "complete",
            rate_limit_hits=int(llm_rec.get("rate_limit_hits") or 0),
            rate_limit_wait_s=float(llm_rec.get("rate_limit_wait_s") or 0.0),
            cost_usd=float(llm_rec.get("cost_usd") or 0.0),
        )

        from techassist.observability.privacy import redact_sensitive_text

        def _redact_opt(value: str | None) -> str | None:
            return redact_sensitive_text(value) if value else value

        def _to_evidence_item(ch: Any) -> EvidenceItem:
            # Redact full passage text BEFORE truncating preview so secrets at boundary cannot half-leak.
            safe_content = redact_sensitive_text(ch.page_content)
            return EvidenceItem(
                rank=ch.rank,
                score=round(float(ch.score), 6),
                chunk_id=ch.chunk_id,
                doc_id=ch.doc_id,
                evidence_id=ch.evidence_id,
                corpus_id=ch.corpus_id,
                dataset_version=ch.dataset_version,
                source_format=ch.source_format,
                page=ch.page,
                source_pages=getattr(ch, "source_pages", []),
                section=_redact_opt(ch.section),
                passage_id=ch.passage_id,
                headings=[redact_sensitive_text(h) for h in ch.headings],
                retrieval_mode=ch.retrieval_mode,
                excerpt_preview=_excerpt_preview(safe_content),
            )

        evidence_items = [_to_evidence_item(ch) for ch in rag_ans.retrieved_chunks]
        supplied_source = rag_ans.supplied_chunks
        supplied_items = [_to_evidence_item(ch) for ch in supplied_source]

        citations = [
            CitationItem(
                source_ref=c.source_ref,
                rank=c.rank,
                score=round(float(c.score), 6),
                chunk_id=c.chunk_id,
                doc_id=c.doc_id,
                evidence_id=c.evidence_id,
                source_format=c.source_format,
                page=c.page,
                source_pages=getattr(c, "source_pages", []),
                section=_redact_opt(c.section),
                passage_id=c.passage_id,
            )
            for c in rag_ans.citations
        ]
        safe_security_flags = [
            {
                k: (redact_sensitive_text(v) if k == "matched_snippet" and isinstance(v, str) else v)
                for k, v in flag.items()
            }
            for flag in rag_ans.security_flags
        ]
        safe_warnings = [redact_sensitive_text(w) for w in warnings]

        return AskResponse(
            status="truncated" if is_truncated else "ok",
            answer_complete=not is_truncated,
            completion_status="truncated" if is_truncated else "complete",
            finish_reason=finish_reason,
            query=redact_sensitive_text(rag_ans.query),
            answer=redact_sensitive_text(rag_ans.answer),
            abstained=rag_ans.abstained,
            pipeline_id=req.pipeline_id,
            config_version=pipeline.config.config_version,
            config_sha256=rag_ans.config_sha256,
            dataset_version=rag_ans.dataset_version,
            corpus_id=req.corpus_id,
            collection_name=rag_ans.collection_name,
            retrieval_mode=rag_ans.retrieval_mode,
            prompt_version=rag_ans.prompt_version,
            prompt_sha256=rag_ans.prompt_sha256,
            context_tokens_used=rag_ans.context_tokens_used,
            packed_context_sha256=getattr(rag_ans, "packed_context_sha256", None),
            citations=citations,
            invalid_citation_refs=rag_ans.invalid_citation_refs,
            retrieved_evidence=evidence_items,
            supplied_evidence=supplied_items,
            candidate_chunk_ids=getattr(rag_ans, "candidate_chunk_ids", []),
            retrieved_count=len(evidence_items),
            supplied_count=len(supplied_items),
            model_identity=model_meta,
            trace_id=rag_ans.trace_id,
            retrieval_latency_ms=rag_ans.retrieval_latency_ms,
            total_latency_ms=rag_ans.total_latency_ms,
            security_flags=safe_security_flags,
            warnings=safe_warnings,
        )
