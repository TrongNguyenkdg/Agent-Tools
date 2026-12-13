"""Step 2: write a question per section, keep only the ones the verifier agrees with."""

from dataclasses import dataclass, field

from companion.generator import Draft, generate_question
from companion.llm import MODEL
from companion.retrieval import Chunk
from companion.verifier import verify


@dataclass
class Report:
    sections: int = 0
    unparsed: int = 0
    rejected: int = 0
    accepted: list[Draft] = field(default_factory=list)

    @property
    def rejection_rate(self) -> float:
        """Share of the parsed questions the verifier rejected. Reported in the evaluation."""
        parsed = len(self.accepted) + self.rejected
        return self.rejected / parsed if parsed else 0.0


def build(chunks: list[Chunk], client, model: str = MODEL) -> Report:
    report = Report()
    for chunk in chunks:
        report.sections += 1
        draft = generate_question(chunk, client, model)
        if draft is None:
            report.unparsed += 1
        elif verify(draft, chunk, client, model):
            report.accepted.append(draft)
        else:
            report.rejected += 1
    return report
