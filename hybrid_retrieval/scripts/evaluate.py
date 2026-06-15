"""Run the small retrieval benchmark for graph, vector, and hybrid modes."""

from __future__ import annotations

import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from enrollment_hybrid.evaluation import evaluate, load_benchmark
from enrollment_hybrid.qa import EnrollmentAssistant


def main() -> None:
    assistant = EnrollmentAssistant.from_phase3_root(PROJECT_ROOT)
    benchmark = load_benchmark(PROJECT_ROOT / "benchmarks" / "enrollment_questions.json")
    summary = evaluate(assistant, benchmark)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
