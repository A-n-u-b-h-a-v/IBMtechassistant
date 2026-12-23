"""CLI entrypoint for the TASK-READY-05 baseline readiness verification gate."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from techassist.observability.baseline_readiness import run_baseline_readiness_verification


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Verify baseline readiness gate prerequisites before TASK-BASE-02."
    )
    parser.add_argument(
        "--report",
        type=Path,
        default=Path("reports/baseline_readiness_gate.json"),
        help="Path to baseline readiness gate JSON report (validated read-only unless --write).",
    )
    parser.add_argument(
        "--write",
        action="store_true",
        help="Write/overwrite the durable baseline readiness report JSON.",
    )
    args = parser.parse_args(argv)
    rep = run_baseline_readiness_verification(
        output_path=args.report,
        write_report=args.write,
    )
    summary = {
        "gate_name": rep["gate_name"],
        "gate_status": rep["gate_status"],
        "all_checks_passed": rep["all_checks_passed"],
        "total_points": rep["collections_and_indexes"]["total_points"],
        "langfuse_status": rep["observability_and_langfuse"]["langfuse_status"],
        "remote_trace_verified": rep["observability_and_langfuse"]["remote_trace_verified"],
        "redbooks_meaningful_evidence_lost": rep["redbooks_blank_page_audit"][
            "meaningful_evidence_lost"
        ],
        "retrieval_only_llm_calls": rep["retrieval_only_independence"]["llm_calls"],
        "cost_usd": rep["cost_usd"],
        "report_path": str(args.report),
    }
    print(json.dumps(summary, indent=2))
    return 0 if rep["all_checks_passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
