"""Idempotent downloader for external Hugging Face datasets into the local cache."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path

import httpx

from techassist.config import Settings, get_settings


@dataclass(frozen=True)
class RemoteArtifact:
    """Remote dataset artifact specification."""

    dataset_id: str
    url: str
    relative_path: Path


HF_ARTIFACTS: tuple[RemoteArtifact, ...] = (
    RemoteArtifact(
        dataset_id="nvidia_techqa_rag_eval",
        url="https://huggingface.co/datasets/nvidia/TechQA-RAG-Eval/resolve/main/README.md",
        relative_path=Path("nvidia_techqa_rag_eval/README.md"),
    ),
    RemoteArtifact(
        dataset_id="nvidia_techqa_rag_eval",
        url="https://huggingface.co/datasets/nvidia/TechQA-RAG-Eval/resolve/main/train.json",
        relative_path=Path("nvidia_techqa_rag_eval/train.json"),
    ),
    RemoteArtifact(
        dataset_id="ibm_watsonx_docs_qa",
        url="https://huggingface.co/datasets/ibm-research/watsonxDocsQA/resolve/main/README.md",
        relative_path=Path("ibm_watsonx_docs_qa/README.md"),
    ),
    RemoteArtifact(
        dataset_id="ibm_watsonx_docs_qa",
        url="https://huggingface.co/datasets/ibm-research/watsonxDocsQA/resolve/main/corpus/train-00000-of-00001.parquet",
        relative_path=Path("ibm_watsonx_docs_qa/corpus/train-00000-of-00001.parquet"),
    ),
    RemoteArtifact(
        dataset_id="ibm_watsonx_docs_qa",
        url="https://huggingface.co/datasets/ibm-research/watsonxDocsQA/resolve/main/question_answers/train-00000-of-00001.parquet",
        relative_path=Path("ibm_watsonx_docs_qa/question_answers/train-00000-of-00001.parquet"),
    ),
    RemoteArtifact(
        dataset_id="ibm_watsonx_docs_qa",
        url="https://huggingface.co/datasets/ibm-research/watsonxDocsQA/resolve/main/question_answers/test-00000-of-00001.parquet",
        relative_path=Path("ibm_watsonx_docs_qa/question_answers/test-00000-of-00001.parquet"),
    ),
)


def _download_file(client: httpx.Client, url: str, dest: Path) -> int:
    """Stream download a file atomically to `dest` and return byte count."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = dest.with_name(f"{dest.name}.tmp")
    total_bytes = 0
    try:
        with client.stream("GET", url) as resp:
            resp.raise_for_status()
            with tmp_path.open("wb") as fh:
                for chunk in resp.iter_bytes(chunk_size=65536):
                    if chunk:
                        fh.write(chunk)
                        total_bytes += len(chunk)
        if total_bytes == 0:
            raise ValueError(f"Downloaded 0 bytes from {url}")
        tmp_path.replace(dest)
    except Exception:
        if tmp_path.exists():
            tmp_path.unlink()
        raise
    return total_bytes


def acquire_hf_datasets(
    cache_dir: Path | None = None,
    settings: Settings | None = None,
    force: bool = False,
) -> dict[Path, str]:
    """Download external Hugging Face artifacts into `.cache/datasets/` if absent."""
    cfg = settings if settings is not None else get_settings()
    root_cache = cache_dir if cache_dir is not None else Path(cfg.datasets_cache_dir)
    root_cache.mkdir(parents=True, exist_ok=True)

    headers: dict[str, str] = {"User-Agent": "TechAssist/0.1.0"}
    if cfg.hf_token is not None:
        token = cfg.hf_token.get_secret_value().strip()
        if token:
            headers["Authorization"] = f"Bearer {token}"

    results: dict[Path, str] = {}
    with httpx.Client(timeout=60.0, follow_redirects=True, headers=headers) as client:
        for artifact in HF_ARTIFACTS:
            dest = root_cache / artifact.relative_path
            if not force and dest.is_file() and dest.stat().st_size > 0:
                results[dest] = "cached"
                continue
            byte_count = _download_file(client, artifact.url, dest)
            results[dest] = f"downloaded ({byte_count} bytes)"
    return results


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Acquire Hugging Face datasets into local cache.")
    parser.add_argument("--force", action="store_true", help="Re-download cached artifacts.")
    parser.add_argument("--cache-dir", type=Path, default=None, help="Override dataset cache dir.")
    args = parser.parse_args(argv)

    outcomes = acquire_hf_datasets(cache_dir=args.cache_dir, force=args.force)
    for path, status in sorted(outcomes.items()):
        print(f"{path}: {status}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
