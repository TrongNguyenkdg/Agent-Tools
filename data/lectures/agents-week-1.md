# 02-week-1-foundations

## Slide 1

Week 1 · Agent foundations
1. Week 1 · Agent foundations
2. Week 2 · Tools at scale: MCP and agentic RAG
3. Week 3 · Multi-agent systems and AgentOps
4. The project

## Slide 2

Today
1. What an agent is, in 2026
2. Workflows or agents?
3. How tool calling works
4. Designing tools
5. Context engineering
6. Frameworks
By the end of the workshop
You have written a tool-calling agent in plain Python, made it robust, and measured whether the problem needed an agent at all.

## Slide 3

What an agent is
1.
2.
3.
4.
5.
6.
7.
8.
Week 1 · Agent foundations
What an agent is
Workflows or agents?
How tool calling works
Designing tools
Context engineering
Frameworks
Workshop 1

## Slide 4

A working definition
agent
An LLM that uses tools in a loop: it decides which action to take, sees the result, and decides again, until the task is done.
The model chooses the next step; your code executes it.
The number of steps is not known in advance.
"Agentic" is a spectrum, not a yes/no.
Anthropic, Building effective AI agents (Dec 2024): agents are "systems where LLMs dynamically direct their own processes and tool usage".

## Slide 5

Agents you can use today
Coding agents
Claude Code, OpenAI Codex, GitHub Copilot agent mode, Cursor: read a repository, edit files, run the tests, iterate.
Research agents
"Deep research" modes: plan searches, read dozens of pages in parallel, write a report with citations.
Computer-use agents
Operate a browser or a desktop through screenshots, clicks and typing: forms, bookings, back- office work.
What they share: a model, a set of tools, a loop, and a stop condition.

## Slide 6

Chatbot, workflow, agent
Chatbot
One model call per user turn. No actions.
Workflow
LLM calls and tools on paths you wrote in code. The order is fixed.
Agent
The model decides the path: which tool, how often, when to stop.
more predictable
cheaper easier to
test
chatbot workflow agent
more flexible
more expensive
harder to
test

## Slide 7

The agent loop
tool call
result
final answer
max steps / budget
task model
your code runs the tool
done
stop
The model only proposes a tool call: a name and JSON arguments.
Your code decides whether to run it, runs it, and returns the result.
The loop needs a stop condition besides "the model is done".

## Slide 8

Why this works now
Native tool calling: models are trained to emit structured tool calls, no regex parsing of "Action:" lines.
Reasoning models: "thinking" before acting is built in.
Long context: room for tools, history and results.
Open protocols: MCP, Agent Skills, AGENTS.md, A2A.
Good open models with tool support run on a laptop: Qwen3, gpt-oss.
Small but real
A local 8B model with three good tools beats a large model with none on questions about your data. Today's workshop shows it.

## Slide 9

Why agents still fail
Errors compound. If each step is right 95% of the time:
Ten steps, and 4 out of 10 runs go wrong somewhere.
Cost. Agents use about 4× the tokens of a chat, multi-agent systems about 15× (Anthropic, 2025).
Other failure modes
Loops: the same tool call over and over
Wrong tool, or right tool with wrong arguments
Giving up early, or never giving up
Trusting text in a tool result as if it were an instruction
Make every step reliable before you add steps.
0.95^{10} \approx 0.60

## Slide 10

Workflows or agents?
1.
2.
3.
4.
5.
6.
7.
8.
Week 1 · Agent foundations
What an agent is
Workflows or agents?
How tool calling works
Designing tools
Context engineering
Frameworks
Workshop 1

## Slide 11

Five workflow patterns, then the agent
Most "agent" problems are solved by one of these. Anthropic, Building effective AI agents (2024).
1. Prompt chaining: fixed steps, each LLM call works on the previous output
2. Routing: classify the input, send it to a specialised path
3. Parallelisation: split the work (sectioning) or ask several times and vote
4. Orchestrator–workers: one LLM splits the task at run time, workers do the parts
5. Evaluator–optimiser: one LLM generates, another critiques, repeat
6. Agent: the model decides every next step itself

## Slide 12

Prompt chaining and routing
input LLM: outline check LLM: write output
Chaining: e.g. outline, check the outline in code, then write. Trades latency for accuracy per step.
ticket LLM: route
refund flow
technical
flow
human
Routing: e.g. support tickets per category, or easy questions to a small model.

## Slide 13

Parallelisation and orchestrator–workers
input
LLM: aspect 1
LLM: aspect 2
LLM: aspect 3
combine
Parallelisation: subtasks known in advance, or the same task several times to vote.
task orchestrator
worker
worker
...
synthesise
Orchestrator–workers: the subtasks are decided at run time, e.g. which files to change.

## Slide 14

Evaluator–optimiser
feedback
good enough task LLM: generate
LLM: evaluate output
Works when there are clear criteria and feedback really improves the result: translation, code that must pass tests, a summary that must cite sources.
Needs a stop rule: a score threshold, a maximum number of rounds, or both.

## Slide 15

Do you need an agent?
Prefer a workflow when
the steps are known in advance
the task must be predictable, cheap or fast
you can write the control flow in an afternoon
errors are expensive and hard to undo
Consider an agent when
the number and order of steps depend on what is found
the task is open-ended: research, debugging, data exploration
a wrong step can be detected and corrected
the value of a solved task justifies the tokens
Start with the simplest thing that works. Add autonomy only when you can show it helps.

## Slide 16

How tool calling works
1.
2.
3.
4.
5.
6.
7.
8.
Week 1 · Agent foundations
What an agent is
Workflows or agents?
How tool calling works
Designing tools
Context engineering
Frameworks
Workshop 1

## Slide 17

The conversation is a list of messages
role who writes it contains
system you instructions, rules, persona
user the user the task
assistant the model text, or tool calls: name + JSON arguments
tool your code the result of one tool call, linked by tool_call_id
The model is stateless. Every call sends the whole list again, tools included.

## Slide 18

Describing a tool
A name, a description and a JSON Schema for the arguments.
This is everything the model knows about the tool. It never sees your code.
{ "type": "function", "function": { "name": "get_course", "description": "Get all details of one course by its code: ECTS, lecturer, room, weekly time slot, exam type, prerequisit "parameters": { "type": "object", "properties": { "code": {"type": "string", "description": "Course code, e.g. 'ACS301'."} }, "required": ["code"] } } }

## Slide 19

One round trip
get_course() model your code
messages + tools
assistant: tool_calls = [get_course({"code":"ACS301"})]
get_course("ACS301")
{"ects": 6, "room": "B.204", ...}
messages + assistant tool call + tool result
assistant: "Data and AI 6 is worth 6 ECTS."

## Slide 20

The loop in plain Python
agent.py
for step in range(max_steps): 1
msg = client.chat.completions.create( model=MODEL, messages=messages, tools=TOOLS).choices[0].message if not msg.tool_calls: 2 return msg.content messages.append({"role": "assistant", "content": msg.content or "", "tool_calls": [tc.model_dump() for tc in msg.tool_calls]}) 3
for tc in msg.tool_calls: 4
output = execute(tc.function.name, tc.function.arguments) messages.append({"role": "tool", "tool_call_id": tc.id, "content": output}) return "I stopped: too many steps." 5
A hard cap on the number of steps. 1
No tool calls means the model has answered: stop. 2
The assistant's tool-call message must stay in the history, or the tool results make no sense. 3
A model can ask for several tools at once (parallel tool calls). Answer every one. 4
Stopping without an answer is a valid, logged outcome. 5

## Slide 21

One API, many providers
llm.py
Ollama, OpenRouter, OpenAI, vLLM and LiteLLM all speak the OpenAI-compatible Chat Completions API, tools included.
Switch provider in .env , not in code.
Local models need the tools capability: Qwen3 and gpt-oss work well in Ollama.
Use a small local model while developing and a stronger one for the final evaluation. Compare them in your report.
client = OpenAI(base_url=os.getenv("LLM_BASE_URL"), # http://localhost:11434/v1 for Ollama api_key=os.getenv("LLM_API_KEY"))

## Slide 22

ReAct, then and now
2022: ReAct as a prompt
The model writes Thought: … Action:
search[…] , your code parses the text with a regex, runs the action and appends
Observation: … .
Fragile parsing; reasoning visible as text.
2026: built in
Tool calls are structured output of the model.
Reasoning models think before they answer: the thought step is part of the model.
The idea of ReAct stays: interleave reasoning with actions and observations.

## Slide 23

Tool calls versus structured output
Structured output
The answer must follow a schema.
The ABSA exercise: Pydantic plus Ollama's
format .
Tool calling
The model asks you to do something and continues with the result.
A tool's arguments are structured output too.
Both rest on the same skill: the model fills in a JSON Schema. Validate both with Pydantic.

## Slide 24

Stop conditions
Always record why a run stopped. "max_steps" in your logs is a bug report.
Answer: the model returns text without tool calls. 1
Step limit: at most n model calls. 2
Budget: tokens, money or wall-clock time. 3
Error policy: stop after repeated failures of the same tool. 4
Human: an approval that is refused (week 3). 5

## Slide 25

Designing tools
1.
2.
3.
4.
5.
6.
7.
8.
Week 1 · Agent foundations
What an agent is
Workflows or agents?
How tool calling works
Designing tools
Context engineering
Frameworks
Workshop 1

## Slide 26

Tools are an interface for a model
agent-computer interface
The tools, their descriptions, their arguments and their results: everything through which an agent sees and changes the world. Design it with as much care as a user interface.
The model reads the name, description and schema as a prompt, every call.
Most agent bugs are tool bugs: a vague description, a confusing argument, a result that is too long.
Anthropic, Writing effective tools for agents (Sep 2025): test tools with the model, read the transcripts, improve the descriptions.

## Slide 27

Descriptions: say what, when and how
Before After
What it returns, when to use it (and before which other tool), examples of arguments.
Write it for a new colleague who has never seen the code.
{"name": "search", "description": "Searches.", "parameters": {"q": {"type": "string"}}}
{"name": "search_courses", "description": "Search the course catalogue. Returns code, name, ECTS and lecturer of matching courses. Use it to find a course "parameters": {"query": {"type": "string", "description": "Words to look for, e.g. 'data science' or 'Martens'."}}}

## Slide 28

Arguments the model cannot get wrong
Use enums for closed sets: "year":
{"enum": [1, 2, 3]}
Use natural identifiers (course codes, names) instead of internal database ids
Mark only what is truly needed as required
One way to do a thing: no two tools that overlap
Granularity
Fewer, higher-level tools beat many small ones.
schedule_meeting(people, duration) needs one call; list_users , list_events and
create_event need many, and each one can go wrong.

## Slide 29

Results: short, relevant, readable
Return only what the next step needs: not the full database row, not 50 KB of HTML.
Paginate or truncate long results, and say so: "showing 10 of 240".
Prefer meaningful fields over opaque ids.
Keep the format consistent across tools.
Every token of a result
… is paid for on every later call in the loop, and pushes the instructions further away.

## Slide 30

Errors the model can act on
Unhelpful Actionable
Return errors to the model instead of crashing the loop: it can correct itself.
Say what went wrong and what to do instead.
Distinguish temporary failures (retry once) from permanent ones (do something else).
KeyError: 'XYZ'
Error executing tool get_course
{"error": "Unknown course code 'XYZ'. Use search_courses to find the code. Known codes: ACS101, ACS102, ..."}

## Slide 31

Side effects need a different treatment
class example policy
read search_courses , get_weather run freely, cache
write, reversible create a draft, add a label log, allow undo
write, irreversible send an e-mail, pay, delete, book human approval, least privilege
Give an agent only the tools its task needs.
Make writes idempotent where possible: a retry must not book the room twice.

## Slide 32

Never eval() model output
The classic calculator tool
eval("__import__('os').system('rm -rf
~')") is a valid expression.
Safe
Parse with ast , allow only numbers, + - * /
** % , parentheses and a few functions. Reject everything else with a clear error.
Whatever the model writes can come from an attacker: a web page, a document, an e-mail it just read.
def calculator(expression: str) -> float: return eval(expression)

## Slide 33

Test tools like any other code
Unit tests (pytest, as in MLOps)
Correct results for normal input
Clear errors for bad input
No side effects in read tools
Tool evaluations
A set of tasks that need the tool
Does the model pick it? With the right arguments?
Read the transcripts, rewrite the description, measure again

## Slide 34

Context engineering
1.
2.
3.
4.
5.
6.
7.
8.
Week 1 · Agent foundations
What an agent is
Workflows or agents?
How tool calling works
Designing tools
Context engineering
Frameworks
Workshop 1

## Slide 35

From prompt engineering to context engineering
context engineering
Deciding what goes into the model's context window at each step of an agent's run: instructions, tools, history, tool results, retrieved documents, memory.
A prompt is written once. The context of an agent is assembled by your code, call after call.
The question changes from "how do I phrase this?" to "what does the model need to see now, and what can go?"
This is the topic of the reading for next week.

## Slide 36

What fills the window
context window
system
conversation
tool
retrieved
prompt and
memory
tool results
history
definitions
documents
rules
model call
• Everything here is sent again on every step of the loop.
• Tool results are usually the part that grows fastest.

## Slide 37

More context is not better
Context rot: quality drops as the context grows, long before the window is full.
Lost in the middle: facts in the middle of a long context are used less than those at the start or end.
Cost and latency grow with every token, on every step.
The goal
The smallest set of high-signal tokens that lets the model do the next step well.
Anthropic, Effective context engineering for AI agents (Sep 2025).

## Slide 38

Four strategies
Write
Save information outside the window: a scratchpad, a notes file, a to-do list the agent keeps.
Select
Pull in only what is needed: retrieval, the relevant memories, only the tools for this step.
Compress
Summarise old turns (compaction), trim tool results, drop what was already used.
Isolate
Give a sub-task its own clean context: a sub-agent that returns only a short result (week 3).
LangChain, Context engineering for agents (2025): write, select, compress, isolate.

## Slide 39

Memory
kind what example where
short-term the current run or conversation messages, tool results the context window, a checkpoint
semantic facts "the student is in year 3" a store or database, retrieved
episodic past experiences earlier successful runs as examples a store, retrieved by similarity
procedural how to do things system prompt, rules, skills files loaded when relevant
Long-term memory is retrieval: deciding what to remember and what to bring back is context engineering too.

## Slide 40

Rules of thumb
Keep the system prompt specific and short; examples beat long rule lists. 1
Load tools and documents when they are needed, not all up front. 2
Make tools return compact results. 3
Compact long histories; keep decisions and open questions, drop raw results. 4
Use a sub-agent for a big side task, and keep only its summary. 5

## Slide 41

Frameworks
1.
2.
3.
4.
5.
6.
7.
8.
Week 1 · Agent foundations
What an agent is
Workflows or agents?
How tool calling works
Designing tools
Context engineering
Frameworks
Workshop 1

## Slide 42

What a framework gives you
The loop, stop conditions, parallel tool calls
State and persistence: pause, resume, threads
Human-in-the-loop interrupts
Streaming of tokens and steps
Tracing hooks, retries, model abstraction
Multi-agent building blocks
What it costs
Another abstraction to debug, APIs that change, and behaviour you did not write.
You wrote the loop yourself first, so you know what is underneath.

## Slide 43

The landscape, November 2026
framework control model best for
LangGraph + LangChain 1.x explicit graph; create_agent on top stateful workflows and agents, human-in-the-loop
OpenAI Agents SDK loop with handoffs and guardrails lightweight agents, OpenAI-first but provider-agnostic
Google ADK hierarchical agents as components Gemini / Google Cloud, A2A
Microsoft Agent Framework agents plus graph workflows .NET and Python, Azure; successor of AutoGen and Semantic Kernel
CrewAI role-based crews quick multi-agent prototypes
PydanticAI typed agents validated, type-safe outputs
LlamaIndex workflows around retrieval document-heavy RAG agents
smolagents code-writing agents minimal, research, Hugging Face models
All of them support MCP. Check the date on any comparison you read: this table ages fast.

## Slide 44

How to choose
Can you do it with plain API calls and fifty lines of Python? Then do. 1
Does your platform decide? Azure → Agent Framework, Google Cloud → ADK. 2
Do you need durable state, interrupts, complex control flow? A graph framework. 3
Is the core retrieval over documents? A retrieval-first framework. 4
Prefer frameworks that let you see and change the prompts and the loop. 5

## Slide 45

In this course
Week 1
The OpenAI SDK, plain Python. You write the loop.
Week 2
The official MCP Python SDK (v2) for servers and clients.
Week 3
LangGraph with LangChain's create_agent , traced with MLflow.
The concepts transfer: a tool, a loop, a state, an interrupt and a trace look the same in every framework.

## Slide 46

Workshop 1
1.
2.
3.
4.
5.
6.
7.
8.
Week 1 · Agent foundations
What an agent is
Workflows or agents?
How tool calling works
Designing tools
Context engineering
Frameworks
Workshop 1

## Slide 47

Workshop 1: from chatbot to agent
Warm-up (10 min). A popular tutorial,
, builds a chat loop it calls an agent. List what it is missing.
1. The loop (45 min): tool schema, agent loop, step limit
2. Robustness (30 min): actionable errors, a flaky tool, a token budget, a trajectory log
3. Do you need an agent? (35 min): context stuffing versus the agent on 20 questions
Hand in
Your agent.py , the trajectory log of three questions, and the comparison table with three sentences of conclusion.
The ultimate beginners' guide to building an AI agent in Python

## Slide 48

Reading for next week
Effective context engineering for AI agents
Anthropic, September 2025:
Read it before the week 2 lecture. We start with a short quiz.
Optional, on the same topic: Agent Architecture Overview: From Prompt to Context (Jian Zihan, 2025, English translation on Canvas).
https://www.anthropic.com/engineering/effective-context-engineering- for-ai-agents

## Slide 49

What to keep
Next week: tools at scale, with MCP, and retrieval the agent controls.
An agent is an LLM using tools in a loop; your code executes, the model proposes. 1
Choose the simplest pattern that works: workflow first, agent when the path is unknown.
A tool is a prompt: clear description, safe arguments, short results, actionable errors.
Context is a budget: write, select, compress, isolate. 4
Frameworks package the loop; know what is underneath. 5
