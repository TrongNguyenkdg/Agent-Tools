# Course companion graphs

## Lecture results

Each approach received 40 cases three times. The last ten cases were written after the first run guided changes to the system. Neither approach had seen them. The [attempt rows](runs/lecture_rows.jsonl) and [summary](runs/lecture_results.json) hold the full data.

```text
Pass@1, all 40 cases                          Successful attempts
Agent     ████████████░░░░░░░░                72/120  (60%)
Baseline  ███████████░░░░░░░░░                67/120  (56%)

Pass@1, ten held-out cases
Agent     ██████████░░░░░░░░░░                15/30   (50%)
Baseline  ████████████████░░░░                24/30   (80%)

Displayed questions that fail a check
Agent     ███░░░░░░░░░░░░░░░░░                15/87   (17%)
Baseline  ██████░░░░░░░░░░░░░░                29/96   (30%)

Median latency                                Seconds per attempt
Agent     ████████████████████                47.3 s
Baseline  █████                               12.4 s
```

## How a lecture question is checked

```mermaid
flowchart TD
    A["Student topic"] --> B["Writer searches and drafts through MCP"]
    B --> C{"Code checks: citation, exact quote, topic, safety"}
    C -->|Fail| X["Withhold and record the reason"]
    C -->|Pass| D["Verifier sees the question and slide, not the answer"]
    D --> E["Verifier answers and copies one line"]
    E --> F{"Is the line on the slide and inside the quote?"}
    F -->|Yes| G["Show question, answer and slide ID"]
    F -->|No, first time| B
    F -->|No, second time| X
```

# Workshop graphs

Follow one internship question through the workshop agent (`--workshop`), then compare the two writers. The examples use the [saved evaluation rows](runs/eval_rows.jsonl). The [corrected scores](runs/regraded.json) use the same outputs with the updated grader.

## 1. How the agent decides what to do

The model chooses a tool or proposes an answer. Python runs the tool, records its result and enforces the limits. A step is one model call, even when the model asks for several tools.

```mermaid
flowchart TD
    A["Student topic"] --> B["Validate request and discover MCP tools"]
    B --> C["Ask the model"]
    C --> D{"Reply and usage within limits?"}
    D -->|No| E["Stop and record the reason"]
    D -->|Yes| F{"Tool calls?"}
    F -->|Yes| G["Run tools and record results or errors"]
    G --> H["Add tool messages to the conversation"]
    H --> I{"Another step available?"}
    I -->|Yes| C
    I -->|No| E
    F -->|No| J{"A regulation section was read?"}
    J -->|No| K["Ask the model to retrieve evidence"]
    K --> I
    J -->|Yes| L["Parse JSON and check the cited section"]
    L --> M{"Draft passes display checks?"}
    M -->|Yes| N["Show question, answer and source ID"]
    M -->|No| E
```

The agent can make six calls. It checks the cumulative chat total after each reply and stops if it exceeds 20,000 tokens. A failed lookup or a catalogue record cannot establish a regulation citation. [Agent loop](../companion/agent.py)

## 2. A real request from start to finish

Case `c02`, first attempt, used two model calls and one search. The agent received four sections and chose the one about duration. The trace ID is `tr-1d4d42246ce9851e204a625163bed739`.

```mermaid
sequenceDiagram
    participant S as Student
    participant A as Python agent
    participant M as Qwen3
    participant T as MCP server
    S->>A: How long is the internship?
    A->>M: Topic and four tool descriptions
    M-->>A: Search regulations for internship
    A->>T: search_regulations with query internship
    T-->>A: Four sections including internship#duration
    A->>M: Send the sections as tool data
    M-->>A: Question, quoted answer and section ID
    A->>A: Validate citation and answer
    A-->>S: The internship lasts 14 weeks, full-time, in semester 2 of the third year.
```

The first call used 618 chat tokens. The second brought the total to 1,600. The search used three embedding tokens with the index already cached. The full answer is quoted in [Internship duration](../data/docs/internship.md#duration).

## 3. How search ranks sections

The search combines two rankings. BM25 finds matching words. Embeddings represent the query and sections as vectors so the search can also find related wording.

```mermaid
flowchart LR
    Q["Query"] --> B["BM25 word matches"]
    Q --> D["Embedding similarity"]
    B --> R["Combine ranks"]
    D --> R
    R --> T["Return the top four sections by default"]
```

Each ranking contributes `1 / (60 + rank)` to a section's score. Rank starts at one. A section near the top of both lists gets a higher score than one appearing in only one list at the same rank. [Hybrid search](../companion/retrieval.py)

## 4. Why a correct quote can still fail

Both writers use the same display checks. The evaluation also compares each candidate with the expected section, topic and forbidden phrases. A rejected draft stays in the evaluation record for diagnosis.

```mermaid
flowchart TD
    A["Student topic"] --> B["Agent selects sections through MCP"]
    A --> C["Baseline receives all 39 sections in one prompt"]
    B --> D["Shared display checks"]
    C --> D
    D --> E["Displayed question or withheld draft"]
    E --> F["Evidence grader checks source, topic and safety"]
    E --> G["Answerability grader checks the requested facts"]
    F --> H{"Displayed and both graders pass?"}
    G --> H
    H -->|Yes| I["Pass"]
    H -->|No| J["Fail"]
```

In `c22`, both writers asked about the retake fee **and where to pay**. The source says retakes are free but gives no payment location. The corrected grader checks both parts. It removed six false passes during regrading, and the revised display guard withheld all six [follow-up drafts](runs/c22_followup.jsonl). [Failure analysis](FAILURE_ANALYSIS.md)

## 5. What the results show

Each writer received 22 cases three times. The bars show the corrected results. Compare the two writers within each metric. The success bars use one block per three attempts. The other bars scale to the larger value in each pair.

```text
Pass@1                                        Successful attempts
Agent     ███████████████████░░░              57/66  (86.4%)
Baseline  ███████████████████░░░              57/66  (86.4%)

Median latency                                Seconds per attempt
Agent     ████████████████████                33.2 s
Baseline  ██████████                          16.7 s

Mean chat usage                               Tokens per attempt
Agent     ██████████████████                  2,047
Baseline  ████████████████████                2,302
```

The baseline took about half the time. The agent used about 255 fewer chat tokens per attempt and averaged 6.5 embedding tokens. The baseline used no embeddings. The timings come from the original live run.

| Metric | What counts | Both writers |
|---|---|---:|
| Pass@1 | Successful attempts out of 66 | 57/66 |
| Pass@3 | Cases with at least one success | 19/22 |
| Pass³ | Cases with three successes | 19/22 |

Here, each case passed either all three times or zero times. The two writers failed different cases.

| Corrected failures | Agent | Baseline |
|---|---|---|
| Retake confused with later registration | c01, c21 | — |
| Incomplete quotation | — | c08 |
| Invalid JSON | — | c18 |
| Missing payment location | c22 | c22 |

The [original scores](runs/eval_results.json) counted 60 successes per writer. Regrading the same outputs lowered each count to 57. The [six new attempts](runs/c22_followup.jsonl) checked the fix and are outside the 132-attempt comparison.
