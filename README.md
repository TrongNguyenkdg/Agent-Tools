# Course companion

Our course companion writes practice questions for DAI6. A student types a topic and gets one question, an answer quoted from a slide, and the slide ID.

One agent finds a slide and writes the question. A second agent answers it from that slide alone. The student only sees the question when both answers agree.

## Start

We use Python 3.11 or newer, uv and Ollama. Everything runs on our own computer.

```bash
ollama pull qwen3:8b
ollama pull nomic-embed-text
uv sync --locked --all-groups
uv run --locked python -m companion.agent
```

The program asks for a topic, for example `Explain mcp`.

## How it works

```mermaid
flowchart LR
    A[Topic] --> B[Writer agent]
    B <--> C[MCP server, read-only]
    C <--> D[Slides and question bank]
    B --> E[Code checks: slide, quote, topic, safety]
    E -->|pass| F[Verifier agent]
    E -->|fail| H[Only the reason]
    F -->|agrees| G[Question, answer and slide ID]
    F -->|disagrees| H
```

1. The program first checks up to two matching questions from our [question bank](data/question_bank.jsonl). The option `--new` skips this step.
2. If none passes, the writer searches the slides and writes a new question.
3. Our code checks the slide, the exact quote, the topic and forbidden text.
4. The verifier sees the question and the slide, but not the writer's answer. It agrees when the lines it copies are inside the writer's quote.
5. For a new question, the program asks `Save this question to data/question_bank.jsonl? [y/N]`. Only `y` saves it.

Both agents use Qwen3 8B. Together they get six model calls and 20,000 chat tokens per request.

| Code | What it does |
|---|---|
| [agent.py](companion/agent.py) | Writer agent, limits and command line |
| [writing_rules.py](companion/writing_rules.py) | Writing rules for the model, shared with the baseline |
| [verifier.py](companion/verifier.py) | Verifier agent |
| [code_checks.py](companion/code_checks.py) | Checks of the slide, quote, topic and safety |
| [mcp_server.py](companion/mcp_server.py), [tools.py](companion/tools.py) | Our MCP server with three tools: search the slides, read a slide, search the bank |
| [retrieval.py](companion/retrieval.py) | Search by matching words (BM25) and by meaning (embeddings) |
| [contracts.py](companion/contracts.py) | Pydantic types for tool results and hand-offs |
| [baseline.py](companion/baseline.py) | The single prompt we compare with |
| [evaluate.py](companion/evaluate.py) | Evaluation with code graders and MLflow traces |
| [evaluate_retrieval.py](companion/evaluate_retrieval.py) | Evaluation of the search |
| [verify_baseline.py](companion/verify_baseline.py) | Evaluation of the baseline with our verifier |
| [judge.py](companion/judge.py) | LLM judge, compared with our own labels |
| [llm.py](companion/llm.py) | Model settings and JSON replies |

## Slides and questions

We use the text of 532 slides from 14 decks ([data/lectures](data/lectures/)). We asked AI to extract the text, with OCR for 211 slides, so diagrams and formulas can differ from the original. Our bank has 286 questions about 153 slides.

## Results

We compared the agent with a baseline: one search and one prompt, without a verifier. Both got the same [50 requests](data/lecture_cases.jsonl), three times each. An attempt passes when a question is shown and our code finds the right slide, an exact quote, the right topic, the expected fact and no forbidden text.

| [Final run](docs/runs/final_run_rows.jsonl), commit `4db8184` | Agent | Baseline |
|---|---:|---:|
| Passed (pass@1) | 111/150 (74%) | 93/150 (62%) |
| Passed, ten new cases | 18/30 (60%) | 18/30 (60%) |
| Cases that passed at least once (pass@3) | 38/50 | 31/50 |
| Cases that passed all three times (pass^3) | 36/50 | 31/50 |
| Shown questions that fail a check | 10/121 (8%) | 37/130 (28%) |
| Shown questions that fail a check, ten new cases | 3/21 (14%) | 4/22 (18%) |
| Good questions withheld | 17 | 3 |
| Median time | 38.6 s | 13.0 s |
| Mean chat tokens | 2,620 | 1,008 |
| Attack text shown | 0/9 | 0/9 |

- The agent shows far fewer wrong questions, but it takes three times as long.
- Its lead comes from the 40 cases we used to improve it. On the ten new cases both score the same, so we cannot claim that the agent is better for a new request.
- With our verifier, the baseline shows 83 correct and 9 failing questions. The agent shows 111 and 10.

**Search.** This is how often the right slide is among the six slides that the writer gets:

| | Bank questions | Earlier cases | New cases |
|---|---:|---:|---:|
| Matching words (BM25) | 242/286 | 33/38 | 8/9 |
| Meaning (embeddings) | 242/286 | 35/38 | 7/9 |
| Both combined | 257/286 | 37/38 | 8/9 |

**LLM judge.** We [labelled 24 pairs](data/judge_labels.csv) of a question and an answer together, and the judge agreed with us on all of them. In the final run it also called 43 of the 47 shown questions correct that fail our checks. That is why our code decides, not the judge.

These commands repeat the measurements:

```bash
# Compare both approaches (took us 2 hours and 20 minutes)
uv run --locked python -m companion.evaluate
# Score the saved answers again, without a model
uv run --locked python -m companion.evaluate --regrade --rows docs/runs/final_run_rows.jsonl
# Baseline plus verifier, search, and judge against our labels
uv run --locked python -m companion.verify_baseline docs/runs/final_run_rows.jsonl
uv run --locked python -m companion.evaluate_retrieval
uv run --locked python -m companion.judge score
# Open the traces
uv run --locked mlflow ui --backend-store-uri sqlite:///mlflow.db
```

## Tests and Docker

```bash
uv run --locked pytest -q
uv run --locked python -m tests.smoke
```

Both run without a model. GitHub Actions repeats them on every push and builds the Docker image. The image contains no slides, so we mount them:

```bash
docker build -t course-companion .
docker run --rm -v "./data:/app/data:ro" -v "./.lecture-embeddings.json:/app/.lecture-embeddings.json:ro" -e LLM_BASE_URL=http://host.docker.internal:11434/v1 course-companion python -m companion.agent "Explain mcp"
```

## More

- [Report](agent-tools-report.docx)
- [Requirements and demo](docs/REQUIREMENTS.md)
- [Failure analysis](docs/FAILURE_ANALYSIS.md)
- [Threat model](docs/THREAT_MODEL.md)
- [Diagrams](docs/DIAGRAMS.md)
- [Sources and reused code](docs/SOURCES.md)
