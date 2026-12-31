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

The smoke check uses scripted model replies and reads four traces back from MLflow. Its numbers are not results. Use the real comparison below for the report.

## Run the comparison

```bash
uv run --locked python -m companion.evaluate
```

The program prints the folder for the results. If it stops halfway, run the same command again and it continues. Use `--fresh` to start over with the same settings. If you change the model, the code, the cases or the slides, the program starts a new folder by itself.

When it is done, check three things:

1. Each approach has 150 rows, and every case has three attempts.
2. `eval_results.json` gives the same numbers as `eval_rows.jsonl`. The regrade command in the [README](../README.md#score-saved-results-again) counts them again.
3. A few trace IDs from the rows exist in MLflow.

A withheld question, a timeout and an invalid reply all count as failed attempts. Compare pass^3 first, then time and tokens. Do not compare the pass rates of two runs with a different set of cases.

### New cases for every final run

A system does well on requests that somebody used to improve it. That is why each final run needs cases that nobody has used yet, and why we report them separately.

| Cases | Written | Role now |
|---|---|---|
| l01 to l30 | Before or during the first run | Used to improve the system |
| l31 to l40 | After the first run | New in the previous final run, then used to improve the system |
| l41 to l50 | After our last change to the system | New in the latest final run |

An AI assistant wrote l41 to l50. It drew slides at random from those that no case used yet, and skipped exercises and unreadable slides. It did not try the cases on the system first. The commit with the cases (`4db8184`) is older than the results.

We have now seen the results of all 50 cases. If you change the system again and want a fair number, do this first:

1. Write ten new cases in [lecture_cases.jsonl](../data/lecture_cases.jsonl). Copy the shape of an existing line and look up the slide yourself.
2. Change `FIRST_HELD_OUT` in [evaluate.py](../companion/evaluate.py) to the first new case.
3. Commit both changes, and only then start the evaluation.

## Check by hand before you hand in

1. Label the judge sample, each of you alone and in your own Excel file. The [README](../README.md#check-the-judge-by-hand) has the commands. Do not report the judge's scores without this.
2. Compare cases l23 to l50 with their slides. An AI assistant wrote them, so check that the expected slide and fact are right.

## Demonstrate

1. Start Ollama. Run `uv run --locked python -m companion.agent` and enter `Explain mcp`. Explain the bank lookup, the independent slide check and the token count.
2. Open the saved MLflow experiment with `uv run --locked mlflow ui --backend-store-uri sqlite:///mlflow.db`. In the Traces tab, find `tr-fe6fb5f2e03537503d6573a569671582` (case l11, attempt 1). Show the search, the draft, the line that the verifier copied and the grading decision. On a fresh machine, use the new trace ID printed by the quick check below.
3. Show attempt 2 of the same case, `tr-d8521dfbccc903f8c5f1eec26bd944d3`. The draft is the same, but the verifier copied the title “Dense (embeddings)” and the question was withheld. Explain why the draft is still in the results. Another good example is l46 in the [failure analysis](FAILURE_ANALYSIS.md#11-our-safety-check-blocked-a-correct-list).
4. Compare the two approaches using the [graphs](GRAPHS.md). Explain the difference between average success and success on all three attempts.
5. Both students should practise locating the loop, changing a limit, explaining a tool schema and running the related tests.

A fresh trace for the demo can be generated with `uv run --locked python -m companion.evaluate --mode agent --limit 1 --k 1 --fresh`. This quick check covers one case.
