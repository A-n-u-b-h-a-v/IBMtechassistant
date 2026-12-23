"""Keep provider failure handling independent of the historical evaluation runner."""

from __future__ import annotations

import subprocess
import sys


def test_circuit_breaker_import_does_not_load_historical_runner() -> None:
    result = subprocess.run(
        [
            sys.executable,
            "-c",
            "import sys; import techassist.evaluation.circuit_breaker; assert 'techassist.evaluation.runner' not in sys.modules",
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
