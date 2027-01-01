"""Typed contracts: every tool result and every hand-off between the agents uses one of these."""

from pydantic import BaseModel, ConfigDict, Field


class SectionHit(BaseModel):
    """One lecture slide: its ID, where it comes from and its text."""
    # A slide without text cannot support an answer.
    model_config = ConfigDict(str_strip_whitespace=True)
    id: str = Field(min_length=3)
    source: str = Field(min_length=1)
    text: str = Field(min_length=1)


class Request(BaseModel):
    """The topic that a student or the evaluation asks a question about."""
    # Trim before checking length so whitespace cannot stand in for a topic.
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    text: str = Field(min_length=3, max_length=200)


class Question(BaseModel):
    """One practice question with its answer and its slide. The writer hands it to the verifier,
    and the student gets it when the verifier agrees."""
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
    """What the verifier hands back: its decision and what the call cost."""

    accepted: bool
    # The slide lines the verifier chose, so a rejection can be explained from the trace.
    answer: str
    # Why the pair was rejected, in plain words. None when it was accepted.
    reason: str | None
    tokens: int | None
    input_tokens: int | None
    output_tokens: int | None
