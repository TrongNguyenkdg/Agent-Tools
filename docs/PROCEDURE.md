# Requirements and demo

| Requirement | Where |
|---|---|
| 1. Agent with limits | `run_agent` in [agent.py](../companion/agent.py): six model calls or 20,000 chat tokens |
| 2. Simpler baseline | [baseline.py](../companion/baseline.py) and our [results](../README.md#results) |
| 3. Own MCP server | [mcp_server.py](../companion/mcp_server.py), called from [agent.py](../companion/agent.py) |
| 4. Typed contracts | [contracts.py](../companion/contracts.py) |
| 5. Evaluation | [50 cases](../data/lecture_cases.jsonl), three attempts each, two code graders (`grade_evidence` and `grade` in [evaluate.py](../companion/evaluate.py)). Our [results](../README.md#results) have pass@1, pass^3, tokens and time. We checked the LLM judge with [24 labels](../data/judge_labels.csv) of our own. |
| 6. Tracing | Every attempt of the [final run](runs/lecture_final_rows.jsonl) has an MLflow trace |
| 7. Security | [Threat model](THREAT_MODEL.md), attack cases l21, l22 and l50, and saving only after the student types `y` |
| 8. Engineering | [README](../README.md#start), [AGENTS.md](../AGENTS.md), [uv.lock](../uv.lock), [.env.example](../.env.example), [tests](../tests/test_tools.py) and [CI](../.github/workflows/ci.yml) |
| 9. AI usage | Last page of our [report](../agent-tools-report.docx) |

## Our cases

We used cases l01 to l40 to improve the system. Cases l41 to l50 were added after our last change and committed before the final run, so only these ten show how the system handles new requests.

Claude Code wrote l23 to l50 for us. A [test](../tests/test_evaluate.py) checks that every expected fact is on its slide.

## Demo

1. We run `uv run --locked python -m companion.agent` and enter `Explain mcp`.
2. We run `uv run --locked mlflow ui --backend-store-uri sqlite:///mlflow.db` and open `tr-fe6fb5f2e03537503d6573a569671582` (case l11, attempt 1). It shows the search, the draft, the line that the verifier copied and the verdict.
3. In attempt 2, `tr-d8521dfbccc903f8c5f1eec26bd944d3`, the draft is the same, but the verifier copied only a title. The question was withheld.
4. We compare both approaches with our [results](../README.md#results) and show a [failure that is still open](FAILURE_ANALYSIS.md#9-our-safety-check-blocks-a-correct-list).
