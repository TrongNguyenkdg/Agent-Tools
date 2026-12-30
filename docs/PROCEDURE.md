# Evaluation and five-minute demo

## Prepare

Use a clean checkout with Python, uv and Ollama. Download the models before the exam. The defaults use local Ollama. Keep `.env` and generated caches out of the submission.

```bash
ollama pull qwen3:8b
ollama pull nomic-embed-text
uv sync --locked --all-groups
uv run --locked pytest -q
uv run --locked python -m tests.smoke
```

The smoke check uses synthetic model replies and verifies five saved MLflow traces. Use the real comparison below for the report.

## Run the comparison

```bash
uv run --locked python -m companion.evaluate --course
```

The evaluator prints the experiment folder. Confirm 90 rows per approach and three attempts for every case. Repeating the command resumes incomplete work. Use `--fresh` for a new comparison with the same configuration. A change to the model, code, dataset, lockfile or tracking store starts a different experiment.

Check `eval_results.json` against `eval_rows.jsonl`. A successful task needs a displayed question and a pass from both graders. Count timeouts and rejected drafts as failed attempts. Compare pass^3 first, then latency and token use. The grader and prompt changes make older results unsuitable for measuring this version.

Check each trace ID against the MLflow store. The [saved attempts](runs/eval_rows.jsonl) and [corrected scores](runs/regraded.json) cover the fictional workshop. Use the new lecture run for the course comparison. Label the [judge sample](../data/judge_labels.csv) by hand and run `python -m companion.judge score` before reporting the judge's scores.

## Demonstrate

1. Start Ollama. Run `uv run --locked python -m companion.agent` and enter `Explain mcp`. Explain the bank lookup, the independent slide check and the token count. For the archived workshop demo, use `uv run --locked python -m companion.agent --workshop "how long is the internship"`.
2. Open the saved MLflow experiment with `uv run --locked mlflow ui --backend-store-uri sqlite:///mlflow.db`. In the Traces tab, find `tr-1d4d42246ce9851e204a625163bed739`. Show the model call, tool result, second call and grading decision. On a fresh machine, use the new trace ID printed by the quick check below.
3. Show a rejected draft from the failure analysis. Explain how the guard prevents display and why the evaluator retains the draft.
4. Compare the two approaches using the [graphs](GRAPHS.md). Explain the difference between average success and success on all three attempts.
5. Both students should practise locating the loop, changing a limit, explaining a tool schema and running the related tests.

A fresh trace for the demo can be generated with `uv run --locked python -m companion.evaluate --course --mode agent --limit 1 --k 1 --fresh`. This quick check covers one case.
