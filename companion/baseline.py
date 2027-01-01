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

from companion.agent import EXPLANATIONS, print_outcome, strip_thinking, to_question
from companion.code_checks import failed_check
from companion.contracts import Question, Request
from companion.llm import MODEL, chat_options, get_client, parse_json
from companion.tools import ToolError, lecture_retriever, load_slides, search_material
from companion.writing_rules import WRITING_RULES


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
                 deck: str | None = None, slide_numbers: list[int] | None = None) -> BaselineResult:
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
        slides = {slide.id: slide for slide in search_material(request)}
        embedding_tokens = lecture_retriever().embedding_tokens
    else:
        slides = load_slides(deck)
    if slide_numbers:
        slide_ids = [f"{deck}#slide-{number}" for number in slide_numbers]
        if any(slide_id not in slides for slide_id in slide_ids):
            raise ToolError("Select slide numbers with searchable text in the chosen deck.")
        slides = {slide_id: slides[slide_id] for slide_id in slide_ids}
    slide_text = "\n\n".join(f"[{slide.id}]\n{slide.text}" for slide in slides.values())
    response = llm.chat.completions.create(
        model=model, temperature=0, **chat_options(model),
        messages=[{"role": "system", "content": f"{WRITING_RULES}\n\nSLIDES:\n{slide_text}"},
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
    draft = to_question(parse_json(content))
    # Preserve missing usage rather than interpreting it as free inference.
    token_counts = {"input_tokens": getattr(usage, "prompt_tokens", None),
                    "output_tokens": getattr(usage, "completion_tokens", None),
                    "embedding_tokens": embedding_tokens}
    if draft is None:
        return BaselineResult(None, tokens, seconds, "invalid_output", **token_counts)
    # Apply the same display checks to the baseline so both approaches face the same rules.
    slide = slides.get(draft.section_id)
    reason = (failed_check(draft, slide, request=request, slides_read=slides.values())
              if slide else "invalid_citation")
    if reason:
        return BaselineResult(None, tokens, seconds, reason, rejected=draft, **token_counts)
    return BaselineResult(draft, tokens, seconds, **token_counts)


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
        result = run_baseline(args.topic, deck=args.deck, slide_numbers=args.slide)
    except ToolError as err:
        sys.exit(str(err))
    except ValidationError:
        sys.exit("Enter a topic of 3 to 200 characters.")
    except OpenAIError as err:
        sys.exit(f"{type(err).__name__}: {err}\n{EXPLANATIONS['model_error']}")
    # The baseline has one step and no verifier.
    print_outcome(result, steps=1, success_message="This question passed our code checks.")
    if result.question is None:
        sys.exit(1)


if __name__ == "__main__":
    main()
