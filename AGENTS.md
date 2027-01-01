# AGENTS.md · guidance for coding agents

A study assistant for the DAI6 lectures. One agent writes a practice question from a slide, and a second agent checks it against that slide only. README.md explains the parts.

## Commands
- `uv sync --locked --all-groups` installs the dependencies.
- `uv run --locked pytest -q` and `uv run --locked python -m tests.smoke` run the tests without a model server.
- `uv run --locked python -m companion.agent` asks for a topic and gives one question.
- `uv run --locked python -m companion.evaluate` compares the agent with the baseline.
- `uv run --locked python -m companion.evaluate_retrieval` measures the search.
- `uv run --locked python -m companion.judge score` compares the judge with our own labels.

## Conventions
- Ask for approval before editing. Use English in chat, code and documentation.
- Write for ACS students: small functions, clear names, direct control flow, and short comments that say why.
- Write only the code and tests that the current step needs. Keep documentation short and to the point.
- Tools live in `companion/tools.py` and are exposed only through `companion/mcp_server.py`. Raise `ToolError` for mistakes the model can fix, because the model reads its message.
- Every tool result and hand-off uses a Pydantic model from `companion/contracts.py`.
- Tool results go to the model inside `<tool_output>` tags, through `spotlight()`.
- The command line shows step numbers, tokens, tool previews, the reason for stopping and the raw reply for invalid JSON.
- Tests use `tests/fakes.py` and never need a model server.
- Secrets stay in `.env`. New settings go in `.env.example`.

## Names
One word means one thing in the code, the documents and the output:

| Word | Meaning |
|---|---|
| request | What the student types |
| slide | One lecture slide, with an ID such as `agents-week-2#slide-4` |
| passage | One line or sentence of a slide |
| question | A practice question with its answer and slide ID |
| draft | A question that has not passed every check yet |
| decision | What the verifier decides about a draft |
| verdict | What the LLM judge thinks of a question |
| step | One model call |
| attempt | One try at one case |
| run | A whole evaluation |

- `llm` is the chat client, `model` is the name of a model, and `mcp_client` is our connection to the MCP server.
- A function that does something starts with a verb (`save_question`), and `load_` always reads a file. A yes/no function reads like a statement (`is_heading`). Any other function is named after what it returns (`rejection_reason`).
- A constant for a data file or folder ends in `_PATH`, and a prompt in `_PROMPT`.
- A test file is named after the module it tests. The result files of a run in `docs/runs/` start with its name, such as `final_run_rows.jsonl`.
- `section_id`, the tool names and the keys in saved results keep their names, because the model reads them and the final run used them. In those results `run` is the number of the attempt, counted from 0.

## Boundaries
- No tool with side effects without approval by a person and an update of docs/THREAT_MODEL.md.
- Do not edit the slide text in `data/lectures/` or our labels in `data/judge_labels.csv`.
- No slides in the Docker image.
- No evaluation numbers that `companion.evaluate` did not produce with a real model.
- The LLM judge never decides a pass or a fail. Its scores are reported together with its agreement with our labels.
- No personal data of other people to an external API.
