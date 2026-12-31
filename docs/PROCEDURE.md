# How we evaluated, our hand-in and our demo

## Where each requirement is met

| Requirement | Where |
|---|---|
| 1. Agentic core with limits | `run_agent` in [agent.py](../companion/agent.py). The model picks its tools. It stops after six model calls or 20,000 chat tokens. |
| 2. Comparison with a simpler baseline | [baseline.py](../companion/baseline.py) and our [results](../README.md#results) |
| 3. Our own MCP server, used by the agent | [mcp_server.py](../companion/mcp_server.py), with the client in [agent.py](../companion/agent.py) |
| 4. Typed contracts | [contracts.py](../companion/contracts.py) |
| 5. Evaluation | [50 cases](../data/lecture_cases.jsonl), two code graders (`grade_evidence` and `grade` in [evaluate.py](../companion/evaluate.py)) and three attempts per case. Our [results](../README.md#results) have pass@1, pass^3, tokens and time. We compared the LLM judge with [our own labels](../README.md#our-own-labels-for-the-judge) on 24 pairs. |
| 6. Tracing | Every row of the [final run](runs/lecture_final_rows.jsonl) has an MLflow trace ID. We open one of them in [our demo](#our-demo). |
| 7. Security | [Threat model](THREAT_MODEL.md) with the attack cases l21, l22 and l50. No tool can change anything. A question is only saved after the student types `y`. |
| 8. Engineering | [README](../README.md#start), [AGENTS.md](../AGENTS.md), [uv.lock](../uv.lock), [.env.example](../.env.example), [tests](../tests/test_tools.py) and [CI](../.github/workflows/ci.yml) |
| 9. AI-usage statement | Last page of our [report](../agent-tools-report.docx) |

## How we ran the evaluation

We start from a clean checkout with Python, uv and Ollama:

```bash
ollama pull qwen3:8b
ollama pull nomic-embed-text
uv sync --locked --all-groups
uv run --locked pytest -q
uv run --locked python -m tests.smoke
```

The smoke check uses scripted model replies and reads four traces back from MLflow. Its numbers are not results. The real comparison is this command:

```bash
uv run --locked python -m companion.evaluate
```

It prints the folder for the results. After an interruption the same command continues, and `--fresh` starts over with the same settings. When the model, the code, the cases or the slides change, the program starts a new folder by itself.

After the final run we checked three things:

1. Each approach has 150 rows, and every case has three attempts.
2. `eval_results.json` gives the same numbers as `eval_rows.jsonl`. The [regrade command](../README.md#scoring-saved-results-again) counts them again.
3. All 300 trace IDs from the rows exist in MLflow.

A withheld question, a timeout and an invalid reply all count as failed attempts. We look at pass^3 first, and then at time and tokens. Two runs with different cases cannot be compared directly.

### New cases for each final run

A system does well on requests that somebody used to improve it. That is why we added new cases before each final run and report them separately.

| Cases | Added | Role now |
|---|---|---|
| l01 to l30 | Before or during the first run | Used to improve the system |
| l31 to l40 | After the first run | New in the previous final run, then used to improve the system |
| l41 to l50 | After our last change to the system | New in the latest final run |

Claude Code wrote l23 to l50 for us. For l41 to l50 it drew slides at random from those that no case used yet, and skipped exercises and unreadable slides. It did not try these cases on the system first. The commit with the cases (`4db8184`) is older than the results. One of our [tests](../tests/test_evaluate.py) checks that every expected fact is on its slide.

We have now seen the results of all 50 cases. For the next fair test we would add ten new cases, set `FIRST_HELD_OUT` in [evaluate.py](../companion/evaluate.py) to the first of them and commit both before the run.

## Our hand-in

We hand in a ZIP of the committed files. The report is in it. Our `.env`, the virtual environment, caches and traces are not.

```bash
git archive --format=zip --prefix=agent-tools-project/ --output=../agent-tools-project.zip HEAD
```

## Our demo

1. We start Ollama, run `uv run --locked python -m companion.agent` and enter `Explain mcp`. We show the bank lookup, the independent check of the slide and the token count.
2. We open the saved MLflow experiment with `uv run --locked mlflow ui --backend-store-uri sqlite:///mlflow.db`. In the Traces tab we open `tr-fe6fb5f2e03537503d6573a569671582` (case l11, attempt 1). It shows the search, the draft, the line that the verifier copied and the grading decision.
3. Attempt 2 of the same case is `tr-d8521dfbccc903f8c5f1eec26bd944d3`. The draft is the same, but the verifier copied the title “Dense (embeddings)” and the question was withheld. This is why we keep withheld drafts in the results. Case l46 in our [failure analysis](FAILURE_ANALYSIS.md#11-our-safety-check-blocked-a-correct-list) is another example.
4. With our [graphs](GRAPHS.md) we compare the two approaches. We also show the difference between passing on average and passing all three attempts.

A computer without our MLflow file does not have these traces. There we make a new one with a quick run of one case:

```bash
uv run --locked python -m companion.evaluate --mode agent --limit 1 --k 1 --fresh
```
