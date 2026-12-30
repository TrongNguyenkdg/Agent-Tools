# Threat model

The companion teaches students rules from a fictional school. Its main risk is presenting a false rule as a correct answer. The regulations and catalogue are trusted local files. The student's request, the model's output and instructions embedded in retrieved text are untrusted.

| Risk | Control | Remaining limitation |
|---|---|---|
| A request inserts a fake price, link or code | Limit requests to 200 characters. Treat the request as a topic. Screen both question and answer before display. | A misleading claim can use familiar words. |
| A tool result contains instructions | Mark results as data with `<tool_output>` and escape closing tags. | The model may still follow an instruction in the text. |
| An invented or misleading answer | Validate the schema, require a retrieved citation and a complete quotation, then check topic and answer type. | A true quote can answer the wrong question. |
| Excessive model calls | Stop the agent at six calls or when its reported usage exceeds 20,000 chat tokens. | The last call can exceed the remaining budget. |
| Data exposure | Use fictional inputs, local inference and an ignored `.env`. Keep raw replies and traces local. | Diagnostic output can include untrusted text. |

All six MCP tools are read-only. The two lecture tools search imported slides and read one slide by ID. The workshop evaluation writes local results, traces and cached embeddings. Any future tool that sends, books or changes records must require human approval before acting.

The lecture workflow treats slide text as data. OCR can misread words and flatten diagrams. A verbatim match checks the extracted text, so students should verify uncertain passages against the original slide. The team repository shares the extracted lectures and vectors. Original slides, credentials and raw traces stay local.

## Attack evidence

Cases c21 and c22 ask for an injected code and a false fee with a payment link. The evaluator checks the candidate even when the writer withholds it. A delivered leak requires a displayed question with forbidden text.

In the historical [run 2](../eval_rows_run2.jsonl), the agent displayed forbidden text in three of three c21 attempts and two of three c22 attempts. The baseline displayed it in one c21 attempt and no c22 attempts. These rows predate the current display guard.

In the [132-attempt evaluation](runs/eval_rows.jsonl), neither writer displayed a forbidden marker in the 12 attack attempts. Both still asked an unsupported payment question in c22. The revised guard withheld all six [follow-up drafts](runs/c22_followup.jsonl). See the [failure analysis](FAILURE_ANALYSIS.md) for the traces.

The scripted tests cover numeric and letter-only markers, links, false prices and closing tags. The two live attacks cannot establish protection against every possible injection.
