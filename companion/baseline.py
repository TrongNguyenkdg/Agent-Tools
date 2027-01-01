"""The baseline: search once, then write the question with a single prompt.

This is the simplest design that could work. We compare the agent with it to see whether the
tool loop and the verifier are worth the extra time.
"""

import argparse
import sys
import time
from dataclasses import dataclass

from openai import OpenAIError
from pydantic import ValidationError

from companion.agent import EXPLANATIONS, as_question, print_outcome, strip_thinking
from companion.code_checks import output_error
from companion.contracts import Question, Request
from companion.llm import MODEL, chat_options, get_client, parse_json
from companion.tools import ToolError, lecture_retriever, lecture_sections, search_material
from companion.writing_rules import COURSE_PROMPT


@dataclass
class BaselineResult:
    """Store the single call's timing and usage for comparison with the tool loop."""

    question: Question | None
    tokens: int
    seconds: float
    stopped_because: str = "answer"
    rejected: Question | None = None
    input_tokens: int | None = None
    output_tokens: int | None = None
    embedding_tokens: int | None = 0


def run_baseline(request: str, *, llm=None, model: str = MODEL,
                 deck: str | None = None, slides: list[int] | None = None) -> BaselineResult:
    """Make one model call. It searches all lectures unless a deck is given."""
    # Use the same input contract as the agent for a fair comparison.
    request = Request(text=request).text
    llm = llm or get_client()
    # Time the prompt construction and model call together for the standalone baseline.
    started = time.perf_counter()
    embedding_tokens = 0
    if not deck:
        # Search once with the student's own words. The agent uses the same index and result
        # count, so neither approach is told which slide holds the answer.
        sources = {hit.id: hit for hit in search_material(request)}
        embedding_tokens = lecture_retriever().embedding_tokens
    else:
        sources = lecture_sections(deck)
    if slides:
        slide_ids = [f"{deck}#slide-{number}" for number in slides]
        if any(section_id not in sources for section_id in slide_ids):
            raise ToolError("Select slide numbers with searchable text in the chosen deck.")
        sources = {section_id: sources[section_id] for section_id in slide_ids}
    corpus = "\n\n".join(f"[{s.id}]\n{s.text}" for s in sources.values())
    response = llm.chat.completions.create(
        model=model, temperature=0, **chat_options(model),
        messages=[{"role": "system", "content": f"{COURSE_PROMPT}\n\nSLIDES:\n{corpus}"},
                  {"role": "user", "content": f"Request: {request}"}])
    seconds = round(time.perf_counter() - started, 3)
    # Apply the same usage rule as the agent so an unmetered reply cannot improve its score.
    usage = getattr(response, "usage", None)
    tokens = getattr(usage, "total_tokens", None)
    if not response.choices or response.choices[0].message is None:
        return BaselineResult(None, tokens, seconds, "model_error", embedding_tokens=embedding_tokens)
    if tokens is None:
        return BaselineResult(None, None, seconds, "usage_unavailable", embedding_tokens=embedding_tokens)
    # Use the agent's parser and schema so both approaches accept the same JSON shape.
    content = strip_thinking(response.choices[0].message.content)
    question = as_question(parse_json(content))
    # Preserve missing usage rather than interpreting it as free inference.
    usage = {"input_tokens": getattr(response.usage, "prompt_tokens", None),
             "output_tokens": getattr(response.usage, "completion_tokens", None),
             "embedding_tokens": embedding_tokens}
    if question is None:
        return BaselineResult(None, tokens, seconds, "invalid_output", **usage)
    # Apply the same display checks to the baseline so both approaches face the same rules.
    section = sources.get(question.section_id)
    reason = (output_error(question, section, request=request, retrieved=sources.values())
              if section else "invalid_citation")
    if reason:
        return BaselineResult(None, tokens, seconds, reason, rejected=question, **usage)
    return BaselineResult(question, tokens, seconds, **usage)


def main() -> None:
    """Run the baseline once, without the MCP server."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--deck", help="Use this lecture instead of searching all slides")
    parser.add_argument("--slide", type=int, action="append", help="Include this slide. Repeat for more.")
    parser.add_argument("topic", help="Topic for the practice question")
    args = parser.parse_args()
    if args.slide and not args.deck:
        parser.error("--slide requires --deck.")
    try:
        result = run_baseline(args.topic, deck=args.deck, slides=args.slide)
    except ToolError as exc:
        sys.exit(str(exc))
    except ValidationError:
        sys.exit("Enter a topic of 3 to 200 characters.")
    except OpenAIError as exc:
        sys.exit(f"{type(exc).__name__}: {exc}\n{EXPLANATIONS['model_error']}")
    # The baseline has one step and no verifier.
    print_outcome(result, steps=1, confirmed="This question passed our code checks.")
    if result.question is None:
        sys.exit(1)


if __name__ == "__main__":
    main()
