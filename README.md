# Course companion

The agent writes one practice question, a quoted answer and a source ID. Use `--course` for DAI6 lectures. The original workshop commands use fictional Scheldt Polytechnic regulations.

## Study the DAI6 lectures

Install Python 3.12, uv and Ollama. Start Ollama and pull the two models under [Start](#start). Run these commands from the project root. The checkout already includes the lectures and both embedding caches.

```bash
uv sync --locked --all-groups
uv run --locked python -m companion.agent --course "hybrid search and BM25"
uv run --locked python -m companion.baseline --deck agents-week-2 --slide 25 --slide 26 "hybrid search and BM25"
```

The [lecture folder](data/lectures/) contains 532 searchable slides from 14 decks. The shared `.lecture-embeddings.json` and `.embeddings.json` store the lecture and workshop vectors for `nomic-embed-text`. Keep that model setting to reuse them. Ollama still embeds each new search query and generates the question.

The agent searches the decks through `search_material` and reads individual slides with `get_slide`. The baseline sends the selected slides in one prompt. Omit the `--slide` options for a whole deck if it fits your model's context.

For `agents-week-2#slide-25`, open [Slide 25](data/lectures/agents-week-2.md#slide-25). The [source index](data/lectures/sources.json) identifies each file and extraction method. Check OCR passages against the original slide, especially diagrams and formulas.

Only refresh the material when the source changes. With the original slides in the sibling `slides/` directory, run `uv run --python 3.12 --script scripts/import_slides.py ../slides --deck agents-week-2` to update one deck. The next search embeds only missing or changed text. Docker builds exclude the lecture material and caches.

Both writers check that the answer quotes the cited slide. The lecture workflow has no independent verifier or question bank yet. Use a local model for the supplied materials.

## View the saved workshop results

Start with the [graphs](docs/GRAPHS.md) for the agent loop, grading and results. The [corrected scores](docs/runs/regraded.json) and [original results](docs/runs/eval_results.json) use the same [132 attempts](docs/runs/eval_rows.jsonl). The [failure analysis](docs/FAILURE_ANALYSIS.md) explains the grading change and links the six follow-up attempts.

To reproduce the corrected scores, install Python 3.12 and uv, then run these commands from the project root. Regrading reads the saved answers in memory and needs no Ollama server or API key.

```bash
uv sync --locked --all-groups
uv run --locked python -m companion.evaluate --regrade --rows docs/runs/eval_rows.jsonl --k 3
```

Both approaches should show 86% for pass@1, pass@3 and pass^3. The JSON summary gives the exact rates.

If Windows reports a hardlink error during setup, retry with `uv sync --locked --all-groups --link-mode copy`.

## Start

Install Python 3.12, uv and Ollama. Start Ollama and run these commands from the project root.

```bash
ollama pull qwen3:8b
ollama pull nomic-embed-text
uv sync --locked --all-groups
uv run --locked python -m companion.agent "how long is the internship"
```

Local defaults work without a configuration file. Both writers use temperature zero and disable Qwen3 reasoning through Ollama's `reasoning_effort` option. For custom settings, copy `.env.example` to `.env`. Keep credentials out of Git. Use only public or synthetic inputs with a remote provider.

## How the workshop agent works

```mermaid
flowchart LR
    A[Topic] --> B[Writer agent]
    B --> C[MCP client]
    C <--> D[Read-only MCP server]
    D --> E[Regulations and catalogue]
    B --> F[Validate question and evidence]
    F --> G[Question or rejection]
    A --> H[Single-prompt baseline]
    H --> F
```

The writer has six model calls and a 20,000 chat-token budget. It must read the cited section through `search_regulations` or `get_section`. A failed lookup or a catalogue result cannot establish a citation. The agent checks usage before executing tools or accepting the final reply.

The tools are `search_regulations`, `get_section`, `search_courses` and `get_course`. The client starts the server over stdio. Tool results are marked as data. The application rejects unsupported quotations, unrelated questions, links and unfamiliar codes before displaying a result.

### Follow a retake fee request

The [agent test](tests/test_agent.py) uses a scripted model and a real MCP server. Its two-step example shows how the writer accepts a citation. Tool time varies by run.

```text
Step 1 | 100 chat tokens so far
  -> get_section({"section_id": "retake-exams#retake-fee"})
  Result (0.06s): Retake exams are free of charge. A second registration for the same course in a later academic year costs the normal...
Step 2 | 150 chat tokens total | answer
  Accepted: the answer quotes the retrieved section retake-exams#retake-fee.
```

1. [agent.py](companion/agent.py) sends the topic and tool descriptions to the model. The first call uses 100 tokens and requests a section.
2. [mcp_server.py](companion/mcp_server.py) routes the call to [tools.py](companion/tools.py). The writer saves the returned section ID and sends the text back to the model.
3. The second call uses 50 more tokens. The writer checks the citation and [evidence.py](companion/evidence.py) checks the quotation before the CLI prints the question.

One step means one model call. Several tools can share that step and its cumulative token count. For `invalid_output`, the CLI prints `RAW MODEL REPLY` to help diagnose JSON or schema errors. Evaluation prints each check and its trace ID.

## Verify

```bash
uv run --locked pytest -q
uv run --locked python -m tests.smoke
```

The smoke check uses scripted replies with real MCP and MLflow. It checks a successful question, a blocked injection and a model failure. It reads all three traces back from SQLite. The files in `smoke-results/` are synthetic test evidence.

## Evaluate the workshop regulations

```bash
uv run --locked python -m companion.evaluate --mode both --k 3
uv run --locked mlflow ui --backend-store-uri sqlite:///mlflow.db
```

The full comparison runs 22 cases three times per approach. Use `--limit 1 --k 1` for a quick check. Each configuration has a directory under `runs/` with the configuration, attempt rows and summary. Repeating the same command resumes completed attempts. Use `--fresh` to start a separate run. The original rows are retained.

Each row records the case, attempt, outcome, checks, latency, token usage, tool trajectory and MLflow trace ID. Both writers stop with `usage_unavailable` when the provider omits the chat token total. Unknown counts are null. Each mean uses only known counts and reports how many attempts contributed. A blank search costs zero embedding tokens because it stops before the provider call.

Two code graders must pass. [Evidence](companion/evaluate.py) checks the schema, expected section, complete quoted sentences, case-specific topic and forbidden text. The final full stop is optional. [Answerability](companion/evidence.py) checks whether the answer supplies the type of fact requested. For example, a fee cannot answer a question about timing. Open questions still need human review.

Both writers apply the answerability check before display. They reject unfamiliar numbers and codes, with a limited exception for hypothetical marks from 0/20 to 20/20 when the source uses that scale. A correct paraphrase can fail the quotation rule.

`pass@1` averages all attempts. `pass@k` counts cases with at least one success. `pass^k` counts cases with every attempt successful. A rejected draft is a failed attempt even if some checks pass. Use the trace ID to inspect the model call, tool results and grading.

Add `--regrade` to the original evaluation command to rescore the current experiment in memory. Use `--rows` for a different configuration or an older file, for example `uv run --locked python -m companion.evaluate --regrade --rows eval_rows_run2.jsonl --k 3`. Missing files and empty selections raise errors. Rescoring cannot establish how the revised writer behaves.

The evaluator saves `eval_results.json` before flushing traces and logging summaries to MLflow. If either step fails, the console reports the error and the local summary is still available.

## Run with Docker Desktop

From the project root, build the image and regrade the saved attempts offline. The read-only mount supplies the evidence. The image includes the application and course data.

```bash
docker build -t course-companion .
docker run --rm --network none -v "./docs/runs:/evidence:ro" course-companion python -m companion.evaluate --regrade --rows /evidence/eval_rows.jsonl --k 3
```

For a live run, start Ollama on the host and pull both models from [Start](#start). Docker Desktop uses `host.docker.internal` to reach Ollama from the container.

```bash
docker run --rm -v "./runs/docker:/output" -w /output -e PYTHONPATH=/app -e LLM_BASE_URL=http://host.docker.internal:11434/v1 course-companion
```

The default command runs the agent once on each of the first two cases. The evaluator prints the experiment folder. Look under `runs/docker/runs/<fingerprint>/` for `eval_rows.jsonl` and `eval_results.json`. The host mount also preserves `runs/docker/mlflow.db` and the trace artifacts after the container exits.

The verified run withheld the retake-fee draft (`c01`) and accepted the internship answer (`c02`). A failed case is a grading result. MLflow may warn that Git metadata is unavailable in the image. Check the saved rows and trace IDs to confirm the run.

Repeating the command resumes the same experiment. To run both cases again, append `python -m companion.evaluate --mode agent --k 1 --limit 2 --fresh` after the image name.

## CI and delivery

GitHub Actions runs tests and the scripted smoke check, caches uv dependencies using `uv.lock`, and builds the container with a Buildx layer cache. A push of a `v*` tag delivers the tested image as a downloadable artifact. The container runs the evaluation against an external model server.

## Sources

The [threat model](docs/THREAT_MODEL.md) explains the trust boundaries. The [failure analysis](docs/FAILURE_ANALYSIS.md) links individual attempts to the fixes. The [procedure](docs/PROCEDURE.md) covers the live demo.

The project adapts the workshop model configuration and campus data, the Workshop 2 MCP client and server, the Workshop 2–3 hybrid retriever and the Workshop 3 evaluation approach. The regulations are exercise data, not institutional advice.
