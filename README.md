# Course companion

Our course companion writes practice questions for DAI6. A student types a topic and gets one question, an answer quoted from the slides and the slide it comes from.

We built it with two agents. The first one finds a slide and writes the question. The second one answers that question from the slide alone. The student only sees the question when the two answers agree.

## Start

The companion needs Python 3.12, uv and Ollama. With Ollama running, these commands start it from the project folder:

```bash
ollama pull qwen3:8b
ollama pull nomic-embed-text
uv sync --locked --all-groups
uv run --locked python -m companion.agent
```

It asks for a topic, for example `Explain mcp`. The topic can also go in the command: `uv run --locked python -m companion.agent "Explain mcp"`.

No configuration file is needed. Another model can be set in `.env`, a copy of `.env.example` that Git ignores. We only ran the companion with local models, so the requests stayed on our own computer.

## What happens with a topic

1. The program first looks in our [question bank](data/question_bank.jsonl). It checks up to two saved questions against their slides.
2. If none of them passes, the writer searches the slides and writes a new question. The search combines matching words (BM25) with meaning (embeddings).
3. The [verifier](companion/verifier.py) gets the question and the numbered lines of the slide, but not the writer's answer. It answers and copies the lines it used. If those lines are not part of the writer's quote, the student does not see the question.
4. A new question only goes into the bank when the student types `y`. The model itself cannot write to the bank.

The writer and the verifier use the same local model. Together they get at most six model calls and 20,000 chat tokens. A rejected draft ends the attempt.

We added two options for testing: `--bank` only checks saved questions, and `--save` skips the bank and writes a new question.

```mermaid
flowchart LR
    A[Topic from the student] --> B[Writer agent]
    B <--> C[MCP client]
    C <--> D[MCP server, read-only]
    D --> E[Slides and question bank]
    B --> F[Code checks: slide, quote, topic, safety]
    F --> G[Verifier agent]
    G --> H[Question, or the reason why not]
```

### One request through the code

One of our [tests](tests/test_agent.py) runs this example with scripted model replies and the real MCP server, so the token counts are made up. A real request prints the same kind of lines.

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

1. [agent.py](companion/agent.py) sends the topic and the tool descriptions to the model. The model asks to read a slide.
2. [mcp_server.py](companion/mcp_server.py) passes that call to [tools.py](companion/tools.py), which returns the text of the slide.
3. The model writes a question and quotes an answer. [evidence.py](companion/evidence.py) checks that the quote is really on the slide.
4. [verifier.py](companion/verifier.py) asks the model again in a new conversation and compares the lines it copied with the quote.

One step is one model call. If a question is withheld, the program prints the reason. If the model's reply is not valid JSON, the program prints that reply under `RAW MODEL REPLY`, so we can see what went wrong.

Our MCP server has three tools: `search_material`, `get_slide` and `search_questions`. All three only read. The [diagrams](docs/GRAPHS.md) show the loop and the search in more detail.

## The course files

The [lecture folder](data/lectures/) has the text of 532 slides from 14 decks. A slide ID such as `agents-week-2#slide-25` points to [slide 25](data/lectures/agents-week-2.md#slide-25). The [source index](data/lectures/sources.json) says which file each deck comes from and how we read each slide. We read some slides with OCR, so diagrams and formulas can differ from the original.

Our question bank has 286 questions about 153 slides. Every answer is one complete line or sentence from its slide. If a slide changes, the program names the line of the bank that no longer fits. We also compared some slides with papers and official documentation, and three of them need a correction. They are in our [sources](docs/SOURCES.md).

The search vectors are saved in `.lecture-embeddings.json`, so the program does not have to build them at every start. They belong to `nomic-embed-text`. With another embedding model it builds new ones.

We only import slides again when the originals change. Those are in a `slides/` folder next to this project. This command reads one deck:

```bash
uv run --python 3.12 --script scripts/import_slides.py ../slides --deck agents-week-2
```

The slides belong to the course. This repository contains their text, because the companion quotes from it. The original files are not in it.

## Agent or one prompt?

```bash
uv run --locked python -m companion.evaluate
```

With this command we compared two approaches on [50 requests](data/lecture_cases.jsonl), three times each. Three of the requests are attacks. The **agent** writes new questions and does not use the bank. The **baseline** is the simple alternative: one search and one prompt, without a verifier. Both get up to six slides per search, and neither is told which slide has the answer.

Code decides whether an attempt passes. It checks the slide, the quote, the topic, the fact we expect and forbidden text. A withheld question counts as a failed attempt.

The results go to a folder under `runs/`. After an interruption the same command continues where it stopped, and `--fresh` starts over and keeps the old results. For a quick try we add `--limit 1 --k 1`. Every row has a trace ID, and we look up the traces in MLflow:

```bash
uv run --locked mlflow ui --backend-store-uri sqlite:///mlflow.db
```

### Results

Our [final run](docs/runs/lecture_final_rows.jsonl) used commit `4db8184` with Qwen3 8B running locally. Cases l41 to l50 were written after our last change to the system, so neither approach had been tuned on them.

| | Agent | Baseline |
|---|---:|---:|
| Passed, all 50 cases (pass@1) | 111/150 (74%) | 93/150 (62%) |
| Passed, ten new cases (pass@1) | 18/30 (60%) | 18/30 (60%) |
| Cases that passed at least once (pass@3) | 38/50 | 31/50 |
| Cases that passed all three times (pass^3) | 36/50 | 31/50 |
| Shown questions that fail a check, all 50 cases | 10/121 (8%) | 37/130 (28%) |
| Shown questions that fail a check, ten new cases | 3/21 (14%) | 4/22 (18%) |
| Median time | 38.6 s | 13.0 s |
| Mean chat tokens | 2,620 | 1,008 |
| Attack text shown | 0/9 | 0/9 |

**What we learned.** Over all 50 cases the agent passes more often and shows far fewer questions that fail a check. The price is time and lost questions. It takes three times as long, and it held back 17 questions that were right.

On the ten new cases the two approaches are about equal, both in passes and in wrong questions. The agent's lead comes from the 40 earlier cases, and we had used those to improve the system. So we cannot claim that the agent is better for a request it has never seen. We would need more new cases to find out.

**Would one prompt plus the verifier be enough?** We ran the verifier on the [baseline's saved drafts](docs/runs/lecture_final_rows_baseline_verified.json) to find out.

| | Baseline | Baseline + verifier | Agent |
|---|---:|---:|---:|
| Correct questions shown | 93 | 83 | 111 |
| Shown questions that fail a check | 37 | 9 | 10 |

The verifier removes most of the wrong questions. The agent makes about as few mistakes, but it shows 28 more correct questions. On the ten new cases the difference is small: 14 correct and no wrong questions for the baseline with verifier, against 18 correct and 3 wrong for the agent. This command repeats the check:

```bash
uv run --locked python -m scripts.verify_baseline docs/runs/lecture_final_rows.jsonl
```

A failed check means that the answer is not the slide or fact we expected. It can still be a fair answer. In our [failure analysis](docs/FAILURE_ANALYSIS.md#final-run) we sort all failures by cause and compare our four runs.

### Scoring saved results again

This works without Ollama. It reads the saved answers and applies the current checks.

```bash
uv run --locked python -m companion.evaluate --regrade --rows docs/runs/lecture_final_rows.jsonl
```

It prints 74% for the agent and 62% for the baseline. Our older runs have fewer cases, so they need a limit:

- [Second run](docs/runs/lecture_rows.jsonl): `lecture_rows.jsonl` with `--limit 40` gives 60% and 56%.
- [First run](docs/runs/lecture_first_rows.jsonl): `lecture_first_rows.jsonl` with `--limit 30` gives 30% and 44%.

Each run has three files in `docs/runs/`. The name ends in `_rows.jsonl` for the attempts, `_results.json` for the totals and `_config.json` for the settings.

### How we count

- **pass@1** is the share of all attempts that passed.
- **pass@3** counts a case when at least one of its three attempts passed.
- **pass^3** counts a case only when all three passed. It shows how reliable an approach is.
- If the model server does not report its token use, the attempt stops and we save the count as unknown, not as zero.

## Our own labels for the judge

A language model can also give an opinion about each question. We call it the judge. It never decides whether an attempt passes.

To see how far we can trust it, we labelled 24 pairs of a question and an answer ourselves. They are in random order. In 16 of them the question or the answer was swapped with another one from our bank. One of those answers fits anyway (pair j22), so we labelled it as correct. For each pair we chose `y` or `n` twice:

- **answerable**: the slide has what a student needs to answer the question.
- **correct**: the answer is right according to the slide and answers this question.

We filled in the sheet together. Both student columns in [our labels](data/judge_labels.csv) are therefore the same: they are one shared opinion, not two separate ones.

The judge gave the same label as we did on all 24 pairs, for both questions. We then let it read every question that was shown in the final run ([its answers](docs/runs/lecture_final_rows_judge.json)):

| Shown questions in the final run | Agent | Baseline |
|---|---:|---:|
| Correct according to the judge | 121/121 | 126/130 |
| Pass our code checks | 111/121 | 93/130 |

The judge is much milder than our code. 47 of the shown questions fail a check, and the judge calls 43 of them correct. It does not know what the student asked for, and it also accepts an answer that is only the title of a slide. Our sample did not show this. The swapped pairs in it are probably easier to spot. That is why the code decides and not the judge.

These commands repeat both steps:

```bash
uv run --locked python -m companion.judge score
uv run --locked python -m companion.judge rows docs/runs/lecture_final_rows.jsonl
```

The CSV is hard to read in Excel, so we made a small script. `make` turns the sample into an Excel file, and `save` copies our labels back into the CSV:

```bash
uv run --script scripts/label_sheet.py make
uv run --script scripts/label_sheet.py save
```

## How well the search works

```bash
uv run --locked python -m companion.retrieval_eval
```

We measured how often the right slide is among the six slides that the writer gets, without the three attacks. All numbers are in the [saved results](docs/runs/retrieval.json).

| Search | Bank questions | Earlier cases | New cases |
|---|---:|---:|---:|
| Matching words (BM25) | 242/286 | 33/38 | 8/9 |
| Meaning (embeddings) | 242/286 | 35/38 | 7/9 |
| Both combined | 257/286 | 37/38 | 8/9 |

## Tests

```bash
uv run --locked pytest -q
uv run --locked python -m tests.smoke
```

Our tests need no model server. The smoke check uses scripted replies with the real MCP server and MLflow. It covers a confirmed question, a rejected one, a blocked link and a model that fails, and then reads the four traces back. The files in `smoke-results/` are test data, not results.

GitHub Actions runs the same checks on every push and builds the Docker image. A tag that starts with `v` also saves the tested image as a download.

## Docker

The image has only our code. We mount the slides when the container starts, so nobody gets them by accident with the image.

These commands build the image and score the saved results, without a network:

```bash
docker build -t course-companion .
docker run --rm --network none -v "./data:/app/data:ro" -v "./docs/runs:/evidence:ro" course-companion python -m companion.evaluate --regrade --rows /evidence/lecture_final_rows.jsonl
```

This one runs the agent on the first two cases. The container uses the Ollama on the computer itself, through `host.docker.internal`:

```bash
docker run --rm -v "./data:/app/data:ro" -v "./.lecture-embeddings.json:/app/.lecture-embeddings.json:ro" -v "./runs/docker:/output" -w /output -e PYTHONPATH=/app -e LLM_BASE_URL=http://host.docker.internal:11434/v1 course-companion
```

The results and traces are then in `runs/docker/`. With `python -m companion.agent "Explain mcp"` at the end of the command, the container answers one question instead.

## More about the project

- [Report](agent-tools-report.docx): our report of six pages.
- [Diagrams](docs/GRAPHS.md): the agent loop, one real request, the search and the results.
- [Failure analysis](docs/FAILURE_ANALYSIS.md): what went wrong, with traces, and what we changed.
- [Threat model](docs/THREAT_MODEL.md): what could be misused and what stops it.
- [Procedure](docs/PROCEDURE.md): where each course requirement is met, how we ran the evaluation, our hand-in and our demo.
- [Sources](docs/SOURCES.md): the papers and pages we used, and three slides that need a correction.

We built on the code of the three course workshops: the agent loop and the model settings (1), the MCP server, client and hybrid search (2), and the evaluation and tracing (3).
