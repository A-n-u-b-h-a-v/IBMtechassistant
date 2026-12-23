"""Development passage review packets must be blind and tied to supplied evidence."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from techassist.evaluation.passage_review import build_blind_packet, main


def _row(suite: str, question: str, condition: str, context: str) -> dict:
    return {
        "suite_id": suite,
        "question_id": question,
        "condition": condition,
        "split": "dev",
        "completion_status": "complete",
        "packed_context": context,
        "packed_context_sha256": hashlib.sha256(context.encode()).hexdigest(),
        "supplied_chunk_ids": [f"{condition}-chunk"],
        "answer": "Do not show this answer",
    }


def _write_rows(path: Path, rows: list[dict]) -> None:
    path.write_text("\n".join(json.dumps(row) for row in rows) + "\n", encoding="utf-8")


def test_packet_uses_exact_dev_context_and_hides_conditions_and_judge_scores(tmp_path: Path) -> None:
    selection = {
        "items": [{
            "annotation_id": "PL01", "split": "dev", "suite_id": "suite",
            "question_id": "Q1", "question": "What is the answer?",
            "reference_answer": "Forty two", "is_unanswerable": False,
            "provisional_v2_correctness": 0.1,
        }]
    }
    selection_path = tmp_path / "selection.json"
    selection_path.write_text(json.dumps(selection), encoding="utf-8")
    paths = {condition: tmp_path / f"{condition}.jsonl" for condition in ("v1_2_fixed", "v2_doc2")}
    for index, (condition, path) in enumerate(paths.items()):
        _write_rows(path, [_row("suite", "Q1", condition, f"[S1] (doc)\nEvidence {index}")])

    packet, key = build_blind_packet(selection_path, paths, seed=7)

    item = packet["items"][0]
    assert set(item["contexts"]) == {"A", "B"}
    assert all(item["contexts"][arm]["packed_context_sha256"] for arm in ("A", "B"))
    assert all(item["contexts"][arm]["packed_context"].startswith("[S1]") for arm in ("A", "B"))
    assert item["reviewer_1"]["A"]["sufficiency"] is None
    assert item["reviewer_2"]["B"]["answer_bearing_spans"] == []
    assert set(key["items"][0]["conditions"].values()) == {"v1_2_fixed", "v2_doc2"}
    assert "Do not show this answer" not in json.dumps(packet)
    assert "provisional_v2_correctness" not in json.dumps(packet)
    assert "v1_2_fixed" not in json.dumps(packet)
    assert "v2_doc2" not in json.dumps(packet)


def test_packet_balances_arm_assignment(tmp_path: Path) -> None:
    selection_path = tmp_path / "selection.json"
    selection_path.write_text(json.dumps({"items": [
        {"annotation_id": f"PL{i}", "split": "dev", "suite_id": "suite",
         "question_id": f"Q{i}", "question": "Q?", "reference_answer": "A"}
        for i in range(4)
    ]}), encoding="utf-8")
    paths = {condition: tmp_path / f"{condition}.jsonl" for condition in ("v1_2_fixed", "v2_doc2")}
    for condition, path in paths.items():
        _write_rows(path, [
            _row("suite", f"Q{i}", condition, f"[S1] (doc)\nEvidence {i}")
            for i in range(4)
        ])
    _, key = build_blind_packet(selection_path, paths, seed=7)
    assert sorted(item["conditions"]["A"] for item in key["items"]) == [
        "v1_2_fixed", "v1_2_fixed", "v2_doc2", "v2_doc2"
    ]


def test_packet_balances_each_diagnostic_bucket(tmp_path: Path) -> None:
    selection_path = tmp_path / "selection.json"
    selection_path.write_text(json.dumps({"items": [
        {"annotation_id": f"PL{i}", "split": "dev", "suite_id": "suite",
         "question_id": f"Q{i}", "question": "Q?", "reference_answer": "A",
         "selection_bucket": "unanswerable" if i < 4 else "control"}
        for i in range(6)
    ]}), encoding="utf-8")
    paths = {condition: tmp_path / f"{condition}.jsonl" for condition in ("v1_2_fixed", "v2_doc2")}
    for condition, path in paths.items():
        _write_rows(path, [
            _row("suite", f"Q{i}", condition, f"[S1] (doc)\nEvidence {i}")
            for i in range(6)
        ])
    _, key = build_blind_packet(selection_path, paths, seed=0)
    first = [item["conditions"]["A"] for item in key["items"]]
    assert first[:4].count("v1_2_fixed") == 2
    assert first[4:].count("v1_2_fixed") == 1


def test_main_refuses_partial_existing_outputs_before_writing(tmp_path: Path, monkeypatch) -> None:
    reports = tmp_path / "reports/evaluation"
    reports.mkdir(parents=True)
    selection = reports / "dev_passage_label_packet_30.json"
    selection.write_text(json.dumps({"items": [{
        "annotation_id": "PL01", "split": "dev", "suite_id": "suite", "question_id": "Q1",
        "question": "Q?", "reference_answer": "A",
    }]}), encoding="utf-8")
    cache = tmp_path / ".cache/evaluation/phase9a_consolidation"
    cache.mkdir(parents=True)
    for condition in ("v1_2_fixed", "v2_doc2"):
        _write_rows(cache / f"{condition}.jsonl", [_row("suite", "Q1", condition, "[S1] (doc)\nEvidence")])
    (reports / "dev_passage_blind_packet_30.md").write_text("existing review", encoding="utf-8")
    monkeypatch.setattr("sys.argv", ["passage_review", "--root", str(tmp_path)])

    with pytest.raises(FileExistsError):
        main()
    assert not (reports / "dev_passage_blind_packet_30.json").exists()
    assert not (reports / ".review_keys/dev_passage_blind_key_30.json").exists()


@pytest.mark.parametrize("bad", ["split", "hash", "missing"])
def test_packet_rejects_non_dev_or_unverified_context(tmp_path: Path, bad: str) -> None:
    selection_path = tmp_path / "selection.json"
    selection_path.write_text(json.dumps({"items": [{
        "annotation_id": "PL01", "split": "dev", "suite_id": "suite", "question_id": "Q1",
        "question": "Q?", "reference_answer": "A", "is_unanswerable": False,
    }]}), encoding="utf-8")
    paths = {condition: tmp_path / f"{condition}.jsonl" for condition in ("v1_2_fixed", "v2_doc2")}
    for condition, path in paths.items():
        row = _row("suite", "Q1", condition, "[S1] (doc)\nEvidence")
        if condition == "v2_doc2" and bad == "split":
            row["split"] = "held_out"
        if condition == "v2_doc2" and bad == "hash":
            row["packed_context_sha256"] = "bad"
        _write_rows(path, [] if condition == "v2_doc2" and bad == "missing" else [row])
    with pytest.raises(ValueError):
        build_blind_packet(selection_path, paths)
