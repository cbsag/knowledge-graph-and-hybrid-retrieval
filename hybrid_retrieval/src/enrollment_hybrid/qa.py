"""Question answering modes for graph, vector, and hybrid retrieval."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from .catalog import EnrollmentCatalog, canonical_course_code, extract_course_codes, load_enrollment_catalog
from .knowledge_graph import EnrollmentKnowledgeGraph
from .vector_index import EnrollmentVectorIndex, RetrievalHit

COURSE_QUERY_PATTERN = re.compile(r"\b([A-Z]{3,4})\s*[- ]?(\d{3,4}[A-Z]?)\b", re.IGNORECASE)


@dataclass
class QAResult:
    """User-facing answer payload."""

    mode: str
    intent: str | None
    answer: str
    vector_backend: str
    graph_evidence: list[str]
    vector_hits: list[RetrievalHit]


class EnrollmentAssistant:
    """Unified retrieval interface over course graph and semantic index."""

    def __init__(
        self,
        catalog: EnrollmentCatalog,
        graph: EnrollmentKnowledgeGraph,
        vector_index: EnrollmentVectorIndex,
    ) -> None:
        self.catalog = catalog
        self.graph = graph
        self.vector_index = vector_index

    @classmethod
    def from_phase3_root(cls, phase3_root: str | Path) -> "EnrollmentAssistant":
        root = Path(phase3_root)
        dataset_root = root.parent / "sparql_chatbot_pipeline" / "Datasets"
        catalog = load_enrollment_catalog(
            dataset_root / "CU_SR_OPEN_DATA_CATALOG.csv",
            dataset_root / "CU_SR_OPEN_DATA_CATALOG_DESC.csv",
            dataset_root / "Topic_Details.csv",
            root / "data" / "program_profiles.json",
            subject_filter={"COMP", "SOEN", "ENCS"},
        )
        graph = EnrollmentKnowledgeGraph.from_catalog(catalog)
        vector_index = EnrollmentVectorIndex.from_catalog(catalog)
        return cls(catalog, graph, vector_index)

    def _extract_course(self, question: str) -> str | None:
        match = COURSE_QUERY_PATTERN.search(question)
        if not match:
            return None
        return canonical_course_code(match.group(1), match.group(2))

    def _match_program(self, question: str) -> str | None:
        lowered = question.lower()
        for program in self.catalog.programs.values():
            if program.name.lower() in lowered or program.key.lower() in lowered:
                return program.name
        if "bachelor of computer science" in lowered:
            return "Bachelor of Computer Science"
        if "master of computer science" in lowered:
            return "Master of Computer Science"
        return None

    def _detect_intent(self, question: str) -> tuple[str | None, str | None, str | None]:
        lowered = question.lower()
        course_code = self._extract_course(question)
        program_name = self._match_program(question)

        if course_code and ("prereq" in lowered or "pre requis" in lowered or "pre-requis" in lowered):
            return "course_prerequisites", course_code, None
        if course_code and "credit" in lowered:
            return "course_credits", course_code, None
        if course_code and ("topic" in lowered or "cover" in lowered):
            return "course_topics", course_code, None
        if course_code and ("description" in lowered or "about" in lowered or "what is" in lowered):
            return "course_description", course_code, None
        if program_name and ("required" in lowered or "core" in lowered or "planning view" in lowered):
            return "program_courses", None, program_name
        if course_code and "which planning view" in lowered:
            return "course_programs", course_code, None
        if course_code and "which program" in lowered:
            return "course_programs", course_code, None
        return None, course_code, program_name

    def _graph_answer(self, question: str) -> tuple[str | None, str, list[str]]:
        intent, course_code, program_name = self._detect_intent(question)
        evidence: list[str] = []

        if intent == "course_prerequisites" and course_code:
            prerequisites = self.graph.query_prerequisites(course_code)
            prerequisite_text = self.graph.query_prerequisite_text(course_code) or ""
            evidence.extend(prerequisites)
            if prerequisites:
                answer = f"{course_code} has extracted prerequisite links to: {', '.join(prerequisites)}."
            else:
                answer = f"I did not extract structured prerequisite course codes for {course_code}."
            if prerequisite_text:
                answer += f" Raw prerequisite text: {prerequisite_text}"
            return intent, answer, evidence

        if intent == "course_credits" and course_code:
            credits = self.graph.query_credits(course_code)
            if credits is None:
                return intent, f"I could not find the credit value for {course_code}.", evidence
            evidence.append(str(credits))
            return intent, f"{course_code} is worth {credits:.1f} credits.", evidence

        if intent == "course_topics" and course_code:
            topics = self.graph.query_topics(course_code)
            evidence.extend(topics)
            if topics:
                return intent, f"{course_code} is linked to topics such as {', '.join(topics[:8])}.", evidence
            return intent, f"I could not find topic annotations for {course_code}.", evidence

        if intent == "course_description" and course_code:
            description = self.graph.query_description(course_code)
            if description:
                evidence.append(description)
                return intent, f"{course_code}: {description}", evidence
            return intent, f"I could not find a description for {course_code}.", evidence

        if intent == "program_courses" and program_name:
            program_courses = self.graph.query_program_courses(program_name)
            evidence.extend(program_courses)
            if program_courses:
                return intent, f"{program_name} includes courses such as {', '.join(program_courses)}.", evidence
            return intent, f"I could not find required courses for {program_name}.", evidence

        if intent == "course_programs" and course_code:
            programs = self.graph.query_programs_for_course(course_code)
            evidence.extend(programs)
            if programs:
                return intent, f"{course_code} appears in these planning views: {', '.join(programs)}.", evidence
            return intent, f"I could not find a planning view linked to {course_code}.", evidence

        return None, "", evidence

    def _vector_answer(self, question: str, top_k: int) -> tuple[str, list[RetrievalHit]]:
        hits = self.vector_index.search(question, top_k=top_k)
        if not hits:
            return "I could not retrieve a strong semantic match for that question.", hits

        lines = ["Top semantic matches:"]
        for hit in hits:
            lines.append(f"- {hit.title} [{hit.source_type}] score={hit.score:.3f}")
        return "\n".join(lines), hits

    def answer(self, question: str, mode: str = "hybrid", top_k: int = 3) -> QAResult:
        graph_intent, graph_answer, graph_evidence = self._graph_answer(question)

        if mode == "graph":
            final_answer = graph_answer or "I could not route this question to a direct graph query."
            return QAResult(mode, graph_intent, final_answer, self.vector_index.backend, graph_evidence, [])

        vector_answer, vector_hits = self._vector_answer(question, top_k=top_k)
        if mode == "vector":
            return QAResult(mode, None, vector_answer, self.vector_index.backend, [], vector_hits)

        if graph_answer:
            answer = graph_answer
            if vector_hits:
                answer += "\n\nRelated semantic evidence:\n"
                for hit in vector_hits:
                    answer += f"- {hit.title} [{hit.source_type}] score={hit.score:.3f}\n"
            return QAResult(mode, graph_intent, answer.strip(), self.vector_index.backend, graph_evidence, vector_hits)

        return QAResult(mode, None, vector_answer, self.vector_index.backend, [], vector_hits)
