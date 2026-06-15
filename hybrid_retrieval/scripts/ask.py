"""Ask a graph, vector, or hybrid enrollment question."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from enrollment_hybrid.qa import EnrollmentAssistant


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--question", required=True)
    parser.add_argument("--mode", choices=("graph", "vector", "hybrid"), default="hybrid")
    parser.add_argument("--top-k", type=int, default=3)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    assistant = EnrollmentAssistant.from_phase3_root(PROJECT_ROOT)
    result = assistant.answer(args.question, mode=args.mode, top_k=args.top_k)
    print(
        json.dumps(
            {
                "mode": result.mode,
                "intent": result.intent,
                "vector_backend": result.vector_backend,
                "answer": result.answer,
                "graph_evidence": result.graph_evidence,
                "vector_hits": [hit.__dict__ for hit in result.vector_hits],
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()

