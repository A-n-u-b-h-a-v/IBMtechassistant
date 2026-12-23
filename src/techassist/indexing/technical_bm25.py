"""Deterministic technical-domain Okapi BM25 preserving IBM error codes, versions, and CLI flags."""

from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass
from typing import Any

# Preserve error codes (CWPKI0022E, SQL0911N), dotted versions (8.5.5), CLI flags (--timeout, -Xmx),
# and identifiers (snake_case, kebab-case, slash/paths) alongside standard words.
_RE_TECH_TOKEN = re.compile(
    r"(?:--?[a-zA-Z0-9][a-zA-Z0-9_\-]*)"
    r"|(?:[A-Za-z]{2,8}\d{3,6}[A-Za-z]?)"
    r"|(?:v?\d+(?:\.\d+)+)"
    r"|(?:[A-Za-z0-9]+(?:[_\-./][A-Za-z0-9]+)+)"
    r"|(?:[A-Za-z0-9]+)"
)
_RE_CAMEL_SPLIT = re.compile(r"(?<=[a-z])(?=[A-Z])|(?<=[A-Z])(?=[A-Z][a-z])")
_RE_VERSION_NORM = re.compile(r"\bv?\d+(?:\.\d+){1,3}(?:-[A-Za-z0-9]+)?\b", re.IGNORECASE)
_RE_NEG_CODE = re.compile(r"(?<![A-Za-z0-9])-\d{3,5}\b")


def tokenize_technical(text: str) -> list[str]:
    """Tokenize technical prose while preserving compound codes/versions AND sub-tokens."""
    tokens: list[str] = []
    for raw in _RE_TECH_TOKEN.findall(text):
        low = raw.lower()
        tokens.append(low)
        # Also emit sub-tokens for camelCase/snake_case/kebab-case/dotted compounds so partial queries match.
        if any(sep in raw for sep in ("_", "-", ".", "/")) and not re.fullmatch(r"v?\d+(?:\.\d+)+", low):
            for part in re.split(r"[_\-./]+", low):
                if len(part) >= 2 and part != low:
                    tokens.append(part)
        elif _RE_CAMEL_SPLIT.search(raw):
            for part in _RE_CAMEL_SPLIT.split(raw):
                pl = part.lower()
                if len(pl) >= 2 and pl != low:
                    tokens.append(pl)
    return tokens


def tokenize_enhanced(text: str) -> list[str]:
    """Enhanced tokenizer fixing slash-joined versions and adding normalized version prefixes.

    Important: emitted parent version prefixes (e.g., ``8.5.5`` from ``8.5.5.11``) are lexical
    retrieval signals ONLY and must NEVER be treated as proof of version compatibility.
    """
    tokens = tokenize_technical(text)
    for match in _RE_VERSION_NORM.findall(text):
        norm = match.lower().lstrip("v").split("-")[0]
        if norm != match.lower():
            tokens.append(norm)
        parts = norm.split(".")
        for k in range(2, len(parts)):
            tokens.append(".".join(parts[:k]))
    for match in _RE_NEG_CODE.findall(text):
        tokens.append(match)
    return tokens


@dataclass(frozen=True)
class TechnicalBM25Hit:
    """Single ranked hit from TechnicalBM25."""

    index: int
    score: float
    doc_id: str
    chunk_id: str
    page: int | None = None


class TechnicalBM25Index:
    """In-memory deterministic Okapi BM25 index tuned for enterprise technical corpora."""

    def __init__(
        self,
        *,
        doc_ids: list[str],
        chunk_ids: list[str],
        pages: list[int | None],
        texts: list[str],
        k1: float = 1.5,
        b: float = 0.75,
        enhanced_versions: bool = False,
    ) -> None:
        if not (len(doc_ids) == len(chunk_ids) == len(pages) == len(texts)):
            raise ValueError("All input lists to TechnicalBM25Index must have equal length.")
        self.doc_ids = doc_ids
        self.chunk_ids = chunk_ids
        self.pages = pages
        self.k1 = float(k1)
        self.b = float(b)
        self.enhanced_versions = bool(enhanced_versions)
        self._tokenize = tokenize_enhanced if self.enhanced_versions else tokenize_technical
        self.n_docs = len(texts)

        self._doc_tfs: list[Counter[str]] = []
        self._doc_lens: list[int] = []
        df: Counter[str] = Counter()
        self._postings: dict[str, list[tuple[int, int]]] = {}

        for idx, txt in enumerate(texts):
            toks = self._tokenize(txt)
            tf = Counter(toks)
            self._doc_tfs.append(tf)
            self._doc_lens.append(len(toks))
            for term, cnt in tf.items():
                df[term] += 1
                self._postings.setdefault(term, []).append((idx, cnt))

        self.avgdl = (sum(self._doc_lens) / self.n_docs) if self.n_docs > 0 else 1.0
        self._idf: dict[str, float] = {
            term: math.log(1.0 + (self.n_docs - freq + 0.5) / (freq + 0.5))
            for term, freq in df.items()
        }

    def search(self, query: str, *, top_k: int = 24) -> list[TechnicalBM25Hit]:
        """Score query deterministically using Okapi BM25 and break ties by chunk_id ascending."""
        q_terms = self._tokenize(query)
        if not q_terms or self.n_docs == 0:
            return []

        scores: dict[int, float] = {}
        q_counts = Counter(q_terms)
        for term, qf in q_counts.items():
            idf = self._idf.get(term)
            if idf is None:
                continue
            for idx, tf in self._postings[term]:
                dl = self._doc_lens[idx]
                denom = tf + self.k1 * (1.0 - self.b + self.b * (dl / self.avgdl))
                bm25 = idf * ((tf * (self.k1 + 1.0)) / max(denom, 1e-9))
                scores[idx] = scores.get(idx, 0.0) + (bm25 * min(qf, 3))

        ranked = sorted(scores.items(), key=lambda kv: (-kv[1], self.chunk_ids[kv[0]]))[:top_k]
        return [
            TechnicalBM25Hit(
                index=idx,
                score=round(float(sc), 6),
                doc_id=self.doc_ids[idx],
                chunk_id=self.chunk_ids[idx],
                page=self.pages[idx],
            )
            for idx, sc in ranked
        ]

    def stats(self) -> dict[str, Any]:
        """Return index size and vocabulary summary."""
        return {
            "n_docs": self.n_docs,
            "vocab_size": len(self._idf),
            "avgdl": round(self.avgdl, 2),
        }
