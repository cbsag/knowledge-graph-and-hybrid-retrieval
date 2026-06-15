"""Simple benchmark comparison for graph, vector, and hybrid retrieval."""

from __future__ import annotations

import json
from pathlib import Path

from .qa import EnrollmentAssistant


def load_benchmark(path: str | Path) -> list[dict[str, object]]:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def _score_answer(answer: str, expected_keywords: list[str]) -> bool:
    normalized = answer.lower()
    return all(keyword.lower() in normalized for keyword in expected_keywords)


def evaluate(assistant: EnrollmentAssistant, benchmark_items: list[dict[str, object]]) -> dict[str, object]:
    summary: dict[str, object] = {"results": []}
    mode_totals = {"graph": 0, "vector": 0, "hybrid": 0}

    for item in benchmark_items:
        question = str(item["question"])
        expected_keywords = list(item["expected_keywords"])
        per_item = {"question": question, "expected_keywords": expected_keywords, "modes": {}}

        for mode in ("graph", "vector", "hybrid"):
            result = assistant.answer(question, mode=mode)
            passed = _score_answer(result.answer, expected_keywords)
            per_item["modes"][mode] = {
                "passed": passed,
                "answer": result.answer,
                "vector_backend": result.vector_backend,
            }
            mode_totals[mode] += int(passed)

        summary["results"].append(per_item)

    total = len(benchmark_items) or 1
    summary["aggregate"] = {
        mode: {
            "passed": value,
            "accuracy": value / total,
        }
        for mode, value in mode_totals.items()
    }
    return summary

