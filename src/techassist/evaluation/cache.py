"""Content-addressed 6-tuple SQLite response cache preventing latency contamination."""

from __future__ import annotations

import hashlib
import json
import sqlite3
from datetime import UTC, datetime
from pathlib import Path
from typing import Any


def sha256_text(text: str) -> str:
    """Compute UTF-8 SHA-256 hex digest of prompt or context strings."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def make_eval_cache_key(
    *,
    dataset_version: str,
    question_id: str,
    pipeline_config_sha256: str,
    prompt_hash: str,
    context_hash: str,
    model_identity: str,
) -> tuple[str, str, str, str, str, str]:
    """Return canonical 6-tuple cache key mandated by TASK-LLM-01 governance."""
    return (
        dataset_version,
        question_id,
        pipeline_config_sha256,
        prompt_hash,
        context_hash,
        model_identity,
    )


class EvalResponseCache:
    """SQLite WAL evaluation response cache keyed by dataset/question/config/prompt/context/model."""

    def __init__(self, db_path: Path | str = Path(".cache/evaluation/response_cache.sqlite")) -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path, timeout=30.0)
        conn.execute("PRAGMA journal_mode=WAL;")
        conn.execute("PRAGMA synchronous=NORMAL;")
        return conn

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS eval_response_cache (
                    dataset_version TEXT NOT NULL,
                    question_id TEXT NOT NULL,
                    pipeline_config_sha256 TEXT NOT NULL,
                    prompt_hash TEXT NOT NULL,
                    context_hash TEXT NOT NULL,
                    model_identity TEXT NOT NULL,
                    payload_json TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    PRIMARY KEY (
                        dataset_version,
                        question_id,
                        pipeline_config_sha256,
                        prompt_hash,
                        context_hash,
                        model_identity
                    )
                )
                """
            )

    def get(
        self,
        *,
        dataset_version: str,
        question_id: str,
        pipeline_config_sha256: str,
        prompt_hash: str,
        context_hash: str,
        model_identity: str,
    ) -> dict[str, Any] | None:
        """Look up completed response matching exact 6-tuple identity."""
        key = make_eval_cache_key(
            dataset_version=dataset_version,
            question_id=question_id,
            pipeline_config_sha256=pipeline_config_sha256,
            prompt_hash=prompt_hash,
            context_hash=context_hash,
            model_identity=model_identity,
        )
        with self._connect() as conn:
            row = conn.execute(
                """
                SELECT payload_json FROM eval_response_cache
                WHERE dataset_version = ?
                  AND question_id = ?
                  AND pipeline_config_sha256 = ?
                  AND prompt_hash = ?
                  AND context_hash = ?
                  AND model_identity = ?
                """,
                key,
            ).fetchone()
        if row is None:
            return None
        return dict(json.loads(row[0]))

    def put(
        self,
        *,
        dataset_version: str,
        question_id: str,
        pipeline_config_sha256: str,
        prompt_hash: str,
        context_hash: str,
        model_identity: str,
        payload: dict[str, Any],
    ) -> None:
        """Persist only complete (non-infra-failed) responses under exact 6-tuple key."""
        key = make_eval_cache_key(
            dataset_version=dataset_version,
            question_id=question_id,
            pipeline_config_sha256=pipeline_config_sha256,
            prompt_hash=prompt_hash,
            context_hash=context_hash,
            model_identity=model_identity,
        )
        now = datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
        with self._connect() as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO eval_response_cache (
                    dataset_version,
                    question_id,
                    pipeline_config_sha256,
                    prompt_hash,
                    context_hash,
                    model_identity,
                    payload_json,
                    created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (*key, json.dumps(payload, ensure_ascii=False), now),
            )
