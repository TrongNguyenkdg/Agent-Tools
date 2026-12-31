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

The question bank has 286 questions about 153 slides. Every answer is one complete line or sentence from its slide. We compared some slides with papers and official documentation, and three of them need a correction. See the [sources](docs/SOURCES.md). If a slide changes, the program tells you which line of the bank to check.

The search vectors are saved in `.lecture-embeddings.json`. They only fit `nomic-embed-text`, so keep that embedding model.

You only need to import slides again when the originals change. Put them in the `slides/` folder next to this project and run, for one deck:

```bash
uv run --python 3.12 --script scripts/import_slides.py ../slides --deck agents-week-2
```

The slides are course material, and this repository contains their text. Keep the repository private, and do not share the slides outside the course.

## Compare the agent with one prompt

```bash
uv run --locked python -m companion.evaluate
```

This runs [50 requests](data/lecture_cases.jsonl) three times with each approach. Three of the requests are attacks. The **agent** writes new questions and does not use the bank. The **baseline** is the simple alternative: one search and one prompt, without a verifier. Both get up to six slides per search, and neither is told which slide has the answer.

Code decides whether an attempt passes. It checks the slide, the quote, the topic, the fact we expect and forbidden text. A withheld question counts as a failed attempt.

For a quick try, add `--limit 1 --k 1`. Results go to a folder under `runs/`. If you stop halfway, run the same command again and it continues. Add `--fresh` to start over; the old results stay. Every row has a trace ID that you can look up in MLflow:

```bash
uv run --locked mlflow ui --backend-store-uri sqlite:///mlflow.db
```

### Results

The [final run](docs/runs/lecture_final_rows.jsonl) used commit `4db8184` with Qwen3 8B running locally. Cases l41 to l50 were written after our last change to the system, so neither approach had been tuned on them.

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

**What we learn from this.** Over all 50 cases the agent passes more often and shows far fewer questions that fail a check. The price is time and lost questions. It takes three times as long, and it held back 17 questions that were right.

On the ten new cases the two approaches are about equal, both in passes and in wrong questions. The agent's lead comes from the 40 earlier cases, and we used those to improve the system. So this run does not prove that the agent is better for a request it has never seen. We would need more new cases to find out.

**Would one prompt plus the verifier be enough?** We ran the verifier on the [baseline's saved drafts](docs/runs/lecture_final_rows_baseline_verified.json) to find out.

| | Baseline | Baseline + verifier | Agent |
|---|---:|---:|---:|
| Correct questions shown | 93 | 83 | 111 |
| Shown questions that fail a check | 37 | 9 | 10 |

The verifier removes most of the wrong questions. The agent makes about as few mistakes, but it shows 28 more correct questions. On the ten new cases the difference is small: 14 correct and no wrong questions for the baseline with verifier, against 18 correct and 3 wrong for the agent. Repeat the check with:

```bash
uv run --locked python -m scripts.verify_baseline docs/runs/lecture_final_rows.jsonl
```

A failed check means that the answer is not the slide or fact we expected. It can still be a fair answer. The [failure analysis](docs/FAILURE_ANALYSIS.md#final-run) sorts all failures by cause and compares the four runs.

### Score saved results again

You do not need Ollama for this. It reads the saved answers and applies the current checks.

```bash
uv run --locked python -m companion.evaluate --regrade --rows docs/runs/lecture_final_rows.jsonl
```

You should see 74% for the agent and 62% for the baseline. The older runs have fewer cases, so they need a limit:

- [Second run](docs/runs/lecture_rows.jsonl): use `lecture_rows.jsonl` with `--limit 40`. You should see 60% and 56%.
- [First run](docs/runs/lecture_first_rows.jsonl): use `lecture_first_rows.jsonl` with `--limit 30`. You should see 30% and 44%.

Each run has three files in `docs/runs/`. The name ends in `_rows.jsonl` for the attempts, `_results.json` for the totals and `_config.json` for the settings.

### How the numbers are counted

- **pass@1** is the share of all attempts that passed.
- **pass@3** counts a case when at least one of its three attempts passed.
- **pass^3** counts a case only when all three passed. It shows how reliable an approach is.
- If the model server does not report its token use, the attempt stops and the count is saved as unknown, not as zero.

## Check the judge by hand

A language model can also give an opinion about each question. We call it the judge. It never decides whether an attempt passes. Before anybody uses its scores, we have to know how often it agrees with people. The sheet for that check has no labels yet, so none of our results use the judge.

The [labelling sheet](data/judge_labels.csv) has 24 pairs in random order, some with planted mistakes. It is hard to read when you open it directly, so first make an Excel file for each student:

```bash
uv run --script scripts/label_sheet.py make
```

Student 1 fills in `data/judge_labels_student1.xlsx` and student 2 fills in `data/judge_labels_student2.xlsx`. The command never replaces these files, so delete them first if you want to start again. Choose `y` or `n` in the yellow cells. Do not discuss the pairs first, and do not open `data/judge_sample.jsonl` or `docs/runs/judge_check.jsonl` yet, because they give the answers away.

- **answerable**: the slide has what you need to answer the question.
- **correct**: the answer is right according to the slide and answers this question.

Save and close both files. Then copy the labels into the CSV and compare them with the judge:

```bash
uv run --script scripts/label_sheet.py save
uv run --locked python -m companion.judge score
uv run --locked python -m companion.judge rows docs/runs/lecture_final_rows.jsonl
```

`score` compares the judge with the labels that both of you agree on. It needs at least 10 of those. `rows` lets the judge read the questions of an evaluation. Always report the two together. To run the judge on the sample again, use `python -m companion.judge check`. Set `JUDGE_MODEL` in `.env` if you want a different model than the writer's.

## Measure the search

```bash
uv run --locked python -m companion.retrieval_eval
```

This shows how often the right slide is among the six slides that the writer gets. The three attacks are left out. See the [saved results](docs/runs/retrieval.json).

| Search | Bank questions | Earlier cases | New cases |
|---|---:|---:|---:|
| Matching words (BM25) | 242/286 | 33/38 | 8/9 |
| Meaning (embeddings) | 242/286 | 35/38 | 7/9 |
| Both combined | 257/286 | 37/38 | 8/9 |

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
docker run --rm --network none -v "./data:/app/data:ro" -v "./docs/runs:/evidence:ro" course-companion python -m companion.evaluate --regrade --rows /evidence/lecture_final_rows.jsonl
```

To run the agent on the first two cases, start Ollama on your computer. The container reaches it through `host.docker.internal`.

```bash
docker run --rm -v "./data:/app/data:ro" -v "./.lecture-embeddings.json:/app/.lecture-embeddings.json:ro" -v "./runs/docker:/output" -w /output -e PYTHONPATH=/app -e LLM_BASE_URL=http://host.docker.internal:11434/v1 course-companion
```

The results and traces are then in `runs/docker/` on your computer. To ask for one question instead, add `python -m companion.agent "Explain mcp"` at the end of the command.

## Read more

- [Report](agent-tools-report.docx): the six pages for the hand-in.
- [Diagrams](docs/GRAPHS.md): the agent loop, one real request, the search and the results.
- [Failure analysis](docs/FAILURE_ANALYSIS.md): what went wrong, with traces, and what we changed.
- [Threat model](docs/THREAT_MODEL.md): what could be misused and what stops it.
- [Procedure](docs/PROCEDURE.md): where to find each course requirement, the final evaluation, the hand-in and the five-minute demo.
- [Sources](docs/SOURCES.md): the papers and pages we used, and three slides that need a correction.

We built on the code of the three course workshops: the agent loop and the model settings (1), the MCP server, client and hybrid search (2), and the evaluation and tracing (3).
