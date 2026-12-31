# Diagrams

The [README](../README.md#how-it-works) has the overview. These three diagrams show the loop, one real request and the search.

## The writer's loop

The model chooses to call a tool or to give its answer. Our Python code ([`run_agent`](../companion/agent.py)) runs the tool and stops the loop at a limit.

```mermaid
flowchart TD
    A["Topic"] --> C["Ask the model"]
    C --> D{"Within six calls and 20,000 tokens?"}
    D -->|No| E["Stop and record the reason"]
    D -->|Yes| F{"Does the model want a tool?"}
    F -->|Yes| G["Run the tool through MCP and add the result"]
    G --> C
    F -->|No| J{"Has it read a slide?"}
    J -->|No| K["Ask it to search first"]
    K --> C
    J -->|Yes| L{"Does the draft pass our code checks?"}
    L -->|Yes| N["Send it to the verifier"]
    L -->|No| E
```

When the answer is not an exact quote, the writer gets the numbered lines of the slide once and picks one.

## One real request

Case l08 from the [final run](runs/lecture_final_rows.jsonl), trace `tr-25c9ff982d1beb19b5af878b4471dc36`:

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

It took three model calls and 2,433 chat tokens. Most of them were the six slides.

## The search

```mermaid
flowchart LR
    Q["Query"] --> B["BM25: same words"]
    Q --> D["Embeddings: similar meaning"]
    B --> R["Combine the two rankings"]
    D --> R
    R --> T["Best six slides"]
```

A slide gets `1 / (60 + rank)` points from each ranking, so a slide near the top of both lists beats a slide that is in only one. This is reciprocal rank fusion ([slide 26](../data/lectures/agents-week-2.md#slide-26)).
