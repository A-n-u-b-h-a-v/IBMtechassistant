"""Historical evidence remains accessible at its Genesis paths and in the archive."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def test_archived_markdown_keeps_legacy_paths_and_hashes() -> None:
    manifest = json.loads((ROOT / "reports/archive/manifest.json").read_text(encoding="utf-8"))
    assert len(manifest["entries"]) == 24
    for entry in manifest["entries"]:
        original = ROOT / entry["original"]
        archived = ROOT / entry["archived"]
        assert original.is_symlink(), entry["original"]
        assert original.samefile(archived), entry["original"]
        data = archived.read_bytes()
        assert len(data) == entry["bytes"]
        assert hashlib.sha256(data).hexdigest() == entry["sha256"]


def test_machine_readable_snapshot_keeps_original_bytes() -> None:
    manifest = json.loads((ROOT / "reports/archive/raw_manifest.json").read_text(encoding="utf-8"))
    assert len(manifest["entries"]) >= 57
    for entry in manifest["entries"]:
        data = (ROOT / entry["archived"]).read_bytes()
        assert len(data) == entry["bytes"]
        assert hashlib.sha256(data).hexdigest() == entry["sha256"]
        assert (ROOT / entry["source"]).is_file()


def test_archived_cli_sources_match_manifest() -> None:
    manifest = json.loads((ROOT / "scripts/archive/manifest.json").read_text(encoding="utf-8"))
    assert manifest["total_files"] == len(manifest["entries"]) == 10
    for entry in manifest["entries"]:
        archived = ROOT / entry["archived"]
        assert archived.is_file(), entry["archived"]
        assert not (ROOT / entry["original"]).exists(), entry["original"]
        data = archived.read_bytes()
        assert len(data) == entry["bytes"]
        assert hashlib.sha256(data).hexdigest() == entry["sha256"]
