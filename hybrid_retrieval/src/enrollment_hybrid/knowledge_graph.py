"""RDF/SPARQL layer for the enrollment QA update."""

from __future__ import annotations

from pathlib import Path

from rdflib import Graph, Literal, Namespace, URIRef
from rdflib.namespace import RDF, XSD

from .catalog import EnrollmentCatalog, extract_course_codes

ENROLL = Namespace("http://example.org/enrollment/")


def _slugify(value: str) -> str:
    return value.strip().replace(" ", "_").replace("/", "_")


def _escape(value: str) -> str:
    return value.replace("\\", "\\\\").replace('"', '\\"')


class EnrollmentKnowledgeGraph:
    """Knowledge graph wrapper with RDF construction and SPARQL helpers."""

    def __init__(self, graph: Graph) -> None:
        self.graph = graph

    @classmethod
    def from_catalog(cls, catalog: EnrollmentCatalog) -> "EnrollmentKnowledgeGraph":
        graph = Graph()
        graph.bind("enroll", ENROLL)

        for course in catalog.courses.values():
            course_uri = URIRef(f"{ENROLL}course/{_slugify(course.code)}")
            graph.add((course_uri, RDF.type, ENROLL.Course))
            graph.add((course_uri, ENROLL.code, Literal(course.code)))
            graph.add((course_uri, ENROLL.subject, Literal(course.subject)))
            graph.add((course_uri, ENROLL.catalogNumber, Literal(course.catalog_number)))
            graph.add((course_uri, ENROLL.title, Literal(course.title)))
            graph.add((course_uri, ENROLL.credits, Literal(course.credits, datatype=XSD.decimal)))
            graph.add((course_uri, ENROLL.career, Literal(course.career)))
            graph.add((course_uri, ENROLL.prerequisiteText, Literal(course.prerequisite_text)))
            graph.add((course_uri, ENROLL.description, Literal(course.description)))

            for topic in course.topics:
                graph.add((course_uri, ENROLL.coversTopic, Literal(topic)))

            for prerequisite_code in extract_course_codes(course.prerequisite_text):
                prerequisite_uri = URIRef(f"{ENROLL}course/{_slugify(prerequisite_code)}")
                graph.add((course_uri, ENROLL.hasPrerequisite, prerequisite_uri))
                graph.add((prerequisite_uri, ENROLL.code, Literal(prerequisite_code)))

        for program in catalog.programs.values():
            program_uri = URIRef(f"{ENROLL}program/{_slugify(program.key)}")
            graph.add((program_uri, RDF.type, ENROLL.ProgramProfile))
            graph.add((program_uri, ENROLL.programKey, Literal(program.key)))
            graph.add((program_uri, ENROLL.programName, Literal(program.name)))
            graph.add((program_uri, ENROLL.summary, Literal(program.summary)))

            for course_code in program.required_courses:
                course_uri = URIRef(f"{ENROLL}course/{_slugify(course_code)}")
                graph.add((program_uri, ENROLL.requiredCourse, course_uri))

            for course_code in program.recommended_courses:
                course_uri = URIRef(f"{ENROLL}course/{_slugify(course_code)}")
                graph.add((program_uri, ENROLL.recommendedCourse, course_uri))

        return cls(graph)

    def serialize(self, output_path: str | Path) -> None:
        target = Path(output_path)
        target.parent.mkdir(parents=True, exist_ok=True)
        self.graph.serialize(destination=str(target), format="turtle")

    def _query_literals(self, sparql: str, variable: str) -> list[str]:
        return [str(row[variable]) for row in self.graph.query(sparql)]

    def query_credits(self, course_code: str) -> float | None:
        sparql = f"""
        PREFIX enroll: <{ENROLL}>
        SELECT ?credits WHERE {{
          ?course enroll:code "{_escape(course_code)}" ;
                  enroll:credits ?credits .
        }}
        """
        values = self._query_literals(sparql, "credits")
        return float(values[0]) if values else None

    def query_prerequisites(self, course_code: str) -> list[str]:
        sparql = f"""
        PREFIX enroll: <{ENROLL}>
        SELECT DISTINCT ?code WHERE {{
          ?course enroll:code "{_escape(course_code)}" ;
                  enroll:hasPrerequisite ?prereq .
          ?prereq enroll:code ?code .
        }}
        ORDER BY ?code
        """
        return self._query_literals(sparql, "code")

    def query_prerequisite_text(self, course_code: str) -> str | None:
        sparql = f"""
        PREFIX enroll: <{ENROLL}>
        SELECT ?text WHERE {{
          ?course enroll:code "{_escape(course_code)}" ;
                  enroll:prerequisiteText ?text .
        }}
        """
        values = self._query_literals(sparql, "text")
        return values[0] if values else None

    def query_description(self, course_code: str) -> str | None:
        sparql = f"""
        PREFIX enroll: <{ENROLL}>
        SELECT ?desc WHERE {{
          ?course enroll:code "{_escape(course_code)}" ;
                  enroll:description ?desc .
        }}
        """
        values = self._query_literals(sparql, "desc")
        return values[0] if values else None

    def query_topics(self, course_code: str) -> list[str]:
        sparql = f"""
        PREFIX enroll: <{ENROLL}>
        SELECT DISTINCT ?topic WHERE {{
          ?course enroll:code "{_escape(course_code)}" ;
                  enroll:coversTopic ?topic .
        }}
        ORDER BY ?topic
        """
        return self._query_literals(sparql, "topic")

    def query_program_courses(self, program_query: str) -> list[str]:
        sparql = f"""
        PREFIX enroll: <{ENROLL}>
        SELECT DISTINCT ?code WHERE {{
          ?program enroll:programName ?name ;
                   enroll:requiredCourse ?course .
          ?course enroll:code ?code .
          FILTER(CONTAINS(LCASE(STR(?name)), LCASE("{_escape(program_query)}")))
        }}
        ORDER BY ?code
        """
        return self._query_literals(sparql, "code")

    def query_programs_for_course(self, course_code: str) -> list[str]:
        sparql = f"""
        PREFIX enroll: <{ENROLL}>
        SELECT DISTINCT ?name WHERE {{
          ?program enroll:programName ?name ;
                   enroll:requiredCourse ?course .
          ?course enroll:code "{_escape(course_code)}" .
        }}
        ORDER BY ?name
        """
        return self._query_literals(sparql, "name")

