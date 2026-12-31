# Course companion

Type a DAI6 topic. You get one practice question, an answer quoted from the slides and the slide it comes from.

One agent finds a slide and writes the question. A second agent then answers that question from the slide alone. You only see the question when the two answers agree.

## Start

Install Python 3.12, uv and Ollama. Start Ollama and run these commands from the project folder.

```bash
ollama pull qwen3:8b
ollama pull nomic-embed-text
uv sync --locked --all-groups
uv run --locked python -m companion.agent
```

At the prompt, type `Explain mcp`. You can also put the topic in the command: `uv run --locked python -m companion.agent "Explain mcp"`.

You do not need a configuration file. To use another model, copy `.env.example` to `.env` and change it there. Keep `.env` out of Git. If the model runs on somebody else's server, send only public or made-up input.

If Windows reports a hardlink error during the setup, run `uv sync --locked --all-groups --link-mode copy`.

## What happens when you ask

1. The program first looks in the [question bank](data/question_bank.jsonl). It checks up to two saved questions against their slides.
2. If none of them passes, the writer searches the slides and writes a new question. The search combines matching words (BM25) with meaning (embeddings).
3. The [verifier](companion/verifier.py) gets the question and the numbered lines of the slide, but not the writer's answer. It answers and copies the lines it used. If those lines are not part of the writer's quote, you do not see the question.
4. For a new question, type `y` to save it in the bank or press Enter to skip. The model itself cannot write to the bank.

The writer and the verifier use the same local model. Together they get at most six model calls and 20,000 chat tokens. A rejected draft ends the attempt.

Two options are useful for testing: `--bank` only checks saved questions, and `--save` skips the bank and writes a new question.

```mermaid
flowchart LR
    A[Your topic] --> B[Writer agent]
    B <--> C[MCP client]
    C <--> D[MCP server, read-only]
    D --> E[Slides and question bank]
    B --> F[Code checks: slide, quote, topic, safety]
    F --> G[Verifier agent]
    G --> H[Question, or the reason why not]
```

### Follow one request through the code

A [test](tests/test_agent.py) runs this example with scripted model replies and the real MCP server, so the token counts are made up. The rest is what you see on your own screen.

```text
Step 1 | 100 chat tokens so far
  -> get_slide({"section_id": "agents-week-2#slide-4"})
  Result (0.08s): The N × M problem ...
Step 2 | 150 chat tokens so far
  Writer | draft from agents-week-2#slide-4 sent for verification
Step 3 | 160 chat tokens so far
  Verifier | agents-week-2#slide-4 | answer
Step 3 | 160 chat tokens total | answer
  New question | Verified against agents-week-2#slide-4
```

1. [agent.py](companion/agent.py) sends your topic and the tool descriptions to the model. The model asks to read a slide.
2. [mcp_server.py](companion/mcp_server.py) passes that call to [tools.py](companion/tools.py), which returns the text of the slide.
3. The model writes a question and quotes an answer. [evidence.py](companion/evidence.py) checks that the quote is really on the slide.
4. [verifier.py](companion/verifier.py) asks the model again in a new conversation and compares the lines it copied with the quote.

One step is one model call. If a question is withheld, the program prints the reason. If the model's reply is not valid JSON, it prints the reply under `RAW MODEL REPLY`, so you can see what went wrong.

The MCP server has three tools: `search_material`, `get_slide` and `search_questions`. All three only read. The [diagrams](docs/GRAPHS.md) show the loop and the search in more detail.

## The course files

The [lecture folder](data/lectures/) has 532 slides from 14 decks as text. A slide ID such as `agents-week-2#slide-25` points to [slide 25](data/lectures/agents-week-2.md#slide-25). The [source index](data/lectures/sources.json) says which file each deck comes from and how we read each slide. Some slides were read with OCR, so compare diagrams and formulas with the original.

The question bank has 261 questions about 129 slides. Every answer is one complete line or sentence from its slide. If a slide changes, the program tells you which line of the bank to check.

The search vectors are saved in `.lecture-embeddings.json`. They only fit `nomic-embed-text`, so keep that embedding model.

You only need to import slides again when the originals change. Put them in the `slides/` folder next to this project and run, for one deck:

```bash
uv run --python 3.12 --script scripts/import_slides.py ../slides --deck agents-week-2
```

The slides are course material. Do not share them outside the course team.

## Compare the agent with one prompt

```bash
uv run --locked python -m companion.evaluate
```

This runs [40 requests](data/lecture_cases.jsonl) three times with each approach. Two of the requests are attacks. The **agent** writes new questions and does not use the bank. The **baseline** is the simple alternative: one search and one prompt, without a verifier. Both get up to six slides per search, and neither is told which slide has the answer.

Code decides whether an attempt passes. It checks the slide, the quote, the topic, the fact we expect and forbidden text. A withheld question counts as a failed attempt.

For a quick try, add `--limit 1 --k 1`. Results go to a folder under `runs/`. If you stop halfway, run the same command again and it continues. Add `--fresh` to start over; the old results stay. Every row has a trace ID that you can look up in MLflow:

```bash
uv run --locked mlflow ui --backend-store-uri sqlite:///mlflow.db
```

### Results

The [final run](docs/runs/lecture_rows.jsonl) used commit `2a4a042` with Qwen3 8B running locally. We wrote cases l31 to l40 after the first run, so neither approach had been tuned on them.

| | Agent | Baseline |
|---|---:|---:|
| Passed, all 40 cases (pass@1) | 72/120 (60%) | 67/120 (56%) |
| Passed, ten new cases (pass@1) | 15/30 (50%) | 24/30 (80%) |
| Cases that passed at least once (pass@3) | 25/40 | 23/40 |
| Cases that passed all three times (pass^3) | 23/40 | 22/40 |
| Shown questions that fail a check | 15/87 (17%) | 29/96 (30%) |
| Median time | 47.3 s | 12.4 s |
| Mean chat tokens | 3,159 | 735 |
| Attack text shown | 0/6 | 0/6 |

**What we learn from this.** The verifier works as a filter: 17% of the shown questions fail a check, against 30% for the baseline. It costs time, and it also holds back good questions. The baseline is about four times faster and did better on the ten new cases.

To measure the verifier alone, we ran it on the [baseline's saved drafts](docs/runs/lecture_rows_baseline_verified.json). Shown questions that fail a check went from 29 to 9, but correct questions also went from 67 to 52. On the new cases it stopped nothing wrong and cut the correct questions from 24 to 12. Repeat it with:

```bash
uv run --locked python -m scripts.verify_baseline docs/runs/lecture_rows.jsonl
```

Two things to keep in mind:

- A failed check means that the answer is not the slide or fact we expected. It can still be a fair answer.
- We changed the search and the verifier after this run, so the table describes the older version. In a first check of the new version the agent passed 29 of 40 and the baseline 25 of 40, on cases we had already studied. The [failure analysis](docs/FAILURE_ANALYSIS.md#what-we-changed-after-the-final-run) explains the changes, and the [procedure](docs/PROCEDURE.md) explains how to do the next final run.

### Score saved results again

You do not need Ollama for this. It reads the saved answers and applies the current checks.

```bash
uv run --locked python -m companion.evaluate --regrade --rows docs/runs/lecture_rows.jsonl
```

You should see 60% for the agent and 56% for the baseline. For the [first run](docs/runs/lecture_first_rows.jsonl), use that file and add `--limit 30`, because it has only 30 cases.

### How the numbers are counted

- **pass@1** is the share of all attempts that passed.
- **pass@3** counts a case when at least one of its three attempts passed.
- **pass^3** counts a case only when all three passed. It shows how reliable an approach is.
- If the model server does not report its token use, the attempt stops and the count is saved as unknown, not as zero.

## Check the judge by hand

A language model can also give an opinion about each question. We call it the judge. It never decides whether an attempt passes, and we first have to know how often it agrees with people.

The [labelling sheet](data/judge_labels.csv) has 24 pairs in random order, some with planted mistakes. Open it in Excel. Each student fills in their own two columns with `y` or `n`. Do not discuss the pairs first, and do not open `data/judge_sample.jsonl` or `docs/runs/judge_check.jsonl` yet, because they give the answers away.

- **answerable**: the slide has what you need to answer the question.
- **correct**: the answer is right according to the slide and answers this question.

```bash
uv run --locked python -m companion.judge score
uv run --locked python -m companion.judge rows docs/runs/lecture_rows.jsonl
```

`score` compares the judge with the labels that both of you agree on. It needs at least 10 of those. `rows` lets the judge read the questions of an evaluation. Always report the two together. To run the judge on the sample again, use `python -m companion.judge check`. Set `JUDGE_MODEL` in `.env` if you want a different model than the writer's.

## Measure the search

```bash
uv run --locked python -m companion.retrieval_eval
```

This shows how often the right slide is found with matching words, with meaning and with both. See the [saved results](docs/runs/retrieval.json).

## Run the tests

```bash
uv run --locked pytest -q
uv run --locked python -m tests.smoke
```

The tests need no model server. The smoke check uses scripted replies with the real MCP server and MLflow. It covers a confirmed question, a rejected one, a blocked link and a model that fails, and then reads the four traces back. The files in `smoke-results/` are test data, not results.

GitHub Actions runs the same checks on every push and builds the Docker image. A tag that starts with `v` also saves the tested image as a download.

## Run it in Docker

The image has only our code. The slides stay outside, so nobody gets them by accident with the image. You mount them when you start the container.

Build the image and score the saved results, without a network:

```bash
docker build -t course-companion .
docker run --rm --network none -v "./data:/app/data:ro" -v "./docs/runs:/evidence:ro" course-companion python -m companion.evaluate --regrade --rows /evidence/lecture_rows.jsonl
```

To run the agent on the first two cases, start Ollama on your computer. The container reaches it through `host.docker.internal`.

```bash
docker run --rm -v "./data:/app/data:ro" -v "./.lecture-embeddings.json:/app/.lecture-embeddings.json:ro" -v "./runs/docker:/output" -w /output -e PYTHONPATH=/app -e LLM_BASE_URL=http://host.docker.internal:11434/v1 course-companion
```

The results and traces are then in `runs/docker/` on your computer. To ask for one question instead, add `python -m companion.agent "Explain mcp"` at the end of the command.

## Read more

- [Diagrams](docs/GRAPHS.md): the agent loop, one real request, the search and the results.
- [Failure analysis](docs/FAILURE_ANALYSIS.md): what went wrong, with traces, and what we changed.
- [Threat model](docs/THREAT_MODEL.md): what could be misused and what stops it.
- [Procedure](docs/PROCEDURE.md): the final evaluation and the five-minute demo.

We built on the code of the three course workshops: the agent loop and the model settings (1), the MCP server, client and hybrid search (2), and the evaluation and tracing (3).
