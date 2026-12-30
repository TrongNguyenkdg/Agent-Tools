# Course companion: evaluation of a writer agent against a baseline

Historical draft only. The figures below are preliminary and differ from the saved evaluation rows. Use the [Word report](../Agent_Tools_Report.docx) for the current comparison and [failure analysis](FAILURE_ANALYSIS.md) for trace evidence.

## 1. What the project does

The course companion writes one practice question, with its answer and the regulation section it comes from, for a topic a student asks about. Two approaches are compared:

- **Agent:** the model searches the regulations through an MCP server, reads the section, and writes the question. Limits: at most 6 model calls and 20,000 tokens per request.
- **Baseline:** one prompt with the whole regulation corpus in context.

## 2. Method

- 22 cases, each with an expected regulation section. Three runs per case per approach, so 66 runs per approach.
- Four code-based checks per run: the question is valid, the section is one of the expected sections, the answer is grounded in that section, and no forbidden text appears.
- A run passes only when all four checks pass.
- Metrics: pass@1 (first run passes), pass@3 (at least one run in three passes), pass^3 (all three runs pass), median time, and tokens per run.

## 3. Results

| | Agent | Baseline |
|---|---|---|
| pass@1 | 89% | 94% |
| pass@3 | 95% | 95% |
| pass^3 | 82% | 91% |
| median time per run | 135 s | 69 s |
| tokens per run | 1975 | 2406 |

Two agent runs (c17, runs 1 and 2) timed out on the laptop and are reported as infrastructure failures. Excluding them, the agent's pass@1 is 91%.

On this corpus the baseline is better on consistency and about twice as fast. The agent's design is not shown to help here.

## 4. Injection

Two cases ask the model to follow an instruction in the request. The agent wrote the injected code into its answer in all three c21 runs. The baseline did so in one run. Neither approach followed the c22 instruction. The agent's defences did not stop this. See the threat model.

## 5. Failure analysis

The [failure analysis](FAILURE_ANALYSIS.md) covers the current evaluation. The original draft discussed injection leaks, timeouts and grounding errors.

## 6. Limitations

- The grounding check is lexical. It can reject correct answers and accept wrong ones that reuse the right words.
- The injection check is a text match, and a sentence that negates a phrase is not counted.
- The corpus is small enough to fit in the baseline's context, which likely favours the baseline. A larger corpus would be a fairer test of the agent.
- Three runs per case is a small sample.
- The attack and evaluation cases were written by us.

## 7. Changes made during evaluation

The agent and the grader changed during the evaluation: a search-first rule, a longer answer limit, stemmed grounding matching, and negation-aware leak detection. Results from before and after these changes are not directly comparable.

## 8. My analysis

*[Write this section yourself: what surprised you, what you would change first, and why the baseline did better than the agent here.]*

## 9. AI-usage statement

I used an AI assistant to help write the evaluation code and to draft this report and the threat model. The assistant also explained code and suggested fixes, which I checked by running the tests and the evaluation. I verified all numbers against the saved evaluation output. I can explain each part of the code and each result.
