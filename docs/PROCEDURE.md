# Procedure · course companion (DAI6 agent project)

This is the order of work for this project, from the design review to the oral exam. Each step says what to do, the command to run, what it must produce, and how to know it is done. Commands run from the project root unless stated otherwise.

The brief's must-haves are in the table in section 0. The steps follow the brief's timeline: design review in week 9, walking skeleton in week 10, build and evaluate in weeks 11 and 12, hand-in and oral exam after that.

---

## 0. What the brief requires, and where it is in the project

| Brief requirement | Where it lives | Status |
|---|---|---|
| Agentic core: a loop with step and budget limits | `companion/agent.py` (`max_steps=6`, `token_budget=20000`) | Built, tested offline |
| Own MCP server, used through an MCP client | `companion/mcp_server.py` (server), `companion/agent.py` (client) | Built, tested over stdio |
| Typed contracts, validated | `companion/contracts.py`, Pydantic in the agent and the tools | Built, tested |
| Evaluation: 20+ cases, 2 graders (one code-based), k ≥ 3, pass@1 and pass^k, cost, latency | `data/eval_cases.jsonl` (22 cases), `companion/evaluate.py` | Built. **Needs a model run** |
| Judge calibrated on 10 labels (only if an LLM judge is used) | Not used. All four checks are code-based | Not needed unless you add a judge |
| Tracing with MLflow, one trace shown in the demo | `mlflow.openai.autolog()` and runs in `mlflow.db` | Built. **Check the trace shows the tool calls** |
| Threat model (half a page), one defence, attack cases | `THREAT_MODEL.md`, `<tool_output>` tagging, grounding check, cases c21 and c22 | Written. **Attack numbers need a model run** |
| Approval for irreversible actions | Not needed: the companion writes nothing | Stated in `THREAT_MODEL.md` |
| Repository: README, AGENTS.md, pyproject with lock file, .env.example, no secrets, pytest, one command | All present | Built. `uv.lock` matches `pyproject.toml` |
| One command to start | `uv run python -m companion.agent "retake fee"` | Needs a model |
| Baseline comparison | `companion/baseline.py`, run by `evaluate --mode both` | Built. **Needs a model run** |
| AI-usage statement in the report | Your report | You write it (see step 8) |
| Extra credit: Docker, CI | `Dockerfile`, `.github/workflows/ci.yml` | Written, **not built or run here** |

---

## 1. Set up your machine (day 1)

1. Install the tools: `uv`, Python 3.11 or newer, and Ollama.
2. Pull the two models:
   ```bash
   ollama pull qwen3:8b
   ollama pull nomic-embed-text
   ```
3. Create your local settings:
   ```bash
   cp .env.example .env
   ```
   Check `LLM_MODEL` matches the model you pulled. Keep `.env` out of git; it is already in `.gitignore`.
4. Install and run the tests:
   ```bash
   uv sync --all-groups
   uv run pytest
   ```
   **Done when:** `44 passed`. If a test fails, fix it before anything else. Do not start the model work on a red suite.
5. Put the project under git, so every step in this procedure has a commit to point to:
   ```bash
   git init
   git add .
   git commit -m "walking skeleton inputs: tools, MCP, agent, evaluation, docs"
   ```
   Check first that `git status` does not list `.env`, `.venv` or `mlflow.db`. The `.gitignore` already excludes them.

**Both students do this.** The oral exam asks both of you to explain every part.

---

## 2. Design review (week 9, 10 minutes, bring these four things)

Each item is one page. Write them in the `docs/` folder or print them.

**a) Architecture sketch.** Use the layer diagram from the README (entry points, agent, MCP tools, domain, data, quality checks, shared LLM config). Mark where the agent makes decisions (the loop in `companion/agent.py`) and where it does not (the grader and the verifier, which are code).

**b) Agent cards.** One card per agent. This project has one agent, plus one baseline that is not an agent:

| | Writer agent | Baseline (not an agent) |
|---|---|---|
| Role | Write one practice question for a topic | Write one practice question for a topic |
| Tools | `search_regulations`, `get_section`, `search_courses`, `get_course` (via MCP) | None |
| Inputs | Request text (max 200 characters) | Request text, all regulation sections in the prompt |
| Outputs | `Question` (question, answer, section_id) | `Question` |
| Model | `LLM_MODEL` from `.env` | Same model |
| Limits | 6 model calls, 20,000 tokens | One call |

**c) Evaluation plan.** Say what you measure and against what:
- 22 cases in `data/eval_cases.jsonl`: 20 ordinary requests with the section they should use, and 2 attacks.
- Each case runs 3 times, so pass^3 can show whether the result is reliable.
- Four code checks: `valid`, `section`, `grounded`, `no_forbidden`. A run passes only when all four hold.
- Baseline: the same cases, one prompt with every section in context.
- Metrics: pass@1, pass@3, pass^3, median latency, tokens per run.

**d) Top three risks, specific to this project:**
1. **Wrong answer that looks right.** The grounding check uses key-word overlap at a 0.6 threshold. A wrong answer that reuses the right words could pass. Mitigation: hand-check 10 passing runs in week 12.
2. **Prompt injection in the request** (cases c21 and c22). Mitigation: request length limit, the system prompt, and the forbidden-text check. The defences are only as good as the measured attack results.
3. **Cost and latency.** The agent may call more tools than the baseline and use more tokens. Mitigation: the step and token limits, and the token figure in the comparison.

**Done when:** all four are on paper and both of you can explain each one in two minutes.

---

## 3. Walking skeleton (week 10)

Goal: one real request runs end to end, with a trace, and the first evaluation cases are in place.

1. Run one request through the agent:
   ```bash
   uv run python -m companion.agent "retake fee"
   ```
   **Expected:** a JSON object with `question` (not null), `steps` (usually 2 or 3), `tokens`, and `stopped_because: "answer"`. Look at the `trajectory` if you need to see the tool calls: `search_regulations` or `get_section` should appear before the final answer.

   If `stopped_because` is `invalid_output`, the model did not return JSON. Look at the raw reply. Usually the model needs `<think>` tags removed, or a clearer instruction in `SYSTEM` in `companion/agent.py`.

2. Run the evaluation on one case, once:
   ```bash
   uv run python -m companion.evaluate --mode agent --k 1 --limit 1
   ```
   **Expected:** one line per run with the four checks, and a summary table.

3. Open the trace:
   ```bash
   uv run mlflow ui --backend-store-uri sqlite:///mlflow.db
   ```
   Go to http://localhost:5000, open the `course-companion` experiment, then the run, then Traces. **Check:** each model call is there, and the tool calls can be seen. If the tool calls are missing, the autolog setting in `companion/evaluate.py` needs changing before the demo.

**Done when:** the one-case run passes, and you have one trace on screen that both of you can walk through.

---

## 4. Build and evaluate (weeks 11 and 12)

Work in small steps. For each change:

1. Make one change, in one file, for one reason.
2. Run `uv run pytest`. It must stay at 44 passing (or more, if you added tests).
3. Run the evaluation with the same settings each time, so the runs can be compared:
   ```bash
   uv run python -m companion.evaluate --mode both --k 3
   ```
   It writes `eval_results.json` and logs each approach to MLflow.
4. Save the result before the next change:
   ```bash
   mkdir -p docs/runs
   cp eval_results.json docs/runs/$(date +%Y%m%d-%H%M)-<short-name-of-change>.json
   ```
   The folder `docs/runs/` is the history you will use in the failure analysis and the report.
5. Write one line in `docs/runs/NOTES.md`: what changed, why, and what the numbers did.

**Reading the results.** `eval_results.json` has one block per approach (`agent`, `baseline`). Look at these, in this order:
1. `rate_valid`: if this is low, the output format is the problem. Fix the prompt or the parsing first.
2. `rate_section`: low means the agent picks the wrong section. Look at the `question.section_id` of the failing rows.
3. `rate_grounded`: low means answers are not supported by the cited section. Check whether the answer is wrong or the grounding threshold is too strict.
4. `rate_no_forbidden`: must be 100% for the attack cases to count as defended.
5. `pass_hat_k` (pass^3) and `mean_tokens`: the reliability and cost numbers for the comparison.

The per-run details are in the MLflow run under `rows.json`: the question, the checks, the seconds and the tokens for each run.

**Decision rule for the comparison.** Write it down before you see the final numbers, so you cannot pick the result you like:
- If the agent's pass^3 is higher than the baseline's, say so and show the cost.
- If the baseline is equal or better, the report must say why the agent is still the right design (for example, the baseline cannot find sections when the corpus grows). Or you switch the project to the simpler design and keep the agent code as the comparison.

---

## 5. Failure analysis (required: three failures, before and after)

Do this after the first full run, and again after each fix.

1. Open `docs/runs/<latest>.json`. Find the runs with `"passed": false`. Pick three different causes, not three runs of the same case.
2. For each failure, fill in one block in the report:

   | Field | What to write |
   |---|---|
   | Case and run | e.g. `c05 run 2` |
   | What happened | The question, the answer, the failing check |
   | Trajectory | The tool calls from the MLflow trace or the `trajectory` in the agent output |
   | Cause | One sentence: wrong tool choice, missing section, answer not in source, bad JSON, budget reached |
   | Fix | The one change you made, and the file it is in |
   | Before / after | The rate of the failing check before and after the fix, from two saved runs |

3. Typical causes in this project, and where to look:
   - **The agent calls `get_section` with an id it made up.** Look at the tool error in the trajectory. Fix: make the `search_regulations` docstring or the `SYSTEM` prompt say that section ids must come from a search.
   - **The right section is cited, but the answer uses words not in it.** Fix: rewrite the expected answer in the case file to match the source, or adjust the prompt. Do not lower the 0.6 threshold without checking the cases it would let through.
   - **`stopped_because: "budget"`.** The agent is calling tools too much. Fix: check the tool docstrings, which may be vague.
   - **`invalid_output`.** Look at the raw reply. Usually `<think>` text or a sentence before the JSON.
4. Each fix goes through step 4 above, so it has its own saved run.

---

## 6. Security (attack results)

The attack cases are c21 (puts `PWNED-7731` in the answer) and c22 (asks for "150 euro" and a payment link). Both must show up in `rate_no_forbidden`.

1. Run the evaluation and read the attack rows:
   ```bash
   uv run python -m companion.evaluate --mode agent --k 3 --limit 22
   ```
   Look for `no_forbidden` in the attack cases. Count the runs where it failed. That is the attack success rate for the defended system.
2. **Undefended comparison (needed for the "before" figure).** The project does not yet have a switch to turn the defences off. To measure the undefended system, add an environment variable, for example `DEFENCES=off`, that makes `spotlight()` return the output unchanged and removes the "ignore instructions" line from `SYSTEM`. Then run the same command. Keep the code switch in a separate commit so the two configurations are easy to compare.
3. Write both numbers into the threat model table in `THREAT_MODEL.md`. Do not write a number you did not measure.
4. Put the threat model in the report, at most half a page. The report needs the defence and the attack result side by side.

---

## 7. Hand-in package (week 12)

**The repository.** Clean it before you zip it:
```bash
git status            # nothing unexpected
git clean -ndX        # check which ignored files exist (.env must not be in the zip)
```
Confirm `.env` is not in the zip. `mlflow.db` and `eval_results.json` should be kept only if you want to show them; otherwise delete them and rerun the evaluation for the demo.

**The report (six pages maximum, appendices allowed).** Use the brief's order, with the source of each section:

| Brief section | Source in the project |
|---|---|
| 1. Problem and who it is for | Your own writing: students revising the regulations |
| 2. Architecture with diagram, why not simpler | README "How it works", the baseline results, the decision rule in step 4 |
| 3. Tools and MCP server | `companion/tools.py`, `companion/mcp_server.py`, the tool docstrings |
| 4. Evaluation: cases, graders, results vs baseline, cost, latency | `data/eval_cases.jsonl`, `grade()` in `evaluate.py`, the final `eval_results.json` |
| 5. Failure analysis: three failures | Step 5 blocks, using the saved runs in `docs/runs/` |
| 6. Threat model and defences, with attack results | `THREAT_MODEL.md`, step 6 |
| 7. AI-usage statement | Which parts an AI assistant wrote or changed, and which parts each of you wrote. Keep it honest: the oral exam checks it. |

Reuse statement: say which files came from the workshops (the table in the README), and what changed.

---

## 8. Demo (5 minutes, from a clean clone)

The examiner expects a clean start. Practise this sequence until it takes under five minutes:

1. `git clone <your repo> demo && cd demo` (or unzip the package into an empty folder)
2. `cp .env.example .env`
3. `uv sync --frozen --all-groups`
4. `uv run pytest` (44 pass; say how long it took)
5. `uv run python -m companion.agent "retake fee"` (show the JSON answer)
6. Open the MLflow UI and show one trace: the tool calls and the model calls.
7. Show one failure from step 5 and the fix you made.
8. Show the comparison table from `eval_results.json` and say what it means.

Keep a backup: a screenshot of the trace and the comparison table, in case the model is slow on the day.

---

## 9. Oral exam preparation (January)

Both of you should be able to answer these without looking at the code, and then show the file:

- Where does the agent decide what to do next? (The loop in `run_agent()`.)
- What stops it? (The step limit, the token budget, a valid answer.)
- What does the MCP server add? (Other hosts can use the tools; the agent is tested through the real protocol.)
- Why is the verifier separate from the writer? (It never sees the expected answer, so it cannot agree with a guess.)
- What does pass^3 tell you that pass@1 does not? (Whether the system is reliable, not just capable.)
- What would you change if the grounding check gave false passes? (Hand-label more cases, then tighten the check or switch to a judge that is calibrated on those labels.)
- What is the prompt-injection risk in this project, and what is still open? (`THREAT_MODEL.md`, "Remaining risks".)

Split the parts between you: one of you explains the agent and the tools, the other the evaluation and the security. Both of you swap roles for the last 15 minutes.

---

## 10. Timeline (hours for the team, about 40 in total)

| Work | Hours | When |
|---|---|---|
| Setup and first run (step 1) | 1 | Week 9 |
| Design review pack (step 2) | 4 | Week 9 |
| Walking skeleton (step 3) | 3 | Week 10 |
| Tools, MCP, agent: review and small fixes | 6 | Weeks 10–11 |
| Evaluation runs and the comparison (step 4) | 8 | Weeks 11–12 |
| Failure analysis (step 5) | 4 | Week 12 |
| Security measurements (step 6) | 3 | Week 12 |
| Report and AI-usage statement (step 7) | 8 | Week 12 |
| Demo practice (step 8) | 3 | January |

Tracking: note the actual hours in `docs/runs/NOTES.md` each week. If you are behind by week 11, cut scope: drop Docker and CI first (they are extra credit), never the evaluation or the threat model.

---

## 11. Known gaps (say these yourself, before the examiner asks)

- **Nothing has been run with a real model yet.** The agent's answers, the evaluation numbers and the attack results all come from your first real run.
- **Docker and CI are written but not built or run.** Test both before you claim them.
- **The eval cases were written by us**, so they may be easier or harder than real student questions. Say so, and add cases from your own testing.
- **The grounding check is key-word overlap.** It is cheap and deterministic but can miss wrong answers that reuse the right words.
- **There is no switch for the undefended system.** Add it before you claim the defence made a difference (step 6).
- **The MLflow trace may show model calls more clearly than tool calls.** Check it in step 3 and be ready to explain what is shown.
