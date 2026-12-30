# 01-intro

## Slide 1

DATA & AI 6 · KDG
Agents & Tools
agent engineering with LLMs
Weeks 8–10 · Version 2026-2027

## Slide 2

AGENTS & TOOLS AGENT ENGINEERING WITH LLMS
Three weeks, one question
When does an LLM need to act , and how do you build that so it works?
Week 1
Agent foundations
The agent loop, tool calling, tool design, context engineering, frameworks
Week 2
Tools at scale
The Model Context Protocol (MCP), advanced and agentic RAG, skills and A2A
Week 3
Multi-agent & AgentOps
LangGraph, evaluation, tracing, security, deployment
Weeks 11–12: project work. Industry speakers in week 12.

## Slide 3

AGENTS & TOOLS AGENT ENGINEERING WITH LLMS
What you already know, and what is new
From earlier in DAI6
LLMs: prompting, structured output with Pydantic, RAG with LangChain + Ollama, LLM APIs
MLOps: MLflow, Docker, FastAPI, pytest, GitHub Actions
RL: an agent that observes, acts and gets a reward
New in these three weeks
The model chooses actions: tools in a loop
Protocols: MCP for tools, skills for know-how, A2A between agents
Retrieval as a tool the agent decides to use
Several agents working together, and when not to
AgentOps: evals, traces, security, cost

## Slide 4

AGENTS & TOOLS AGENT ENGINEERING WITH LLMS
How a week works
Lecture · 3 hours
New concepts, explained and demonstrated live. Bring your laptop: we run the code together.
Workshop · 2 hours
Small exercises you finish in the session. They build the pieces your project needs.
At home
A short reading for the next lecture, and project work from week 1 on.

## Slide 5

AGENTS & TOOLS AGENT ENGINEERING WITH LLMS
The running example
All workshops build one system: a study assistant for Scheldt Polytechnic, a fictional school with a course catalogue, rooms and study regulations.
Week 1: an agent that answers course questions with tools
Week 2: the same tools behind an MCP server, plus retrieval over the regulations
Week 3: a supervisor with experts, human approval, evals and an attack
Why fictional?
The rules are invented, so an agent cannot answer from memory. If it gets them right, it used its tools.

## Slide 6

AGENTS & TOOLS AGENT ENGINEERING WITH LLMS
Your setup
Laptop exams
Stop Ollama and every other local model server before a laptop exam. The monitoring software detects it, and a running server counts as fraud even when you do not use it.
uv for Python projects: uv run installs what a workshop needs. 1
Ollama with a model that supports tools: ollama pull qwen3:8b (16 GB RAM) or gpt-oss:20b (more RAM). Plus ollama pull nomic-embed-text for week 2.
A .env file with LLM_BASE_URL , LLM_API_KEY and LLM_MODEL . The same code then runs against Ollama, OpenRouter or any other OpenAI-compatible provider.
Node.js for the MCP Inspector in week 2. 4
Setup instructions

## Slide 7

AGENTS & TOOLS AGENT ENGINEERING WITH LLMS
The project
Build an agent system that solves a real problem, with an honest evaluation
Teams of 2, about 40 hours per team
Topics and requirements are presented at the end of this lecture
Discussed during the portfolio exam
Timeline
Week 8: form a team, pick a topic
Week 9: design review in the workshop
Week 10: walking skeleton with tracing and first evals
Weeks 11–12: build, evaluate, demo
Project brief
