"""Configurable Qdrant vector store indexing and dense / hybrid RRF retrieval."""

from __future__ import annotations

import hashlib
import json
import os
import resource
import time
import uuid
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from langchain_core.documents import Document
from langchain_qdrant import QdrantVectorStore, RetrievalMode
from qdrant_client import QdrantClient, models

from techassist.chunking.tokenizer import EmbeddingTokenizer
from techassist.indexing.embeddings import (
    CachedBM25SparseEmbeddings,
    CachedFastEmbedEmbeddings,
    SQLiteEmbeddingCache,
)
from techassist.rag.models import BaselinePipelineConfig, RetrievedChunk
from techassist.rag.prompts import config_sha256


def _utc_now() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def _peak_rss_mib() -> float:
    return round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 2)


def build_collection_name(
    *,
    config: BaselinePipelineConfig,
    corpus_id: str,
    cfg_sha: str | None = None,
) -> str:
    """Construct an isolated, versioned Qdrant collection name per pipeline/corpus/config."""
    fp = (cfg_sha or config_sha256(config.model_dump()))[:8]
    safe_ver = config.dataset_version.replace(".", "_")
    return f"{config.qdrant.collection_prefix}__{corpus_id}__{safe_ver}__{fp}"


def deterministic_point_id(collection_name: str, chunk: Document) -> str:
    """Compute stable UUIDv5 point ID for idempotent Qdrant upserts."""
    chunk_id = str(chunk.metadata.get("chunk_id") or "")
    text_sha = str(chunk.metadata.get("chunk_text_sha256") or hashlib.sha256(chunk.page_content.encode("utf-8")).hexdigest())
    return str(uuid.uuid5(uuid.NAMESPACE_URL, f"{collection_name}::{chunk_id}::{text_sha}"))


class QdrantIndexer:
    """Manages resumable batched Qdrant indexing and V0/V1 retrieval."""

    def __init__(
        self,
        config: BaselinePipelineConfig,
        *,
        client: QdrantClient | None = None,
        embedding_cache: SQLiteEmbeddingCache | None = None,
        tokenizer: EmbeddingTokenizer | None = None,
        repo_root: Path | None = None,
    ) -> None:
        self.config = config
        self.repo_root = (repo_root or Path.cwd()).resolve()
        self.cfg_sha = config_sha256(config.model_dump())
        self.client = client or QdrantClient(
            url=config.qdrant.url, timeout=30.0, check_compatibility=False
        )
        self.tokenizer = tokenizer or EmbeddingTokenizer(
            model_name=config.embedding.model_name,
            max_input_tokens=config.embedding.max_input_tokens,
        )
        cache_dir = Path(config.embedding.cache_dir)
        if not cache_dir.is_absolute():
            cache_dir = self.repo_root / cache_dir
        self.embedding_cache = embedding_cache or SQLiteEmbeddingCache(
            cache_dir / "embeddings_cache.sqlite"
        )
        self.dense_embeddings = CachedFastEmbedEmbeddings(
            model_name=config.embedding.model_name,
            expected_dimension=config.embedding.dimension,
            max_input_tokens=config.embedding.max_input_tokens,
            cache=self.embedding_cache,
            tokenizer=self.tokenizer,
        )
        self.sparse_embeddings: CachedBM25SparseEmbeddings | None = None
        if config.retrieval.sparse_enabled:
            self.sparse_embeddings = CachedBM25SparseEmbeddings(
                model_name=config.retrieval.sparse_model_name or "Qdrant/bm25",
                cache=self.embedding_cache,
            )

    def _checkpoint_path(self, collection_name: str) -> Path:
        root = Path(self.config.qdrant.checkpoint_root)
        base = root if root.is_absolute() else (self.repo_root / root)
        return base / collection_name / "checkpoint.json"

    def _load_checkpoint(self, path: Path, collection_name: str) -> dict[str, Any]:
        if path.is_file():
            data = json.loads(path.read_text(encoding="utf-8"))
            if (
                data.get("config_sha256") == self.cfg_sha
                and data.get("collection_name") == collection_name
            ):
                return data
        return {
            "collection_name": collection_name,
            "pipeline_id": self.config.pipeline_id,
            "config_sha256": self.cfg_sha,
            "dataset_version": self.config.dataset_version,
            "created_at": _utc_now(),
            "updated_at": _utc_now(),
            "completed_batches": {},
        }

    @staticmethod
    def _save_checkpoint(path: Path, data: dict[str, Any]) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
        os.replace(tmp, path)

    def ensure_collection(self, collection_name: str) -> None:
        """Create Qdrant collection with dense (V0) or dense+sparse IDF (V1) config if absent."""
        if self.client.collection_exists(collection_name):
            return
        vectors_config = {
            self.config.retrieval.dense_vector_name: models.VectorParams(
                size=self.config.embedding.dimension,
                distance=models.Distance.COSINE,
            )
        }
        sparse_config: dict[str, models.SparseVectorParams] | None = None
        if self.config.retrieval.sparse_enabled:
            sp_name = self.config.retrieval.sparse_vector_name or "sparse"
            sparse_config = {
                sp_name: models.SparseVectorParams(modifier=models.Modifier.IDF)
            }
        self.client.create_collection(
            collection_name=collection_name,
            vectors_config=vectors_config,
            sparse_vectors_config=sparse_config,
        )

    def vector_store(self, collection_name: str) -> QdrantVectorStore:
        """Build LangChain QdrantVectorStore matching frozen V0 or V1 config."""
        self.ensure_collection(collection_name)
        if self.config.retrieval.mode == "dense":
            return QdrantVectorStore(
                client=self.client,
                collection_name=collection_name,
                embedding=self.dense_embeddings,
                retrieval_mode=RetrievalMode.DENSE,
                vector_name=self.config.retrieval.dense_vector_name,
                validate_embeddings=False,
                validate_collection_config=True,
            )
        if self.sparse_embeddings is None:
            raise ValueError("Hybrid retrieval requires sparse_embeddings to be enabled.")
        return QdrantVectorStore(
            client=self.client,
            collection_name=collection_name,
            embedding=self.dense_embeddings,
            sparse_embedding=self.sparse_embeddings,
            retrieval_mode=RetrievalMode.HYBRID,
            vector_name=self.config.retrieval.dense_vector_name,
            sparse_vector_name=self.config.retrieval.sparse_vector_name or "sparse",
            validate_embeddings=False,
            validate_collection_config=True,
        )

    def index_chunks(
        self,
        chunks: list[Document],
        *,
        corpus_id: str,
        collection_name: str | None = None,
        fail_after_batches: int | None = None,
    ) -> dict[str, Any]:
        """Index chunk Documents into Qdrant in resumable, idempotent batches."""
        t0 = time.perf_counter()
        coll = collection_name or build_collection_name(
            config=self.config, corpus_id=corpus_id, cfg_sha=self.cfg_sha
        )
        store = self.vector_store(coll)
        cp_path = self._checkpoint_path(coll)
        cp = self._load_checkpoint(cp_path, coll)

        # If the Qdrant collection is empty (e.g., fresh in-memory client), don't trust stale checkpoint.
        coll_count = self.collection_stats(coll)["points_count"]
        if coll_count == 0 and cp["completed_batches"]:
            cp["completed_batches"] = {}

        batch_size = self.config.qdrant.upsert_batch_size
        executed = 0
        skipped = 0
        upserted = 0

        for idx in range(0, len(chunks), batch_size):
            batch = chunks[idx : idx + batch_size]
            batch_ids = [deterministic_point_id(coll, c) for c in batch]
            batch_key = f"idx_b{idx // batch_size:05d}"
            batch_fp = hashlib.sha256(json.dumps(batch_ids).encode("utf-8")).hexdigest()

            prev = cp["completed_batches"].get(batch_key)
            if prev is not None and prev.get("batch_fp") == batch_fp and coll_count > 0:
                skipped += 1
                continue

            tb0 = time.perf_counter()
            store.add_documents(documents=batch, ids=batch_ids)
            cp["completed_batches"][batch_key] = {
                "batch_fp": batch_fp,
                "count": len(batch),
                "elapsed_s": round(time.perf_counter() - tb0, 4),
                "completed_at": _utc_now(),
            }
            cp["updated_at"] = _utc_now()
            self._save_checkpoint(cp_path, cp)
            executed += 1
            upserted += len(batch)
            coll_count += len(batch)

            if fail_after_batches is not None and executed >= fail_after_batches:
                raise RuntimeError(
                    f"Simulated indexing interruption after {executed} batch(es)."
                )

        wall_s = max(time.perf_counter() - t0, 1e-6)
        stats = self.collection_stats(coll)
        return {
            "collection_name": coll,
            "pipeline_id": self.config.pipeline_id,
            "corpus_id": corpus_id,
            "config_sha256": self.cfg_sha,
            "total_input_chunks": len(chunks),
            "batches_executed": executed,
            "batches_skipped_resumed": skipped,
            "chunks_upserted": upserted,
            "wall_time_s": round(wall_s, 4),
            "throughput_chunks_per_sec": round(len(chunks) / wall_s, 2) if chunks else 0.0,
            "dense_cache_hits": self.dense_embeddings.cache_hits,
            "dense_cache_misses": self.dense_embeddings.cache_misses,
            "sparse_cache_hits": self.sparse_embeddings.cache_hits if self.sparse_embeddings else 0,
            "sparse_cache_misses": self.sparse_embeddings.cache_misses if self.sparse_embeddings else 0,
            "peak_rss_mib": _peak_rss_mib(),
            "collection_stats": stats,
        }

    def retrieve(
        self,
        collection_name: str,
        query: str,
        *,
        top_k: int | None = None,
    ) -> list[RetrievedChunk]:
        """Retrieve ranked passages with explicit scores and stable provenance IDs."""
        k = top_k or self.config.retrieval.top_k
        store = self.vector_store(collection_name)

        if (
            self.config.retrieval.mode == "hybrid_rrf"
            and self.config.retrieval.fusion_mode == "client_rrf"
            and self.sparse_embeddings is not None
        ):
            dense_vec = self.dense_embeddings.embed_query(query)
            sparse_vec = self.sparse_embeddings.embed_query(query)
            prefetch_k = max(k, self.config.retrieval.prefetch_limit)
            dense_pts = self.client.query_points(
                collection_name=collection_name,
                using=self.config.retrieval.dense_vector_name,
                query=dense_vec,
                limit=prefetch_k,
                with_payload=True,
                with_vectors=False,
            ).points
            sparse_pts = self.client.query_points(
                collection_name=collection_name,
                using=self.config.retrieval.sparse_vector_name or "sparse",
                query=models.SparseVector(
                    indices=sparse_vec.indices,
                    values=sparse_vec.values,
                ),
                limit=prefetch_k,
                with_payload=True,
                with_vectors=False,
            ).points

            def _pt_chunk_id(pt: Any) -> str:
                payload = getattr(pt, "payload", None) or {}
                meta = payload.get(store.metadata_payload_key) or {}
                return str(meta.get("chunk_id") or meta.get("evidence_id") or pt.id)

            dense_sorted = sorted(
                dense_pts,
                key=lambda pt: (-float(pt.score), _pt_chunk_id(pt)),
            )
            sparse_sorted = sorted(
                sparse_pts,
                key=lambda pt: (-float(pt.score), _pt_chunk_id(pt)),
            )

            rrf_k = float(self.config.retrieval.rrf_k or 60)
            w_d = float(self.config.retrieval.dense_weight or 1.0)
            w_s = float(self.config.retrieval.sparse_weight or 1.0)

            pts_by_cid: dict[str, Any] = {}
            rrf_scores: dict[str, float] = {}
            for rank, pt in enumerate(dense_sorted, start=1):
                cid = _pt_chunk_id(pt)
                pts_by_cid[cid] = pt
                rrf_scores[cid] = rrf_scores.get(cid, 0.0) + (w_d / (rrf_k + rank))
            for rank, pt in enumerate(sparse_sorted, start=1):
                cid = _pt_chunk_id(pt)
                pts_by_cid.setdefault(cid, pt)
                rrf_scores[cid] = rrf_scores.get(cid, 0.0) + (w_s / (rrf_k + rank))

            fused_cids = sorted(
                rrf_scores.keys(),
                key=lambda cid: (-rrf_scores[cid], cid),
            )[:k]
            pairs = [
                (
                    store._document_from_point(
                        pts_by_cid[cid],
                        collection_name,
                        store.content_payload_key,
                        store.metadata_payload_key,
                    ),
                    float(rrf_scores[cid]),
                )
                for cid in fused_cids
            ]
        elif (
            self.config.retrieval.mode == "hybrid_rrf"
            and self.config.retrieval.prefetch_limit > k
            and self.sparse_embeddings is not None
        ):
            dense_vec = self.dense_embeddings.embed_query(query)
            sparse_vec = self.sparse_embeddings.embed_query(query)
            prefetch_k = self.config.retrieval.prefetch_limit
            points = self.client.query_points(
                collection_name=collection_name,
                prefetch=[
                    models.Prefetch(
                        using=self.config.retrieval.dense_vector_name,
                        query=dense_vec,
                        limit=prefetch_k,
                    ),
                    models.Prefetch(
                        using=self.config.retrieval.sparse_vector_name or "sparse",
                        query=models.SparseVector(
                            indices=sparse_vec.indices,
                            values=sparse_vec.values,
                        ),
                        limit=prefetch_k,
                    ),
                ],
                query=models.FusionQuery(fusion=models.Fusion.RRF),
                limit=k,
                with_payload=True,
                with_vectors=False,
            ).points
            pairs = [
                (
                    store._document_from_point(
                        pt,
                        collection_name,
                        store.content_payload_key,
                        store.metadata_payload_key,
                    ),
                    float(pt.score),
                )
                for pt in points
            ]
        elif self.config.retrieval.mode == "hybrid_rrf":
            pairs = store.similarity_search_with_score(
                query,
                k=k,
                hybrid_fusion=models.FusionQuery(fusion=models.Fusion.RRF),
            )
        else:
            pairs = store.similarity_search_with_score(query, k=k)

        out: list[RetrievedChunk] = []
        for rank, (doc, score) in enumerate(pairs, start=1):
            meta = doc.metadata
            out.append(
                RetrievedChunk(
                    rank=rank,
                    score=round(float(score), 6),
                    chunk_id=str(meta.get("chunk_id") or meta.get("evidence_id") or f"chunk_{rank}"),
                    doc_id=str(meta.get("doc_id") or "unknown"),
                    evidence_id=str(meta.get("evidence_id") or "unknown"),
                    corpus_id=str(meta.get("corpus_id") or "unknown"),
                    dataset_version=str(meta.get("dataset_version") or self.config.dataset_version),
                    source_format=meta.get("source_format", "txt"),
                    page=meta.get("page"),
                    source_pages=meta.get("source_pages") or [],
                    section=meta.get("section"),
                    passage_id=meta.get("passage_id"),
                    headings=[str(h) for h in (meta.get("headings") or [])],
                    retrieval_mode=self.config.retrieval.mode,
                    pipeline_id=self.config.pipeline_id,
                    config_sha256=self.cfg_sha,
                    page_content=doc.page_content,
                )
            )
        return out

    def collection_stats(self, collection_name: str) -> dict[str, Any]:
        """Inspect actual Qdrant collection point, vector, and segment counts."""
        if not self.client.collection_exists(collection_name):
            return {
                "exists": False,
                "points_count": 0,
                "indexed_vectors_count": 0,
                "segments_count": 0,
            }
        info = self.client.get_collection(collection_name)
        return {
            "exists": True,
            "status": str(getattr(info, "status", "unknown")),
            "points_count": int(getattr(info, "points_count", 0) or 0),
            "indexed_vectors_count": int(getattr(info, "indexed_vectors_count", 0) or 0),
            "segments_count": int(getattr(info, "segments_count", 0) or 0),
        }
