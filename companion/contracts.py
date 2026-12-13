"""Typed contracts: every tool result and every hand-off from the agent to the harness uses one of these."""

from pydantic import BaseModel, Field


class SectionHit(BaseModel):
    id: str            # "retake-exams#retake-fee"
    source: str        # "Retake exams > Retake fee"
    text: str


class CourseSummary(BaseModel):
    code: str
    name: str
    ects: int
    year: int
    semester: int
    lecturer: str


class CourseDetail(CourseSummary):
    description: str
    exam: str
    prerequisites: list[str]


class Request(BaseModel):
    """What a student or the harness asks the companion to write a question about."""
    text: str = Field(min_length=3, max_length=200)


class Question(BaseModel):
    """What the agent hands back: one practice question, its expected answer, and its source."""
    question: str = Field(min_length=10, max_length=400)
    answer: str = Field(min_length=1, max_length=600)
    section_id: str = Field(min_length=3)