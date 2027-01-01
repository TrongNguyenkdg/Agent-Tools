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

## Boundaries
- No tool with side effects without approval by a person and an update of docs/THREAT_MODEL.md.
- Do not edit the slide text in `data/lectures/` or our labels in `data/judge_labels.csv`.
- No slides in the Docker image.
- No evaluation numbers that `companion.evaluate` did not produce with a real model.
- The LLM judge never decides a pass or a fail. Its scores are reported together with its agreement with our labels.
- No personal data of other people to an external API.
