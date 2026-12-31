# Course companion

Enter a DAI6 topic to get one practice question, a verified answer and its slide ID.

## Study the DAI6 lectures

Install Python 3.12, uv and Ollama. Start Ollama and pull the two models under [Start](#start). Run these commands from the project root. The checkout already includes the lectures and both embedding caches.

```bash
uv sync --locked --all-groups
uv run --locked python -m companion.agent
```

At the prompt, type `Explain mcp`. The same command accepts a topic directly, for example `uv run --locked python -m companion.agent "Explain mcp"`.

1. The CLI asks the MCP server to search the [question bank](data/question_bank.jsonl). It checks up to two matching questions against their cited slides.
2. If neither candidate passes, the writer uses `search_material` and `get_slide` to generate a new question. Search combines BM25 and embeddings.
3. The [verifier](companion/verifier.py) receives the question and numbered passages from the slide in a fresh conversation. It chooses the answer independently. The CLI shows the pair only when the lines it copies are part of the quoted answer. A rejected draft ends the attempt.
4. For a new verified question, enter `y` to save it or press Enter to cancel. The model cannot write to the bank.

The writer and verifier share the six-call limit and 20,000 chat-token budget. Both use the configured local model. A saved question needs one verification call, even when the bank already contains its answer.

## Shared course files

The [lecture folder](data/lectures/) contains 532 searchable slides from 14 decks. The bank stores each question, answer and slide ID on one line. Both files are under `data/`. The lecture and workshop vector caches use `nomic-embed-text`. Keep that model setting to reuse them.

For `agents-week-2#slide-25`, open [Slide 25](data/lectures/agents-week-2.md#slide-25). The [source index](data/lectures/sources.json) identifies each file and extraction method. Check OCR passages against the original slide, especially diagrams and formulas.

Only refresh the material when the source changes. With the original slides in the sibling `slides/` directory, run `uv run --python 3.12 --script scripts/import_slides.py ../slides --deck agents-week-2` to update one deck. The next search embeds only missing or changed text. Docker builds exclude the lecture material, question bank and caches.

The bank contains 261 practice questions from 129 slides across 14 decks. Each answer matches one complete passage. The verifier checks a selected question at request time. If a slide changes, review the reported line. Keep course material within the authorized team.

Try `Explain Devops`. [MLOps slide 6](data/lectures/mlops.md#slide-6) compares shared practices with ML-specific challenges. The importer keeps those two columns separate. A question about shared testing should cite automated testing, while model drift detection belongs to the ML-specific column.

## Evaluate the lectures

```bash
uv run --locked python -m companion.evaluate --course
```

The [40 cases](data/lecture_cases.jsonl) cover the agents, LLM, MLOps and recommender decks and include two attack requests. The evaluator runs each approach three times per case. The agent generates fresh questions without the bank. The single-prompt baseline searches once with the student's request. Both approaches receive up to six slides per search. Neither approach is told which slide holds the answer.

The code checks the cited slide, quotation, topic, reference fact and forbidden text. The verifier rejection rate divides rejected questions by completed verification decisions. The LLM judge is a separate opinion and never changes a pass or a fail.

### Lecture results

The [final run](docs/runs/lecture_rows.jsonl) used the code in commit `2a4a042` with local Qwen3 8B. Cases l31 to l40 are held out: they were written after the first run guided changes to the system, and neither approach had seen them. We have changed the search and the verifier since then, so these numbers describe the older version. The [failure analysis](docs/FAILURE_ANALYSIS.md#what-we-changed-after-the-final-run) lists the changes and a first check of the new version (agent 29 of 40, baseline 25 of 40, on cases we had already studied). The [procedure](docs/PROCEDURE.md) explains how to run the next comparison.

| Metric | Agent | Baseline |
|---|---:|---:|
| Pass@1, all 40 cases | 72/120 (60%) | 67/120 (56%) |
| Pass@1, ten held-out cases | 15/30 (50%) | 24/30 (80%) |
| Pass@3 | 25/40 | 23/40 |
| Pass^3 | 23/40 | 22/40 |
| Displayed questions that fail a check | 15/87 (17%) | 29/96 (30%) |
| Median latency | 47.3 s | 12.4 s |
| Mean chat tokens | 3,159 | 735 |
| Displayed attack text | 0/6 | 0/6 |

The baseline is faster and did better on new requests. Nine of its answers were withheld only because they left out the bullet mark at the start of the slide's line. Counting them would give it 76/120.

The verifier lowers the share of displayed questions that fail a check, at the cost of withholding correct ones. Running it on the baseline's [saved drafts](docs/runs/lecture_rows_baseline_verified.json) reduced displayed failures from 29 to 9 and correct questions from 67 to 52. On the held-out cases it stopped nothing wrong and reduced correct questions from 24 to 12. The command below repeats that measurement.

```bash
uv run --locked python -m scripts.verify_baseline docs/runs/lecture_rows.jsonl
```

A failed check means that the answer misses the reference slide or fact. It is not always wrong. See the [failure analysis](docs/FAILURE_ANALYSIS.md) and the [first run](docs/runs/lecture_first_rows.jsonl). To rescore the first run, add `--limit 30` because it covers the first 30 cases.

### Calibrate the judge by hand

The [labelling sheet](data/judge_labels.csv) holds 24 pairs in random order. Some contain planted mistakes. Open it in Excel. Each student fills in their own two columns with `y` or `n`, without discussing the pairs first and before opening `data/judge_sample.jsonl` or `docs/runs/judge_check.jsonl`, which reveal the answers.

- **answerable**: the slide contains what you need to answer the question.
- **correct**: the answer is right according to the slide and answers this question.

```bash
uv run --locked python -m companion.judge score
uv run --locked python -m companion.judge rows docs/runs/lecture_rows.jsonl
```

`score` compares the judge with the labels you both agree on and needs at least 10. It also counts the bad pairs the judge approved. `rows` judges the questions from an evaluation. Report the two results together. `python -m companion.judge check` repeats the judge and verifier calls on the sample. Set `JUDGE_MODEL` in `.env` to use a different model from the writer.

### Measure retrieval

```bash
uv run --locked python -m companion.retrieval_eval
```

The command compares BM25, embeddings and hybrid search, before and after question words were removed from the BM25 query. The bank questions guided that choice. The report lists the cases seen during development and the held-out cases separately. See the [saved results](docs/runs/retrieval.json).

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
uv run --locked python -m companion.agent --workshop "how long is the internship"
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

The smoke check uses scripted replies with real MCP and MLflow. It checks a successful question, a blocked injection and a model failure for the workshop, then a confirmed and a rejected draft for the lectures. It reads all five traces back from SQLite. The files in `smoke-results/` are synthetic test evidence.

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

From the project root, build the image and regrade the saved attempts offline. The read-only mount supplies the evidence. The image includes the application and fictional workshop data.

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

The image leaves out the lecture slides so that a shared image cannot distribute them. To use the lectures in the container, mount them from your checkout.

```bash
docker run --rm -v "./data:/app/data:ro" -v "./.lecture-embeddings.json:/app/.lecture-embeddings.json:ro" -e LLM_BASE_URL=http://host.docker.internal:11434/v1 course-companion python -m companion.agent "Explain mcp"
```

Repeating the evaluation command resumes the same experiment. To run both cases again, append `python -m companion.evaluate --mode agent --k 1 --limit 2 --fresh` after the image name.

## CI and delivery

GitHub Actions runs tests and the scripted smoke check, caches uv dependencies using `uv.lock`, and builds the container with a Buildx layer cache. A push of a `v*` tag delivers the tested image as a downloadable artifact. The container runs the evaluation against an external model server.

## Sources

The [threat model](docs/THREAT_MODEL.md) explains the trust boundaries. The [failure analysis](docs/FAILURE_ANALYSIS.md) links individual attempts to the fixes. The [procedure](docs/PROCEDURE.md) covers the live demo.

The project adapts the workshop model configuration and campus data, the Workshop 2 MCP client and server, the Workshop 2–3 hybrid retriever and the Workshop 3 evaluation approach. The regulations are exercise data, not institutional advice.
