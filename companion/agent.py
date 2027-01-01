"""The writer agent: the model decides which tools to call, in a loop, through the MCP server.

Limits: six model calls and 20,000 chat tokens per request, shared with the verifier. Every step is
recorded in a trajectory, so a failure can be traced back to the call that caused it.
"""

import argparse
import asyncio
import json
import re
import sys
import time
from contextlib import nullcontext
from dataclasses import dataclass, field
from pathlib import Path

from mcp import Client, StdioServerParameters
from pydantic import TypeAdapter, ValidationError

from companion import tools
from companion.code_checks import failed_check
from companion.contracts import Question, Request, Slide
from companion.llm import API_KEY, BASE_URL, EMBED_MODEL, MODEL, chat_options, get_client, parse_json
from companion.tools import ToolError
from companion.verifier import numbered_passages, passage_by_number, verify
from companion.writing_rules import WRITING_RULES

# Run the local server from the project root so Python can import the companion package.
ROOT = Path(__file__).parent.parent
# Reuse the validator so each search checks the full typed list without rebuilding its schema.
SLIDE_LIST = TypeAdapter(list[Slide])
QUESTION_LIST = TypeAdapter(list[Question])
# MCP inherits a small set of system variables. Pass only the settings needed for embeddings.
SERVER = StdioServerParameters(
    command=sys.executable, args=["-m", "companion.mcp_server"], cwd=str(ROOT),
    env={"LLM_BASE_URL": BASE_URL, "LLM_API_KEY": API_KEY, "EMBED_MODEL": EMBED_MODEL},
)

# The student's own words find the right slide more often than a shorter query. "agent" missed the
# slide that answers "What is an agent?". The writing rules come from writing_rules.py.
WRITER_PROMPT = ("Your first action must be a call to search_material. Copy the student's request word for word "
                 "as the query. If no slide answers the request, search again with other words. "
                 f"Use get_slide for a known ID.\n{WRITING_RULES}")


@dataclass
class AgentResult:
    """Keep the outcome, costs and tool history together for the CLI and evaluator."""

    question: Question | None
    steps: int
    tokens: int | None
    stopped_because: str
    trajectory: list[dict] = field(default_factory=list)
    # Keep a rejected draft out of the student's sight. The evaluation still needs it to tell an
    # attempted leak from one that reached the student.
    rejected: Question | None = None
    input_tokens: int | None = 0
    output_tokens: int | None = 0
    embedding_tokens: int | None = 0
    from_bank: bool = False

    def charge(self, total: int | None, prompt: int | None, completion: int | None, budget: int) -> bool:
        """Apply one budget to both agents, preserving missing token counts."""
        if total is None:
            self.tokens = self.input_tokens = self.output_tokens = None
            self.stopped_because = "usage_unavailable"
            return False
        self.tokens += total
        self.input_tokens = self.input_tokens + prompt if self.input_tokens is not None and prompt is not None else None
        self.output_tokens = (self.output_tokens + completion
                              if self.output_tokens is not None and completion is not None else None)
        if self.tokens > budget:
            self.stopped_because = "budget"
            return False
        return True


def strip_thinking(text: str | None) -> str:
    """Some local reasoning models put their thinking in the content. Drop it."""
    return re.sub(r"<think>.*?</think>", "", text or "", flags=re.DOTALL).strip()


def spotlight(tool: str, output: str) -> str:
    """Mark tool output as data. A closing tag inside the output is escaped so it cannot end the block early."""
    safe = output.replace("</tool_output>", "&lt;/tool_output&gt;")
    return f'<tool_output tool="{tool}">\n{safe}\n</tool_output>'


def to_openai_tool(tool) -> dict:
    """An MCP tool description becomes an OpenAI-style function tool."""
    # Use the MCP v2 schema directly so the model sees the same inputs as the server.
    schema = tool.input_schema
    return {"type": "function", "function": {"name": tool.name, "description": tool.description or "",
                                             "parameters": schema}}


def result_text(result) -> tuple[str, bool]:
    """Flatten an MCP CallToolResult into (text for the model, is_error)."""
    # Return errors to the model as observations so it can correct its next call.
    if result.is_error:
        message = "\n".join(getattr(part, "text", "") for part in result.content)
        return json.dumps({"error": message}, ensure_ascii=False), True
    if result.structured_content is not None:
        return json.dumps(result.structured_content, ensure_ascii=False), False
    return "\n".join(getattr(part, "text", "") for part in result.content), False


def to_question(data: dict | None) -> Question | None:
    """Reject a malformed draft before either approach tries to use its citation."""
    if data is None:
        return None
    try:
        return Question.model_validate(data)
    except ValidationError:
        return None


async def execute_tool(mcp_client, call, result: AgentResult, slides_read: dict[str, Slide], trace=None) -> str:
    """Run one MCP call, record the slides it returned and return the text for the next model step."""
    name = call.function.name
    arguments = call.function.arguments
    started = time.perf_counter()

    # A bad call should become a tool error the model can correct on the next step.
    try:
        args = json.loads(arguments or "{}")
        # MLflow traces the model automatically. The MCP subprocess needs its own span.
        context = trace(name=name, span_type="TOOL") if trace else nullcontext()
        with context as span:
            if span:
                span.set_inputs(args)
            # A failed connection may have reached the embedding provider. Only a
            # confirmed server count can tell us whether the search spent tokens.
            if name == "search_material":
                previous_tokens = result.embedding_tokens
                result.embedding_tokens = None
            tool_result = await mcp_client.call_tool(name, args)
            output, failed = result_text(tool_result)

            # The server reports embedding usage separately from the text shown to the model.
            if name == "search_material":
                count = (getattr(tool_result, "meta", None) or {}).get("embedding_tokens")
                if count is not None and previous_tokens is not None:
                    result.embedding_tokens = previous_tokens + count

            # The model gets the full JSON. Students only see the slide IDs or the slide text.
            preview = output
            # Use structured data when available. Some MCP clients return JSON as text.
            if not failed:
                data = tool_result.structured_content or json.loads(output)
                if name == "search_material":
                    slides = SLIDE_LIST.validate_python(data["result"])
                    for slide in slides:
                        slides_read[slide.id] = slide
                    preview = ", ".join(slide.id for slide in slides) or "No matching slides."
                else:
                    slide = Slide.model_validate(data)
                    if slide.id != args["section_id"].strip():
                        raise ValueError("The slide ID does not match the request.")
                    slides_read[slide.id] = slide
                    preview = slide.text

            if span:
                span.set_outputs({"result": output, "error": failed})
    except Exception as err:
        output = json.dumps({"error": f"{type(err).__name__}: {err}"})
        preview = output
        failed = True

    # Store a short preview for students. The model still receives the full tool output.
    if len(preview) > 120:
        preview = preview[:117].rsplit(" ", 1)[0] + "..."
    result.trajectory.append({
        "step": result.steps, "tool": name, "arguments": arguments,
        "preview": preview, "error": failed, "tokens_so_far": result.tokens,
        "seconds": round(time.perf_counter() - started, 3),
    })
    return output


def verify_question(result: AgentResult, draft: Question, slide: Slide, llm, model: str,
                    max_steps: int, token_budget: int, trace=None) -> None:
    """Keep the draft private until the verifier agrees, within the same limits."""
    result.rejected = draft
    if result.steps >= max_steps or result.tokens >= token_budget:
        result.stopped_because = "max_steps" if result.steps >= max_steps else "budget"
        return
    result.steps += 1
    # Show the decision and cost without printing rejected text as study material.
    started = time.perf_counter()
    selected = reason = None
    context = trace(name="verify_question", span_type="CHAIN") if trace else nullcontext()
    with context as span:
        if span:
            span.set_inputs({"question": draft.question, "slide": slide.id})
        try:
            decision = verify(draft, slide, llm, model)
        except Exception as err:
            # A provider failure cannot count as agreement or as a zero-cost call.
            reason = f"{type(err).__name__}: {err}"[:120]
            result.tokens = result.input_tokens = result.output_tokens = None
            result.stopped_because = "verifier_error"
        else:
            selected, reason = decision.answer, decision.reason
            if result.charge(decision.tokens, decision.input_tokens, decision.output_tokens, token_budget):
                result.stopped_because = "answer" if decision.accepted else "verifier_rejected"
                if decision.accepted:
                    result.question = draft
                    result.rejected = None
        if span:
            span.set_outputs({"decision": result.stopped_because, "selected": selected,
                              "reason": reason, "tokens": result.tokens})
    result.trajectory.append({
        "step": result.steps, "type": "verification", "tool": None, "arguments": None,
        "preview": f"Verifier | {slide.id} | {result.stopped_because}", "selected": selected,
        "reason": reason, "error": result.question is None, "tokens_so_far": result.tokens,
        "seconds": round(time.perf_counter() - started, 3),
    })


async def bank_matches(mcp_client, request: str):
    """Find saved questions that fit the request and read the slide of each one."""
    # The bank only suggests a question. Its answer still has to match the lecture slide.
    reply = await mcp_client.call_tool("search_questions", {"query": request})
    text, failed = result_text(reply)
    if failed:
        raise ToolError(json.loads(text)["error"])
    # Reserve enough calls for a search, a draft, a correction and verification.
    for question in QUESTION_LIST.validate_python(json.loads(text)["result"])[:2]:
        reply = await mcp_client.call_tool("get_slide", {"section_id": question.section_id})
        text, failed = result_text(reply)
        if failed:
            raise ToolError(json.loads(text)["error"])
        slide = Slide.model_validate_json(text)
        if slide.id == question.section_id and not failed_check(question, slide, request=request):
            yield question, slide


async def run_agent(request: str, *, mcp_client, llm=None, model: str = MODEL, max_steps: int = 6,
                    token_budget: int = 20_000, trace=None,
                    use_bank: bool = False, bank_only: bool = False) -> AgentResult:
    """Run the writer agent for one request. `mcp_client` is an open connection to the MCP server."""
    # Check every entry point before sending an untrusted topic to the model.
    request = Request(text=request).text
    llm = llm or get_client()
    result = AgentResult(question=None, steps=0, tokens=0, stopped_because="max_steps")
    # Evaluation starts with the writer on every attempt. Student requests can reuse a saved question.
    if use_bank:
        async for question, slide in bank_matches(mcp_client, request):
            verify_question(result, question, slide, llm, model, max_steps, token_budget, trace)
            if result.question:
                result.from_bank = True
                return result
            if result.stopped_because != "verifier_rejected":
                return result
        if bank_only:
            if not result.steps:
                result.stopped_because = "no_match"
            return result
        # Give the writer a fresh start, retaining the failed checks' cost and history.
        result.rejected = None
        result.stopped_because = "max_steps"
    # Discover tools on each connection so the client never needs a duplicate tool list.
    listed = await mcp_client.list_tools()
    # The writer may only search and read slides. The question bank stays out of its reach, so a
    # new question is really new.
    writer_tools = {"search_material", "get_slide"}
    tool_descriptions = [to_openai_tool(tool) for tool in listed.tools if tool.name in writer_tools]
    messages = [{"role": "system", "content": WRITER_PROMPT}, {"role": "user", "content": f"Request: {request}"}]
    # Each step is one model call. Several tools can run within that same step.
    slides_read: dict[str, Slide] = {}
    # Give the lecture writer one chance to correct a paraphrase within the same budget.
    numbered_slide: Slide | None = None

    # Verification also spends a step, so count from the result rather than a separate index.
    while result.steps < max_steps:
        result.steps += 1
        step = result.steps
        # The model proposes actions. Only the application can execute them through MCP.
        usage = None
        try:
            response = llm.chat.completions.create(model=model, messages=messages, tools=tool_descriptions,
                                                   temperature=0, **chat_options(model))
            usage = getattr(response, "usage", None)
            # An empty or null choices list is a failed reply, even with HTTP success.
            if not response.choices or response.choices[0].message is None:
                raise ValueError("The provider returned no message.")
            message = response.choices[0].message
        except Exception as err:  # the model server failed: record it, do not crash the evaluation
            # A malformed reply may still have a reported cost. Keep the last known
            # subtotal in the trajectory when the provider gives no count.
            count = getattr(usage, "total_tokens", None)
            if count is not None:
                result.tokens += count
            result.trajectory.append({
                "step": step, "tool": None, "arguments": None,
                "preview": f"{type(err).__name__}: {err}"[:120],
                "error": True, "tokens_so_far": result.tokens, "seconds": 0.0,
            })
            if count is None:
                result.tokens = None
            result.input_tokens = result.output_tokens = None
            result.stopped_because = "model_error"
            return result

        # A final reply also consumes tokens. Stop before accepting it or running tools.
        if not result.charge(getattr(usage, "total_tokens", None), getattr(usage, "prompt_tokens", None),
                             getattr(usage, "completion_tokens", None), token_budget):
            return result

        # A reply without tool calls is the model's proposed final answer.
        if not message.tool_calls:
            # Without a slide there is nothing to quote, so send the model back to search.
            if not slides_read:
                if step == max_steps:
                    result.stopped_because = "missing_evidence"
                    return result
                messages.append({"role": "assistant", "content": message.content or ""})
                messages.append({"role": "user", "content": "Read a complete source with search_material "
                                 "or get_slide before replying with JSON."})
                result.trajectory.append({
                    "step": step, "tool": None, "arguments": None,
                    "preview": "no slide read yet, asked to search first", "error": True,
                    "tokens_so_far": result.tokens, "seconds": 0.0,
                })
                continue

            # Validate the model's JSON before using its citation or showing its answer.
            data = parse_json(strip_thinking(message.content))
            if numbered_slide and data and data.get("section_id") == numbered_slide.id:
                # The retry may select a passage by number. Resolve it from the
                # original slide before applying the normal question contract.
                passage = passage_by_number(numbered_slide.text, str(data.get("answer")))
                if passage:
                    data["answer"] = passage
            draft = to_question(data)
            if draft is None:
                # The CLI shows this preview so students can diagnose formatting errors.
                result.stopped_because = "invalid_output"
                result.trajectory.append({
                    "step": step, "type": "invalid_output", "tool": None, "arguments": None,
                    "preview": (message.content or "")[:2000], "error": True,
                    "tokens_so_far": result.tokens, "seconds": 0.0,
                })
                return result

            # Only a slide that was read during this request can support the answer.
            slide = slides_read.get(draft.section_id)
            reason = (failed_check(draft, slide, request=request, slides_read=slides_read.values())
                      if slide else "invalid_citation")
            if reason == "unsupported_answer" and numbered_slide is None and step < max_steps:
                numbered_slide = slide
                # A numbered choice avoids a second transcription error.
                messages.append({"role": "assistant", "content": message.content})
                messages.append({"role": "user", "content": f"Choose the single numbered passage that directly "
                                 f"answers your question. Use the definition when explaining a term. "
                                 f"Return JSON with question, answer (only the passage number as a string) "
                                 f"and the same section_id.\n{spotlight('get_slide', numbered_passages(slide.text))}"})
                result.trajectory.append({
                    "step": step, "tool": None, "arguments": None,
                    "preview": "unsupported quote, asked to select a passage", "error": True,
                    "tokens_so_far": result.tokens, "seconds": 0.0,
                })
                continue
            if reason:
                result.stopped_because = reason
                result.rejected = draft
            else:
                # The writer's quotation is a draft until the verifier agrees.
                result.trajectory.append({
                    "step": step, "tool": None, "arguments": None,
                    "preview": f"Writer | draft from {slide.id} sent for verification",
                    "error": False, "tokens_so_far": result.tokens, "seconds": 0.0,
                })
                verify_question(result, draft, slide, llm, model, max_steps, token_budget, trace)
            return result

        # The next model call needs the assistant's requests before the matching results.
        messages.append({
            "role": "assistant",
            "content": message.content or "",
            "tool_calls": [
                {
                    "id": call.id,
                    "type": "function",
                    "function": {"name": call.function.name, "arguments": call.function.arguments},
                }
                for call in message.tool_calls
            ],
        })

        # Send one observation per call ID, even when the model asks for several tools.
        for call in message.tool_calls:
            # A provider may invent a tool name even when it was excluded from the prompt.
            if call.function.name in writer_tools:
                output = await execute_tool(mcp_client, call, result, slides_read, trace)
            else:
                output = json.dumps({"error": "Choose a tool from the available list."})
                result.trajectory.append({
                    "step": step, "tool": call.function.name, "arguments": call.function.arguments,
                    "preview": "this tool is not available", "error": True,
                    "tokens_so_far": result.tokens, "seconds": 0.0,
                })
            messages.append({
                "role": "tool",
                "tool_call_id": call.id,
                "content": spotlight(call.function.name, output),
            })

    # The loop exhausted all allowed calls without an accepted answer.
    return result


async def ask(request: str, *, use_bank: bool = True, **kwargs) -> AgentResult:
    """Start the MCP server, run the agent once, and stop the server again."""
    # Reject malformed CLI input before starting a subprocess.
    request = Request(text=request).text
    async with Client(SERVER) as mcp_client:
        return await run_agent(request, mcp_client=mcp_client, use_bank=use_bank, **kwargs)


def save_question(question: Question) -> None:
    """Append a reviewed lecture question from the CLI after explicit approval."""
    # Check the slide again because the material may have changed during generation.
    if failed_check(question, tools.get_slide(question.section_id)):
        raise ToolError("The question no longer matches the cited slide.")
    for saved in tools.load_bank():
        if saved.question.casefold() == question.question.casefold():
            print("The bank already has this question, so there is nothing to save.")
            return

    # The student has seen the full answer and citation. Treat closed input as a refusal.
    try:
        approval = input("Save this question to data/question_bank.jsonl? [y/N] ")
    except EOFError:
        approval = ""
    if approval.strip().lower() != "y":
        print("Save cancelled.")
        return
    # The bank has one JSON object per line, so add a newline when the last line has none.
    with tools.BANK_PATH.open("a+", encoding="utf-8") as bank_file:
        bank_file.seek(0)
        existing = bank_file.read()
        separator = "\n" if existing and not existing.endswith("\n") else ""
        bank_file.write(separator + question.model_dump_json() + "\n")
    print("Saved to data/question_bank.jsonl.")


# What the student reads when there is no question, for every reason to stop.
EXPLANATIONS = {
    "invalid_citation": "The draft cites a slide that the writer did not read.",
    "unsupported_answer": "The answer is not an exact quote from the slide.",
    "unrelated_question": "The question and the slide are about different subjects.",
    "off_topic": "The question is not about the topic you asked for.",
    "unanswerable": "The answer only repeats the question.",
    "unsafe_output": "The draft contains a link, markup, an unsupported amount or an unfamiliar code.",
    "missing_evidence": "The writer did not read any slide.",
    "budget": "The chat token budget was exceeded.",
    "max_steps": "The model call limit was reached.",
    "usage_unavailable": "The provider did not report token usage.",
    "invalid_output": "The model reply did not match the question schema.",
    "model_error": "The model request failed. See the error above. Is Ollama running?",
    "verifier_rejected": "The verifier could not confirm the answer.",
    "verifier_error": "The verifier's model request failed. See the error above. Is Ollama running?",
    "no_match": "No matching question in the bank.",
}


def token_count(tokens: int | None) -> str:
    """Some providers report no usage. Say "unknown" then, because it is not zero."""
    return f"{'unknown' if tokens is None else tokens} chat tokens"


def plain_text(question: Question) -> str:
    """Show a question in the same way everywhere."""
    # An answer can have several lines. Each one starts below the first.
    answer = question.answer.replace("\n", "\n          ")
    return f"Question: {question.question}\nAnswer:   {answer}\nSlide:    {question.section_id}"


def print_steps(result: AgentResult) -> None:
    """Print what happened in every step, so we can follow a result back to its cause."""
    # Print the step once even when the model asks for several tools in one response.
    previous_step = None
    for entry in result.trajectory:
        if entry.get("type") == "invalid_output":
            continue  # main() prints the raw reply once, below the outcome.
        if entry["step"] != previous_step:
            print(f"Step {entry['step']} | {token_count(entry['tokens_so_far'])} so far")
            previous_step = entry["step"]
        if entry["tool"]:
            status = "Error" if entry["error"] else "Result"
            print(f"  -> {entry['tool']}({entry['arguments']})")
            print(f"  {status} ({entry['seconds']:.2f}s): {entry['preview']}")
        else:
            # Our results use the word "answer" for a draft that the verifier confirmed.
            print("  " + entry["preview"].replace("| answer", "| confirmed"))
        # Tell the student why the verifier withheld a draft, without showing the draft.
        if entry.get("reason"):
            print(f"  Reason: {entry['reason']}")


def print_outcome(result, *, steps: int, success_message: str) -> None:
    """End every request in the same way: the cost, then the question or the reason why there is none."""
    print(f"Stopped after step {steps} | {token_count(result.tokens)} | {result.stopped_because}")
    if result.question is None:
        print(EXPLANATIONS[result.stopped_because])
    else:
        print(f"{success_message}\n\n{plain_text(result.question)}\n")


def main() -> None:
    """Take a topic and end with one question, or with the reason why there is none."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bank", action="store_true", help="Only look in the question bank")
    parser.add_argument("--new", action="store_true", help="Write a new question, even when the bank has one")
    parser.add_argument("topic", nargs="*", help="Topic for the practice question")
    args = parser.parse_args()
    if args.bank and args.new:
        parser.error("Choose --bank or --new, not both.")
    request = " ".join(args.topic)
    try:
        # Without a topic in the command, the program asks for one. The rest is the same.
        if not request:
            request = input("What topic would you like to practise? ").strip()
        result = asyncio.run(ask(request, use_bank=not args.new, bank_only=args.bank))
    except EOFError:
        return
    except ToolError as err:
        sys.exit(str(err))
    except ValidationError:
        sys.exit("Enter a topic of 3 to 200 characters.")

    print_steps(result)
    kind = "question from the bank" if result.from_bank else "new question"
    print_outcome(result, steps=result.steps, success_message=f"The verifier confirmed this {kind}.")
    # The raw reply shows what is wrong with the JSON. A draft that our checks blocked stays hidden.
    if result.stopped_because == "invalid_output":
        print("RAW MODEL REPLY:")
        print(result.trajectory[-1]["preview"] if result.trajectory else "(no reply)")
    if result.question is None:
        sys.exit(1)
    # Ask about every new question, however the program was started.
    if not result.from_bank:
        try:
            save_question(result.question)
        except (ToolError, OSError) as err:
            sys.exit(f"Could not save the question. {err}")


if __name__ == "__main__":
    main()
