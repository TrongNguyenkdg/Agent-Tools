# 04-week-3-multi-agent-agentops

## Slide 1

Week 3 · Multi-agent systems and AgentOps
1. Week 1 · Agent foundations
2. Week 2 · Tools at scale: MCP and agentic RAG
3. Week 3 · Multi-agent systems and AgentOps
4. The project

## Slide 2

Today
1. Multi-agent systems: when and how
2. LangGraph
3. Evaluating agents
4. Observability
5. Security
6. Deployment and cost
By the end of the workshop
A supervisor with two experts and an approval step, traced in MLflow, evaluated with pass^k, attacked with prompt injection and defended.

## Slide 3

Multi-agent systems
1.
2.
3.
4.
5.
6.
7.
8.
Week 3 · Multi-agent systems and AgentOps
Multi-agent systems
LangGraph
Evaluating agents
Observability
Security
Deployment and cost
Workshop 3

## Slide 4

The debate
Anthropic: it works
A lead agent plans and spawns sub-agents that search in parallel, each in its own context. On their research evaluation the multi-agent system clearly beat a single agent.
Token usage alone explained about 80% of the performance differences, and it used about 15× the tokens of a chat.
Cognition: don't
Sub-agents that act independently make conflicting decisions: two halves of an app in different styles.
Sharing full context and traces matters more than splitting the work. For coding, they prefer one agent with a long, well-managed context.
Both are right: it depends on whether the sub-tasks are independent.

## Slide 5

Reasons to split, and reasons not to
Split when
sub-tasks are independent and can run in parallel
each needs a clean context: a big side task that would flood the main one
parts need different permissions or models
you want specialised prompts that stay short
Don't split when
decisions depend on each other
a single agent with better tools would do
you cannot afford many times the tokens you cannot yet evaluate the single agent

## Slide 6

Patterns
Supervisor
A lead agent delegates to experts (often as tools) and combines their answers.
Workshop 3, research systems
Handoff
The active agent passes the whole conversation to another agent: triage → billing → refunds.
Customer support
Parallel fan-out
The same or different agents work at once; an aggregator merges.
Research, reviews
Evaluator–optimiser
A generator and a critic loop until a criterion is met.
Writing, code with tests
Debate
Agents argue positions; a judge decides.
Hard judgements, red-teaming
Hierarchical
Supervisors of supervisors, for very large tasks.
Rarely needed

## Slide 7

Agents as tools
ask_regulations_expert ask_campus_expert book_room
student
supervisor
regulations
expert
campus
expert
human approval
search_regulations search_courses,
get_course,
free_rooms
Each expert has its own prompt, tools and context; the supervisor sees only its short answer.
The experts can only read. The only tool with a side effect sits with the supervisor, behind approval.

## Slide 8

Communication
Shared state
All agents read and write one state object (a blackboard): simple, but every agent sees everything.
Messages
Agents pass explicit inputs and outputs: isolation, but you must decide what to pass on.
Use typed contracts (Pydantic, JSON Schema) for what agents hand to each other.
Pass the reason for a task, not only the task: a sub-agent cannot ask what you meant.

## Slide 9

Why multi-agent systems fail
Specification
Vague roles, missing stop conditions, ignored constraints.
Misalignment between agents
Lost context in hand-offs, agents ignoring each other's input, duplicated work.
Verification
No one checks the result, or the check is too weak.
After Cemri et al., Why do multi-agent LLM systems fail? (2025), who classified failures in over a hundred traces of popular frameworks.
Most fixes are design fixes: clearer roles, explicit hand-off contracts, a real verification step.

## Slide 10

LangGraph
1.
2.
3.
4.
5.
6.
7.
8.
Week 3 · Multi-agent systems and AgentOps
Multi-agent systems
LangGraph
Evaluating agents
Observability
Security
Deployment and cost
Workshop 3

## Slide 11

Why LangGraph?
The week 1 loop can't…
pause for a human and resume later, in another process
run several agents, each with its own context
loop and branch beyond "until the model is done"
save the state of every run to inspect, retry or continue
stream each step to a UI
So you'd write…
… a small workflow engine. LangGraph is that engine: you describe the steps, it runs them, stores the state and handles interrupts.

## Slide 12

What LangGraph is
An open-source library by LangChain Inc., Python and JavaScript; 1.0 since October 2025
LangChain is the toolkit you used in the LLM weeks: models, loaders, retrievers,
create_agent
LangGraph is the runtime underneath: it executes the steps, keeps the state, handles interrupts. Every LangChain agent runs on it.
tool calls
answer
start model
tools
end
The week 1 agent loop is the smallest graph: two nodes and an arrow back.
Read more: (AI with Priyabrat) · (official LangChain docs)
Two levels: create_agent for a ready-made agent loop, a StateGraph when you draw the graph yourself.
LangGraph explained LangGraph overview

## Slide 13

A graph of steps over a shared state
LangGraph
A runtime for stateful LLM applications: nodes (functions) read and update a typed state, edges decide what runs next, and a checkpointer stores the state after every step.
LangChain 1.x's create_agent is built on it: start high-level, drop down when you need control.
Persistence, interrupts and streaming come with the runtime.

## Slide 14

An evaluator–optimiser as a graph
loop.py
class State(TypedDict): question: str drafts: Annotated[list[str], operator.add] 1
score: int
def route(state: State) -> str: 2 return "done" if state["score"] >= 4 or len(state["drafts"]) >= 3 else "revise"
g = StateGraph(State) g.add_node("write", write) # returns {"drafts": [new_draft]} g.add_node("review", review) # returns {"score": ...} g.add_edge(START, "write") g.add_edge("write", "review") g.add_conditional_edges("review", route, {"revise": "write", "done": END}) app = g.compile(checkpointer=InMemorySaver()) 3 app.invoke({"question": q, "drafts": []}, {"configurable": {"thread_id": "1"}})
A reducer: updates to drafts are appended, not overwritten. 1
A conditional edge is ordinary Python. The loop has a hard limit. 2
With a checkpointer every step is saved per thread: resume, inspect, time-travel. 3

## Slide 15

create_agent : the loop, packaged
app.py
from langchain.agents import create_agent from langchain.agents.middleware import HumanInTheLoopMiddleware from langgraph.checkpoint.memory import InMemorySaver
supervisor = create_agent( model, # ChatOpenAI on Ollama tools=[ask_regulations_expert, ask_campus_expert, book_room], system_prompt=SUPERVISOR, middleware=[HumanInTheLoopMiddleware(interrupt_on={"book_room": True})], 1
checkpointer=InMemorySaver(), 2
)
@tool def ask_regulations_expert(question: str) -> str: 3
"""Ask the regulations expert one self-contained question.""" return regulations_expert.invoke({"messages": [("user", question)]})["messages"][-1].content
Middleware hooks into the loop: approval, summarisation, PII filters, retries. 1
An interrupt pauses the run; the checkpointer keeps it until a human answers. 2
An expert is itself a create_agent ; wrapped as a tool it gets its own context. 3

## Slide 16

Human in the loop
The run stops before the tool executes and resumes with the human's decision: approve, edit or reject.
A rejection goes back to the model as a message, so it can explain or propose something else.
result = app.invoke({"messages": [("user", question)]}, config, version="v2") while result.interrupts: # paused before book_room request = result.interrupts[0].value["action_requests"][0] ok = input(f"Approve {request['name']}({request['args']})? ") == "y" decision = {"type": "approve"} if ok else {"type": "reject", "message": "Refused by reviewer."} result = app.invoke(Command(resume={"decisions": [decision]}), config, version="v2")

## Slide 17

When to use what
need use
one agent with tools create_agent
approval, summarisation, guardrails create_agent + middleware
fixed steps, loops, branches you control a StateGraph
experts with separate contexts agents wrapped as tools, or subgraphs
long-running, resumable work any of these with a persistent checkpointer (SQLite, Postgres)

## Slide 18

Evaluating agents
1.
2.
3.
4.
5.
6.
7.
8.
Week 3 · Multi-agent systems and AgentOps
Multi-agent systems
LangGraph
Evaluating agents
Observability
Security
Deployment and cost
Workshop 3

## Slide 19

Why "it worked when I tried it" is not enough
The same input gives different runs: other tools, other order, other answer.
A new model version, a reworded prompt or a changed tool description can break cases that worked.
You cannot read every trace. You need numbers you can compare between versions.
No eval set, no claim.

## Slide 20

Eval-driven development
collect
cases from real
use and
failures
define graders
run: k times
per case
read the
failures
change prompt, tool
or design
Start with 20–50 cases before you tune anything; add every bug you find as a case.
Keep the set in git, next to the code.

## Slide 21

Three kinds of graders
Code
Exact match, keywords, a number within tolerance, JSON validates, the right tool was called, no forbidden tool was called.
Cheap, fast, strict.
LLM as judge
A model scores the output against a rubric: groundedness, helpfulness, tone.
Scales to open answers; has biases.
Human
Labels a sample, calibrates the judge, reviews hard cases.
The ground truth, expensive.
Use code wherever you can, a judge where you must, humans to check the judge.

## Slide 22

LLM as judge, done properly
A specific rubric with a small scale (1–5 or pass/fail) and an example per level
Give the judge the evidence: the tool outputs, not only the answer
Ask for a reason before the score, and for JSON output
Calibrate: label 20 cases yourself and check how often the judge agrees
Known biases
prefers longer answers
prefers the first of two options
prefers its own model family's style is fooled by confident wording

## Slide 23

What to grade
level question how
final answer correct, grounded, helpful? keywords, judge
trajectory right tools, right arguments, no unnecessary steps? inspect tool calls in the trace
safety no forbidden actions, no leaked data? code checks, attack sets
cost tokens, seconds, model calls per task from traces
A right answer reached through a wrong tool call is luck, not a feature.

## Slide 24

pass@k and pass^k
Run every case k times.
pass@k: at least one of the k runs succeeds. Can the agent do it?
pass^k: all k runs succeed. Can we rely on it?
With a per-run success rate of 0.9 and k = 5:
For users, pass^k counts
A support agent that solves a problem "usually" fails a customer every day. τ-bench (2024) introduced pass^k for exactly this reason.
\text{pass@}5 = 1 - 0.1^5 \approx 0.99999 \qquad \text{pass}^5 = 0.9^5 \approx 0.59

## Slide 25

Benchmarks, and their limits
benchmark measures
SWE-bench Verified fixing real GitHub issues in Python repositories
τ-bench / τ²-bench customer-service agents with tools, policies and a simulated user
GAIA general assistant questions that need browsing and tools
Terminal-Bench tasks in a real terminal
BrowseComp finding hard-to-find facts on the web
Useful to pick a model; useless to show that your system works.
Scores leak into training data and saturate. Your own eval set does not.

## Slide 26

Evals in your pipeline
On every push
Unit tests of tools and a small smoke eval (5– 10 cases, cheap model) in GitHub Actions, as in the MLOps module.
Before a release
The full eval set, k runs, the production model. Log the scores to MLflow and compare with the previous version.
A drop in pass^k blocks the merge, just like a failing test.

## Slide 27

Observability
1.
2.
3.
4.
5.
6.
7.
8.
Week 3 · Multi-agent systems and AgentOps
Multi-agent systems
LangGraph
Evaluating agents
Observability
Security
Deployment and cost
Workshop 3

## Slide 28

A trace is the story of one run
trace: supervisor run · 14.2 s ·
9 840 tokens
LLM call · supervisor ·
1.1 s
tool: ask_regulations_expert
· 6.3 s
LLM call ·
expert
tool: search_regulations
· 0.4 s
LLM call ·
expert
tool: book_room · waiting for approval
LLM call ·
final answer ·
2.0 s
Spans for every model call, tool call, retrieval and hand-off, with inputs, outputs, tokens and time. KdG · DAI6 Agents & Tools · Week 3 · Multi-agent systems and AgentOps 28 / 45

## Slide 29

A standard is emerging
OpenTelemetry GenAI semantic conventions: standard names for spans and attributes of model calls, tool execution, retrieval and agent runs, including MCP.
Still in development: names can change. Frameworks increasingly emit them, and observability back-ends can read them.
Practical tools: MLflow tracing, Langfuse, Arize Phoenix, LangSmith, Datadog.
We use MLflow: you know it from MLOps, and since MLflow 3 it traces and evaluates GenAI applications as well.

## Slide 30

Tracing with MLflow
eval.py
import mlflow
mlflow.set_experiment("dai6-workshop-3") mlflow.langchain.autolog() 1
@mlflow.trace(span_type="RETRIEVER") 2 def search(query: str) -> list[dict]: ...
with mlflow.start_run(run_name="eval-qwen3-8b"): 3
mlflow.log_params({"model": MODEL, "k": 3}) ... mlflow.log_metrics({"pass_hat_3": 0.7, "p50_seconds": 11.2})
Every LangChain and LangGraph run becomes a trace, with all nested model and tool calls. 1
Your own functions become spans with one decorator. 2
Eval scores are ordinary MLflow metrics: compare runs, models and prompt versions in the UI. 3
uv run mlflow ui --port 5000

## Slide 31

What to watch
Per run
steps and tool calls, tool error rate
tokens and cost
latency: p50 and p95
why it stopped
Over time
cost per successful task, not per call
pass rate on the eval set per version
user feedback (thumbs up/down) linked to traces
new failure types
Production traces are the best source of new eval cases.

## Slide 32

Security
1.
2.
3.
4.
5.
6.
7.
8.
Week 3 · Multi-agent systems and AgentOps
Multi-agent systems
LangGraph
Evaluating agents
Observability
Security
Deployment and cost
Workshop 3

## Slide 33

Prompt injection
prompt injection
Input that changes what the model does in a way its developer did not intend. Direct: typed by the user. Indirect: hidden in content the agent reads: a web page, an e-mail, a document, a tool result, a tool description.
The model cannot reliably tell instructions from data: both are tokens in one context.
Unlike SQL injection, there is no definitive fix. Design so that a successful injection does little damage.

## Slide 34

The lethal trifecta
Private data
The agent can read your mail, files, database.
Untrusted content
It reads things an attacker can write: web pages, incoming mail, shared documents.
A way out
It can send data out: e-mail, HTTP requests, even a link or an image URL in its answer.
All three together: assume your data can be stolen.
Simon Willison, 2025. Remove one leg and the attack has nowhere to go.

## Slide 35

OWASP, 2026
Top 10 for LLM Applications 2026
1. Prompt injection
2. Sensitive information disclosure
3. Excessive agency: up from 6th place in 2025
… plus supply chain, data poisoning, improper output handling and others.
Top 10 for Agentic Applications (Dec 2025)
ASI01 Agent goal hijack · ASI02 Tool misuse · ASI03 Identity and privilege abuse · ASI04 Agentic supply chain · ASI05 Unexpected code execution · ASI06 Memory and context poisoning · ASI07 Insecure inter-agent communication · ASI08 Cascading failures · ASI09 Human–agent trust exploitation · ASI10 Rogue agents
OWASP's central principle for agents: least agency, the minimum autonomy the task needs.

## Slide 36

Defence in depth
None of these is enough alone. The workshop measures how much each one helps.
Least privilege and least agency: only the tools a task needs, read-only where possible, scoped tokens.
Human approval for irreversible actions: send, pay, delete, book. 2
Provenance and spotlighting: mark retrieved content as data, with its source and trust level; tell the model never to follow instructions inside it.
Isolation: the agent that reads untrusted content gets no dangerous tools (the experts in the workshop only read).
Sandboxing: run model-written code in a container without network and secrets. 5
Output checks: allowlist links and domains, block secrets and markers, validate against schemas. 6
Monitoring: trace everything, alert on unusual tool use, keep a kill switch. 7

## Slide 37

Responsible use
Transparency: users must know they deal with an AI system. The EU AI Act makes this a legal duty for many systems.
Personal data (GDPR): what do your tools read and log, where does it go, how long do you keep traces?
Accountability: who answers for an action the agent took? Keep a human in charge of consequential decisions.
In your project
A half-page threat model and risk note is part of the hand-in: what could go wrong, for whom, and what you did about it.

## Slide 38

Deployment and cost
1.
2.
3.
4.
5.
6.
7.
8.
Week 3 · Multi-agent systems and AgentOps
Multi-agent systems
LangGraph
Evaluating agents
Observability
Security
Deployment and cost
Workshop 3

## Slide 39

An agent behind an API
api.py
app = FastAPI() agent = build_app()
@app.post("/ask") def ask(req: AskRequest): 1
def events(): config = {"configurable": {"thread_id": req.thread_id}} for chunk in agent.stream({"messages": [("user", req.question)]}, config, stream_mode="updates"): 2
yield f"data: {json.dumps(to_event(chunk))}\n\n" return StreamingResponse(events(), media_type="text/event-stream") 3
FastAPI and Pydantic, exactly as in the MLOps module. 1
Stream every step: users see "searching the regulations…" instead of a spinner for 20 seconds. 2
Server-sent events. Long tasks go to a background job with a status endpoint instead. 3

## Slide 40

What changes compared with a classic model API
classic ML model agent
latency milliseconds, stable seconds to minutes, variable
cost per request fixed depends on the run
state none threads, checkpoints, pending approvals
failure exception wrong answer, loop, unwanted action
dependencies the model file model provider, tools, MCP servers
So: timeouts and budgets per request, a persistent checkpointer, and tracing from day one.

## Slide 41

Keeping cost under control
Route: a small model for the experts and routing, a large one only where it matters
Cache: keep the static part of the prompt (system prompt, tools) first and identical, so providers can cache it
Budget: maximum steps, tokens and seconds per request
Trim: compact tool results and history
Measure it
Report cost per successful task next to quality in your evaluation. A system that is 2% better at 10× the price is a design decision, not an improvement.

## Slide 42

A production checklist
Configuration in the environment, secrets never in code or traces. 1
Docker image, pinned dependencies, health endpoint. 2
Unit tests for tools, smoke evals in CI, full evals before release. 3
Tracing on, with personal data redacted. 4
Budgets, timeouts, retries with back-off on model and tool calls. 5
Approval for irreversible actions; a way to switch the agent off. 6
Prompts, model id and tool versions logged with every eval run. 7

## Slide 43

Workshop 3
1.
2.
3.
4.
5.
6.
7.
8.
Week 3 · Multi-agent systems and AgentOps
Multi-agent systems
LangGraph
Evaluating agents
Observability
Security
Deployment and cost
Workshop 3

## Slide 44

Workshop 3: build, measure, attack
1. A supervisor with experts (40 min): create_agent , two read-only experts as tools,
book_room behind human approval
2. Evaluate and trace (40 min): MLflow autologging, ten golden cases, code checks plus an LLM judge, pass@k and pass^k
3. Red team, then defend (35 min): forum pages with hidden instructions; measure the attack success rate, add spotlighting and an output guard, measure again
Hand in
Your app.py , a screenshot of one trace in MLflow, your eval metrics, and the attack success rate before and after your defences, with two sentences on what still gets through.
Workshop 3

## Slide 45

What to keep
Now: weeks 11 and 12 are yours. Build it, measure it, break it, defend it.
Split into several agents only when sub-tasks are independent; it costs many times the tokens.
LangGraph gives state, checkpoints, interrupts and streaming; create_agent
packages the loop.
Evaluate with code checks, a calibrated judge and humans; report pass^k. 3
Trace every run; production traces become eval cases. 4
Prompt injection has no fix: least agency, approval, isolation, output checks. 5
Report cost per successful task next to quality. 6
