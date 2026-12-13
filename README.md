# Course companion · DAI6 agent project

A study assistant for the fictional Scheldt Polytechnic. Given a topic, a writer agent searches the study regulations through its own MCP server, reads the relevant section, and writes one practice question with its expected answer. Every result is graded with code, and the evaluation compares the agent with a single-prompt baseline.

## Run

```bash
cp .env.example .env              # check LLM_BASE_URL and LLM_MODEL
uv sync --all-groups              # first time only; uses uv.lock
uv run pytest                     # 44 tests, no model server needed
```

With a local model (`ollama pull qwen3:8b` and `ollama pull nomic-embed-text`):

```bash
uv run python -m companion.agent "retake fee"                  # one question, from the agent
uv run python -m companion.evaluate --mode both --k 3          # agent vs baseline, 22 cases x 3 runs
uv run mlflow ui --backend-store-uri sqlite:///mlflow.db       # view the runs (http://localhost:5000)
uv run mcp dev companion/mcp_server.py                         # the MCP server in the Inspector
```

Docker (extra credit, not yet built in this environment): see `Dockerfile`. The model runs on the host, so set `LLM_BASE_URL` to the host address.

## How it works

```
request ──> writer agent (companion/agent.py)
              │  loop: model decides which tool to call; limits: 6 steps, 20k tokens
              ▼
          MCP client ──stdio──> MCP server (companion/mcp_server.py)
                                  search_regulations · get_section · search_courses · get_course
                                  └─ companion/tools.py (plain Python, typed results)
              ▼
          Question (validated) ──> grader (companion/evaluate.py, code only)
```

The baseline (`companion/baseline.py`) puts every regulation section in one prompt and makes one call. The evaluation runs both on the same cases.

## Layout

```
companion/
  agent.py        writer agent: loop, limits, trajectory, tool-output marking
  mcp_server.py   the four tools as an MCP server
  tools.py        the tools as plain Python functions
  contracts.py    Pydantic models: Request, Question, section and course results
  baseline.py     one prompt with all sections in context
  evaluate.py     harness: k runs per case, four code checks, pass@1, pass@k, pass^k, MLflow
  retrieval.py    regulations chunked per section; BM25, dense and hybrid search
  llm.py          model and embedding settings (any OpenAI-compatible provider)
  campus.py       course catalogue functions
  generator.py    fixed pipeline: one question per section (kept as an earlier design)
  verifier.py     fixed pipeline: answers from the source only
  pipeline.py     runs generator and verifier over all sections
data/
  courses.json, rooms.json      the catalogue
  docs/                         the ten regulation documents
  qa.jsonl                      20 retrieval questions (workshop 2)
  eval_cases.jsonl              22 evaluation cases: 20 ordinary, 2 attacks
tests/                          pytest: tools, MCP over stdio, agent loop, grading, pipeline, retrieval
THREAT_MODEL.md                 threats, defences, what is still open
```

## What was reused from the workshops

| Part | Source | Change |
|---|---|---|
| `llm.py` | workshops 1 to 3 | adds the embedding model |
| `campus.py` | workshops 1 to 3 | keeps the two course functions only |
| `retrieval.py` | workshop 3 `rag.py` | the forum folder is removed; the embedding cache path is passed in |
| `mcp_server.py` | workshop 2 `campus_server.py` | our own tools and error handling; the workshop's MCP API |
| `agent.py` | workshop 2 `mcp_agent.py` loop | adds limits, trajectory, validation and tool-output marking |
| `evaluate.py` | workshop 3 `eval.py` | our four code checks and pass^k instead of an LLM judge |
| `data/` | workshops 1 to 3 | regulations copied with bare file names, which the chunk IDs depend on |

## Status

- **Done and tested offline:** tools, MCP server over stdio, agent loop with limits and error handling, grading, pass@k and pass^k, the baseline, the fixed pipeline, retrieval.
- **Written but not yet run with a model:** the agent's answers, the evaluation numbers, and the attack results. The model server is not available in the environment where this was built, so these numbers are not in the report yet.
- **Not built here:** the Docker image and the GitHub Actions workflow. Docker was not running in this environment, and the CI file has not been run on GitHub.
- **Not included:** an LLM judge. The four checks are all code-based, so the judge calibration step is not needed. If we add a judge later, it needs at least 10 hand-labelled cases.

## Design choices

- **The MCP server is the only way the agent reaches the data.** Other hosts can use the same tools, and the agent is tested through the real protocol.
- **`get_section` reads the text without loading the embedding model**, so the server starts and the tests run without Ollama.
- **Four code checks, not a judge.** Each one is simple to explain: the section exists and is the expected one, the answer's key words appear in that section, no forbidden text appears, and the output is valid.
- **The verifier never sees the expected answer**, so a question is only accepted when the source supports it.
- **A baseline with the same cases.** The brief asks us to show that the agent beats a simpler design, or to explain why it is still the better choice.
- **MLflow logs to a local SQLite file** because the file-based store is deprecated in MLflow 3.
