# AGENTS.md · guidance for coding agents

## Project
A study assistant for the DAI6 lectures. One agent writes a practice question from a slide, and a second agent checks it against that slide only. See README.md for the layout and docs/THREAT_MODEL.md for the security design.

## Workshop starting code
- Workshop 1 supplied the model setup, bounded tool loop and single-prompt comparison.
- Workshop 2 supplied the MCP server and client and hybrid retrieval.
- Workshop 3 supplied repeated evaluation, tracing, attack cases and tool-output marking.
- Keep the model loop readable for students. Show step numbers, cumulative tokens, tool previews and the reason for stopping.
- Preserve grading checks and the raw reply for invalid JSON or schema errors.

## Commands
- `uv run --python 3.12 --script scripts/import_slides.py ../slides` refreshes the lecture files when the sources change.
- `uv run --locked python -m companion.agent` prompts for a topic, checks the bank and verifies against the slide.
- `uv run --locked python -m companion.evaluate` compares the agent with the baseline, three attempts per case. The baseline searches once with the request.
- `uv run --script scripts/label_sheet.py make` creates an Excel labelling file per student, and `save` copies their labels into the CSV.
- `uv run --locked python -m companion.judge score` compares the judge with the hand labels.
- `uv run --locked python -m companion.retrieval_eval` measures lecture search.
- `uv sync --locked --all-groups` installs the dependencies from `uv.lock`.
- `uv run --locked pytest -q` runs the tests. They must pass without a model server.
- `uv run --locked python -m tests.smoke` runs a scripted evaluation with the real MCP server and MLflow.

## Conventions
- Ask for approval before editing. Use English in chat, code and documentation.
- Write for ACS students. Use small functions with clear names, and prefer readable steps over a clever one-liner.
- Comment each meaningful code block in English. Explain what it does and why, in plain words. Keep Markdown specific and concise.
- Keep each step lean: write only the code and tests the current step needs, and justify any new design choice in the README.
- Prefer the workshop's direct control flow. Add a helper only to remove duplication or make a step easier to follow.
- Tools live in `companion/tools.py` and are exposed only through `companion/mcp_server.py`. Raise `ToolError` for mistakes the model can fix; its message is what the model reads.
- Every model-facing result or hand-off uses a Pydantic model from `companion/contracts.py`.
- Tests must not need a model server. Use `tests/fakes.py` (`ScriptedLLM`, `FakeClient`).
- Tool results go to the model inside `<tool_output>` tags. Keep that in `spotlight()`; do not remove it.
- Keep secrets in `.env` only. Never commit `.env`. Document new settings in `.env.example`.
- The slide text in `data/lectures/` is the source of truth. Do not edit it to make a test pass.
- Reuse the shared `data/lectures/` files and `.lecture-embeddings.json`. The repository holds slide text, so it must be private. Never put slides in the Docker image. Keep original slides local. Check OCR text against the source before relying on it.
- The LLM judge must not decide a pass or a fail. Do not report its scores without the hand-label agreement.
- Never fill in or change `data/judge_labels.csv`. Only the students label pairs.

## Boundaries
- Do not add tools with side effects (sending, booking, writing to the question bank) without a human approval step, and update docs/THREAT_MODEL.md first.
- Do not claim evaluation numbers that were not produced by `companion.evaluate` with a real model.
- Do not send personal data of other people to an external API.
