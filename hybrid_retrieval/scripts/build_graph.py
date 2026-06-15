"""Build a Turtle export for the updated enrollment knowledge graph."""

from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from enrollment_hybrid.qa import EnrollmentAssistant


def main() -> None:
    assistant = EnrollmentAssistant.from_phase3_root(PROJECT_ROOT)
    output_path = PROJECT_ROOT / "artifacts" / "phase3_enrollment_graph.ttl"
    assistant.graph.serialize(output_path)
    print(output_path)


if __name__ == "__main__":
    main()

