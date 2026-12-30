# AGENTS.md · guidance for coding agents

## Project
A study assistant for DAI6 lectures and the fictional Scheldt Polytechnic workshop. Use the lecture tools for course questions. The saved comparison covers the workshop regulations. See README.md for the layout and docs/THREAT_MODEL.md for the security design.

## Workshop starting code
- Workshop 1 supplied the campus data, model setup, bounded tool loop and single-prompt comparison.
- Workshop 2 supplied the MCP server and client, section search and hybrid retrieval.
- Workshop 3 supplied repeated evaluation, tracing, attack cases and tool-output marking.
- Keep the model loop readable for students. Show step numbers, cumulative tokens, tool previews and the reason for stopping.
- Preserve grading checks and the raw reply for invalid JSON or schema errors.

## Commands
- `uv run --python 3.12 --script scripts/import_slides.py ../slides` refreshes the lecture files when the sources change.
- `uv run --locked python -m companion.agent` prompts for a topic, checks the bank and verifies against the slide.
- `uv run --locked python -m companion.evaluate --course` runs the lecture comparison. The baseline searches once with the request.
- `uv run --locked python -m companion.judge score` compares the judge with the hand labels.
- `uv run --locked python -m companion.retrieval_eval` measures lecture search.
- `uv run --locked python -m companion.agent --workshop "retake fee"` uses the fictional regulations.
- `uv sync --all-groups`: install dependencies from `uv.lock`
- `uv run pytest`: run the tests. They must pass without a model server.
- `uv run python -m companion.evaluate --mode both --k 3` runs the workshop evaluation.

## Conventions
- Ask for approval before editing. Use English in chat, code and documentation.
- Comment each meaningful code block in English. Explain what it does and why. Keep Markdown specific and concise.
- Keep each step lean: write only the code and tests the current step needs, and justify any new design choice in the README.
- Prefer the workshop's direct control flow. Add a helper only to remove duplication or make a step easier to follow.
- Tools live in `companion/tools.py` and are exposed only through `companion/mcp_server.py`. Raise `ToolError` for mistakes the model can fix; its message is what the model reads.
- Every model-facing result or hand-off uses a Pydantic model from `companion/contracts.py`.
- Tests must not need a model server. Use `tests/fakes.py` (`ScriptedLLM`, `FakeClient`).
- Tool results go to the model inside `<tool_output>` tags. Keep that in `spotlight()`; do not remove it.
- Keep secrets in `.env` only. Never commit `.env`. Document new settings in `.env.example`.
- Regulation text in `data/docs/` is the source of truth. Do not edit it to make a test pass.
- Reuse the shared `data/lectures/` files and both embedding caches. Keep original slides local. Check OCR text against the source before relying on it.
- The LLM judge must not decide a pass or a fail. Do not report its scores without the hand-label agreement.
- Never fill in or change `data/judge_labels.csv`. Only the students label pairs.

## Boundaries
- Do not add tools with side effects (booking, sending, writing to the catalogue) without a human approval step, and update docs/THREAT_MODEL.md first.
- Do not claim evaluation numbers that were not produced by `companion.evaluate` with a real model.
- Do not send personal data of other people to an external API.
