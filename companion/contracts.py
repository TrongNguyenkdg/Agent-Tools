"""Typed contracts: every tool result and every hand-off from the agent to the harness uses one of these."""

from pydantic import BaseModel, ConfigDict, Field


class SectionHit(BaseModel):
    # A missing body is only a search preview and cannot support an answer.
    model_config = ConfigDict(str_strip_whitespace=True)
    id: str = Field(min_length=3)
    source: str = Field(min_length=1)
    text: str = Field(min_length=1)


class CourseSummary(BaseModel):
    """Keep search hits short so the model can choose a course without loading every detail."""

    code: str
    name: str
    ects: int
    year: int
    semester: int
    lecturer: str


class CourseDetail(CourseSummary):
    """Add assessment and prerequisite details only for a specific course lookup."""

    description: str
    exam: str
    prerequisites: list[str]


class Request(BaseModel):
    """What a student or the harness asks the companion to write a question about."""
    # Trim before checking length so whitespace cannot stand in for a topic.
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    text: str = Field(min_length=3, max_length=200)


class Question(BaseModel):
    """What the agent hands back: one practice question, its expected answer, and its source."""
    # Reject unexpected fields instead of silently discarding part of the model reply.
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    question: str = Field(min_length=10, max_length=400)
    answer: str = Field(min_length=1, max_length=600)
    section_id: str = Field(min_length=3)


class Verdict(BaseModel):
    """The judge's opinion of one question and answer pair, kept apart from the code grades."""

    answerable: bool
    correct: bool
    reason: str = Field(max_length=600)


class Verification(BaseModel):
    """Keep the independent decision and its cost together for the agent and evaluator."""

    accepted: bool
    # The slide lines the verifier chose, so a rejection can be explained from the trace.
    answer: str
    # Why the pair was rejected, in plain words. None when it was accepted.
    reason: str | None
    tokens: int | None
    input_tokens: int | None
    output_tokens: int | None
