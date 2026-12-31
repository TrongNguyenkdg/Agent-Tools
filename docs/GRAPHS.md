# Course companion in diagrams

Start with the first diagram. It shows the idea of the whole project. The others zoom in on one part each.

## 1. How a question is checked

```mermaid
flowchart TD
    A["Student topic"] --> B["Writer searches the slides and drafts a question"]
    B --> C{"Code checks: slide, exact quote, topic, safety"}
    C -->|Fail| X["Do not show it, and record the reason"]
    C -->|Pass| D["Verifier sees the question and the slide, not the answer"]
    D --> E["Verifier answers and copies the lines it used"]
    E --> F{"Are those lines on the slide and inside the writer's quote?"}
    F -->|Yes| G["Show question, answer and slide ID"]
    F -->|No| X
```

The verifier never sees the writer's answer. Otherwise it could simply agree with it.

## 2. How the writer decides what to do

The model chooses: call a tool, or give a final answer. Our Python code runs the tool, keeps a record and stops the loop when a limit is reached. One step is one model call.

```mermaid
flowchart TD
    A["Student topic"] --> B["Get the tool list from the MCP server"]
    B --> C["Ask the model"]
    C --> D{"Reply received and within the token budget?"}
    D -->|No| E["Stop and record the reason"]
    D -->|Yes| F{"Does the model want a tool?"}
    F -->|Yes| G["Run the tool and add its result to the conversation"]
    G --> I{"Steps left?"}
    I -->|Yes| C
    I -->|No| E
    F -->|No| J{"Has it read a slide?"}
    J -->|No| K["Tell it to search first"]
    K --> I
    J -->|Yes| L{"Does the draft pass the code checks?"}
    L -->|Yes| N["Send it to the verifier"]
    L -->|No| E
```

There is one exception that the diagram leaves out. If the answer is not an exact quote, the writer gets the numbered lines of the slide once and may pick a line.

The limits are six model calls and 20,000 chat tokens, and the verifier's call counts too. You can find the loop in `run_agent` in [agent.py](../companion/agent.py).

## 3. One real request from start to finish

This is case l08 from the [final run](runs/lecture_final_rows.jsonl), trace `tr-25c9ff982d1beb19b5af878b4471dc36`.

```mermaid
sequenceDiagram
    participant S as Student
    participant A as Our Python code
    participant M as Qwen3
    participant T as MCP server
    S->>A: How does the stdio transport work?
    A->>M: The request and two tool descriptions
    M-->>A: Call search_material with the same words
    A->>T: search_material
    T-->>A: Six slides, agents-week-2#slide-9 first
    A->>M: The slides, marked as data
    M-->>A: Question, quoted answer and slide ID
    A->>A: Check slide, quote, topic and safety
    A->>M: New conversation with only the question and slide 9
    M-->>A: The line that answers the question
    A->>A: Is that line inside the quote? Yes
    A-->>S: The host starts the server as a subprocess and talks over stdin and stdout.
```

| Model call | What it did | Chat tokens so far |
|---|---|---:|
| 1 | Choose the search | 466 |
| 2 | Write the question | 2,139 |
| 3 | Verify it | 2,433 |

Most tokens go to the six slides in the second call. You can read the answer on [slide 9](../data/lectures/agents-week-2.md#slide-9).

## 4. How the search ranks slides

We make two rankings and combine them. BM25 looks for the same words. Embeddings turn text into numbers, so they can also find a slide that says the same thing in other words.

```mermaid
flowchart LR
    Q["Query"] --> B["BM25: same words"]
    Q --> D["Embeddings: similar meaning"]
    B --> R["Combine the two rankings"]
    D --> R
    R --> T["Return the best six slides"]
```

A slide gets `1 / (60 + rank)` points from each ranking, where the best slide has rank 1. A slide near the top of both lists therefore beats a slide that is in only one of them. This is called reciprocal rank fusion, and it is on [slide 26](../data/lectures/agents-week-2.md#slide-26). See `search` in [retrieval.py](../companion/retrieval.py).

If the six slides are too long together, slide six is dropped first and then slide five.

## 5. How the two approaches are compared

```mermaid
flowchart TD
    A["The same request"] --> B["Agent: searches, writes and verifies"]
    A --> C["Baseline: one search and one prompt"]
    B --> D["The same code checks"]
    C --> D
    D --> E["Question shown, or draft withheld"]
    E --> F{"Shown, and are the slide, quote, topic and expected fact right?"}
    F -->|Yes| I["Pass"]
    F -->|No| J["Fail"]
```

We keep a withheld draft in the results. That is how we can count how many good questions the verifier held back.

## 6. The results

Each approach got 50 requests three times. The last ten requests were written after our last change, so neither approach had been tuned on them. The numbers come from the [final run](runs/lecture_final_rows.jsonl) ([summary](runs/lecture_final_results.json)) with commit `4db8184`.

```text
Passed, all 50 cases                          Successful attempts
Agent     ███████████████░░░░░                111/150 (74%)
Baseline  ████████████░░░░░░░░                93/150  (62%)

Passed, ten new cases
Agent     ████████████░░░░░░░░                18/30   (60%)
Baseline  ████████████░░░░░░░░                18/30   (60%)

Shown questions that fail a check             Shorter is better
Agent     ██░░░░░░░░░░░░░░░░░░                10/121  (8%)
Baseline  ██████░░░░░░░░░░░░░░                37/130  (28%)

Median time                                   Seconds per attempt
Agent     ████████████████████                38.6 s
Baseline  ███████                             13.0 s
```

The agent has the better totals, but it is slower. On the new cases there is almost no difference: 3 of 21 shown questions fail a check for the agent and 4 of 22 for the baseline. The [failure analysis](FAILURE_ANALYSIS.md#final-run) explains why.
