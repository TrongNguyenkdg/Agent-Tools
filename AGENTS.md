# AGENTS.md · guidance for coding agents

## Project
A study assistant for the fictional Scheldt Polytechnic. A writer agent uses an MCP server to search the regulations and writes one practice question. Code-based graders check the result; the evaluation compares the agent with a single-prompt baseline. See README.md for the layout and THREAT_MODEL.md for the security design.

## Commands
- `uv sync --all-groups`: install dependencies from `uv.lock`
- `uv run pytest`: run the tests. They must pass without a model server.
- `uv run python -m companion.agent "<topic>"`: run the agent (needs a model)
- `uv run python -m companion.evaluate --mode both --k 3`: run the evaluation (needs a model)

## Conventions
- Keep each step lean: write only the code and tests the current step needs, and justify any new design choice in the README.
- Tools live in `companion/tools.py` and are exposed only through `companion/mcp_server.py`. Raise `ToolError` for mistakes the model can fix; its message is what the model reads.
- Every model-facing result or hand-off uses a Pydantic model from `companion/contracts.py`.
- Tests must not need a model server. Use `tests/fakes.py` (`ScriptedLLM`, `FakeClient`).
- Tool results go to the model inside `<tool_output>` tags. Keep that in `spotlight()`; do not remove it.
- Keep secrets in `.env` only. Never commit `.env`. Document new settings in `.env.example`.
- Regulation text in `data/docs/` is the source of truth. Do not edit it to make a test pass.
- Do not add a grader that calls the model without calibrating it on hand-labelled cases first.

## Boundaries
- Do not add tools with side effects (booking, sending, writing to the catalogue) without a human approval step, and update THREAT_MODEL.md first.
- Do not claim evaluation numbers that were not produced by `companion.evaluate` with a real model.
- Do not send personal data of other people to an external API.
