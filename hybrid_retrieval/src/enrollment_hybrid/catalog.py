"""Catalog loading and preprocessing for hybrid enrollment QA."""

from __future__ import annotations

import csv
import json
import re
from dataclasses import dataclass, field
from pathlib import Path

COURSE_CODE_PATTERN = re.compile(r"\b([A-Z]{3,4})\s*[- ]?(\d{3,4}[A-Z]?)\b")


def canonical_course_code(subject: str, number: str) -> str:
    """Return a normalized course code representation."""
    return f"{subject.strip().upper()} {number.strip().upper()}"


def extract_course_codes(text: str) -> list[str]:
    """Extract normalized course codes from free text."""
    if not text:
        return []
    seen: set[str] = set()
    results: list[str] = []
    for subject, number in COURSE_CODE_PATTERN.findall(text.upper()):
        code = canonical_course_code(subject, number)
        if code not in seen:
            seen.add(code)
            results.append(code)
    return results


@dataclass
class CourseRecord:
    """Structured view of one course."""

    course_id: str
    code: str
    subject: str
    catalog_number: str
    title: str
    credits: float
    career: str
    prerequisite_text: str
    equivalent_courses: str
    description: str
    topics: list[str] = field(default_factory=list)


@dataclass
class ProgramProfile:
    """Curated planning view used for enrollment QA."""

    key: str
    name: str
    summary: str
    required_courses: list[str]
    recommended_courses: list[str]


@dataclass
class EnrollmentCatalog:
    """Combined course and planning-profile data."""

    courses: dict[str, CourseRecord]
    programs: dict[str, ProgramProfile]


def _load_descriptions(description_csv: Path) -> dict[str, str]:
    descriptions: dict[str, str] = {}
    with description_csv.open("r", encoding="utf-16", errors="ignore", newline="") as handle:
        reader = csv.reader(handle)
        next(reader, None)
        for row in reader:
            if len(row) < 2:
                continue
            descriptions[row[0].strip()] = row[1].strip()
    return descriptions


def _load_topics(topics_csv: Path) -> dict[str, list[str]]:
    topics_by_course: dict[str, list[str]] = {}
    with topics_csv.open("r", encoding="utf-8", errors="ignore", newline="") as handle:
        reader = csv.reader(handle)
        next(reader, None)
        for row in reader:
            if len(row) < 4:
                continue
            course_code = canonical_course_code(row[2], row[1])
            topics_by_course.setdefault(course_code, []).append(row[3].strip())
    return topics_by_course


def _load_programs(program_json: Path) -> dict[str, ProgramProfile]:
    payload = json.loads(program_json.read_text(encoding="utf-8"))
    return {
        item["key"]: ProgramProfile(
            key=item["key"],
            name=item["name"],
            summary=item["summary"],
            required_courses=item.get("required_courses", []),
            recommended_courses=item.get("recommended_courses", []),
        )
        for item in payload
    }


def load_enrollment_catalog(
    catalog_csv: str | Path,
    description_csv: str | Path,
    topics_csv: str | Path,
    program_json: str | Path,
    subject_filter: set[str] | None = None,
) -> EnrollmentCatalog:
    """Load the Concordia catalog and the curated program-planning layer."""
    catalog_path = Path(catalog_csv)
    description_path = Path(description_csv)
    topics_path = Path(topics_csv)
    program_path = Path(program_json)

    descriptions = _load_descriptions(description_path)
    topics_by_course = _load_topics(topics_path)
    programs = _load_programs(program_path)
    courses: dict[str, CourseRecord] = {}

    with catalog_path.open("r", encoding="utf-16", errors="ignore", newline="") as handle:
        reader = csv.reader(handle)
        next(reader, None)
        for row in reader:
            if len(row) < 10 or row[5] != "LEC":
                continue

            subject = row[1].strip().upper()
            if subject_filter and subject not in subject_filter:
                continue

            catalog_number = row[2].strip().upper()
            code = canonical_course_code(subject, catalog_number)
            course_id = row[0].strip()
            courses[code] = CourseRecord(
                course_id=course_id,
                code=code,
                subject=subject,
                catalog_number=catalog_number,
                title=row[3].strip(),
                credits=float(row[4]),
                career=row[8].strip(),
                prerequisite_text=row[7].strip(),
                equivalent_courses=row[9].strip(),
                description=descriptions.get(course_id, ""),
                topics=sorted(set(topics_by_course.get(code, []))),
            )

    return EnrollmentCatalog(courses=courses, programs=programs)

