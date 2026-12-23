"""Build a blinded, development-only packet from exact supplied Phase 9A contexts."""

from __future__ import annotations

import argparse
import hashlib
import json
import random
import re
from pathlib import Path
from typing import Any

CONDITIONS = ("v1_2_fixed", "v2_doc2")
SOURCE_MARKER = re.compile(r"(?m)^\[S(\d+)\] \(")


def _complete_dev_rows(path: Path, condition: str) -> dict[tuple[str, str], dict[str, Any]]:
    complete: dict[tuple[str, str], dict[str, Any]] = {}
    with path.open(encoding="utf-8") as source:
        for line_number, line in enumerate(source, 1):
            if not line.strip():
                continue
            row = json.loads(line)
            if row.get("split") != "dev":
                raise ValueError(f"Non-dev row in {path.name}:{line_number}")
            if row.get("completion_status") != "complete":
                continue
            if row.get("condition") != condition:
                raise ValueError(f"Wrong condition in {path.name}:{line_number}")
            context = row.get("packed_context")
            if not isinstance(context, str) or not context:
                raise ValueError(f"Missing packed context in {path.name}:{line_number}")
            digest = hashlib.sha256(context.encode("utf-8")).hexdigest()
            if digest != row.get("packed_context_sha256"):
                raise ValueError(f"Packed context hash mismatch in {path.name}:{line_number}")
            chunks = row.get("supplied_chunk_ids")
            markers = [int(match) for match in SOURCE_MARKER.findall(context)]
            if not isinstance(chunks, list) or markers != list(range(1, len(chunks) + 1)):
                raise ValueError(f"Supplied source mapping mismatch in {path.name}:{line_number}")
            key = (str(row["suite_id"]), str(row["question_id"]))
            complete[key] = {**row, "source_line_number": line_number}
    return complete


def _blank_review() -> dict[str, dict[str, Any]]:
    return {
        arm: {"sufficiency": None, "answer_bearing_spans": [], "notes": ""}
        for arm in ("A", "B")
    }


def build_blind_packet(
    selection_path: Path,
    row_paths: dict[str, Path],
    *,
    seed: int = 20261220,
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Return reviewer packet and separate condition key; never load a benchmark split."""
    if set(row_paths) != set(CONDITIONS):
        raise ValueError("Review requires exactly the V1.2 and V2 saved rows")
    selection = json.loads(selection_path.read_text(encoding="utf-8"))
    items = selection.get("items") if isinstance(selection, dict) else None
    if not isinstance(items, list) or not items:
        raise ValueError("Selection must contain review items")
    rows = {condition: _complete_dev_rows(path, condition) for condition, path in row_paths.items()}
    rng = random.Random(seed)
    bucket_indices: dict[str, list[int]] = {}
    for index, item in enumerate(items):
        bucket_indices.setdefault(str(item.get("selection_bucket") or "all"), []).append(index)
    first_by_index: dict[int, str] = {}
    for indices in bucket_indices.values():
        first_arms = [CONDITIONS[0]] * (len(indices) // 2) + [CONDITIONS[1]] * (len(indices) // 2)
        if len(indices) % 2:
            first_arms.append(rng.choice(CONDITIONS))
        rng.shuffle(first_arms)
        first_by_index.update(zip(indices, first_arms, strict=True))
    packet_items: list[dict[str, Any]] = []
    key_items: list[dict[str, Any]] = []
    seen: set[tuple[str, str]] = set()
    for index, item in enumerate(items):
        first_condition = first_by_index[index]
        if not isinstance(item, dict) or item.get("split") != "dev":
            raise ValueError("Selection contains a non-dev item")
        question_key = (str(item["suite_id"]), str(item["question_id"]))
        if question_key in seen:
            raise ValueError(f"Duplicate selected question {question_key}")
        seen.add(question_key)
        if any(question_key not in rows[condition] for condition in CONDITIONS):
            raise ValueError(f"No completed paired context for {question_key}")
        second_condition = next(condition for condition in CONDITIONS if condition != first_condition)
        assigned = {"A": first_condition, "B": second_condition}
        contexts = {
            arm: {
                "packed_context": rows[condition][question_key]["packed_context"],
                "packed_context_sha256": rows[condition][question_key]["packed_context_sha256"],
                "source_count": len(rows[condition][question_key]["supplied_chunk_ids"]),
            }
            for arm, condition in assigned.items()
        }
        packet_items.append({
            "annotation_id": item["annotation_id"],
            "suite_id": question_key[0],
            "question_id": question_key[1],
            "question": item["question"],
            "reference_answer": item.get("reference_answer"),
            "benchmark_is_unanswerable": item.get("is_unanswerable"),
            "contexts": contexts,
            "reviewer_1": _blank_review(),
            "reviewer_2": _blank_review(),
            "adjudication": _blank_review(),
        })
        key_items.append({
            "annotation_id": item["annotation_id"],
            "conditions": assigned,
            "source_rows": {
                arm: {
                    "path": str(row_paths[condition]),
                    "line_number": rows[condition][question_key]["source_line_number"],
                    "configuration_sha256": rows[condition][question_key].get("configuration_sha256"),
                    "source_to_chunk_id": {
                        f"S{number}": chunk_id
                        for number, chunk_id in enumerate(
                            rows[condition][question_key]["supplied_chunk_ids"], 1
                        )
                    },
                }
                for arm, condition in assigned.items()
            },
        })
    packet = {
        "packet_version": "phase9a_blind_dev_v1",
        "split": "dev",
        "status": "awaiting_two_independent_human_reviews",
        "sampling_note": "Enriched 30-question diagnostic sample; do not generalize rates to full dev.",
        "sufficiency_labels": ["sufficient", "partial", "insufficient", "unanswerable_ok"],
        "items": packet_items,
    }
    key = {"packet_version": packet["packet_version"], "seed": seed, "items": key_items}
    return packet, key


def render_markdown(packet: dict[str, Any]) -> str:
    lines = [
        "# Blinded development passage review",
        "",
        "Two reviewers independently mark whether the supplied text can support the reference answer.",
        "Each reviewer must annotate a separate copy of the packet; do not show one reviewer's",
        "labels or notes to the other before both copies are locked.",
        "For each arm, record the exact `[S#]` source and a short supporting quote. Mark partial",
        "when only part of the answer is supported. Use `unanswerable_ok` only when the benchmark",
        "is unanswerable and abstention is justified by the supplied text. Do not infer sufficiency",
        "from a document or page match. Resolve disagreements before calculating any score.",
        "",
        packet["sampling_note"],
        "",
    ]
    for item in packet["items"]:
        lines.extend([
            f"## {item['annotation_id']} — {item['suite_id']} / {item['question_id']}",
            "",
            f"**Question:** {item['question']}",
            "",
            f"**Reference answer:** {item['reference_answer'] or '(none)'}",
            "",
            f"**Benchmark unanswerable:** {item['benchmark_is_unanswerable']}",
            "",
        ])
        for arm in ("A", "B"):
            context = item["contexts"][arm]["packed_context"]
            longest_ticks = max((len(m.group(0)) for m in re.finditer(r"`+", context)), default=0)
            fence = "`" * max(3, longest_ticks + 1)
            lines.extend([
                f"### Context {arm} ({item['contexts'][arm]['source_count']} supplied sources)",
                "",
                fence + "text",
                context,
                fence,
                "",
                f"Reviewer 1 — {arm}: sufficiency `_____`; source and quote `_____`; notes `_____`",
                "",
                f"Reviewer 2 — {arm}: sufficiency `_____`; source and quote `_____`; notes `_____`",
                "",
            ])
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Build a blinded Phase 9A dev passage review packet")
    parser.add_argument("--root", type=Path, default=Path.cwd())
    args = parser.parse_args()
    root = args.root.resolve()
    cache = root / ".cache/evaluation/phase9a_consolidation"
    packet, key = build_blind_packet(
        root / "reports/evaluation/dev_passage_label_packet_30.json",
        {condition: cache / f"{condition}.jsonl" for condition in CONDITIONS},
    )
    out_dir = root / "reports/evaluation"
    packet_path = out_dir / "dev_passage_blind_packet_30.json"
    markdown_path = out_dir / "dev_passage_blind_packet_30.md"
    key_dir = out_dir / ".review_keys"
    key_path = key_dir / "dev_passage_blind_key_30.json"
    if any(path.exists() for path in (packet_path, markdown_path, key_path)):
        raise FileExistsError("Passage review output already exists; preserve any human labels")
    key_dir.mkdir(mode=0o700, parents=True, exist_ok=True)
    with packet_path.open("x", encoding="utf-8") as dest:
        json.dump(packet, dest, indent=2, ensure_ascii=False)
        dest.write("\n")
    with key_path.open("x", encoding="utf-8") as dest:
        json.dump(key, dest, indent=2, ensure_ascii=False)
        dest.write("\n")
    key_path.chmod(0o600)
    with markdown_path.open("x", encoding="utf-8") as dest:
        dest.write(render_markdown(packet))


if __name__ == "__main__":
    main()
