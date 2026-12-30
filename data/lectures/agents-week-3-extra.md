# 04-week-3-addnl

## Slide 1

Agents & Tools
Background Info / Illustrations

## Slide 2

Bezos / Amazon Meeting Rules

## Slide 3

Jf.Bez built Amazon's meeting culture around a set of unconventional rules designed
to eliminate groupthink, stop superficial presentations, and force clear
thinking. . cNBC +2
Core Amazon Meeting Rules
• The Two-Pizza Rule: No team or meeting should be larger than what can be fed by
two pizzas (roughly 5 to 7 people). Smaller groups increase accountability and prevent
meetings from turning into performances. Amazon.com +1
• No PowerPoints: Slide decks are banned. Bullet points and short phrases let people
hide behind vague ideas.TikTok·evancarm...+3
The Six-Page Narrative Memo: Instead of slides, meetings start with a well-written,
6-page memo structured like a complete story with full sentences, verbs, and nouns.
Writing a memo can take up to a week to refine logical flow. YouTube·Inc. +2
The Silent "Study Hall": The first 20 to 30 minutes of the meeting are spent in total
silence while everyone reads the memo together. This ensures every attendee actually
reads the material and stops people from bluffing. Facebook ·Hari s .. +2
• Speaking Order by Seniority (Junior to Senior): To prevent groupthink and stop
junior staff from just agreeing with the boss, the most junior person speaks first, and
the most senior person (like Bezos) speaks last. LinkedIn ·Aadit Sh... +2
• The Empty Chair Rule: An empty chair is left in the room to symbolize the customer.
Every decision is measured against how the customer will experience or view it.
• Preferences for "Messy" Discussions: Bezos favored open, exploratory discussions
that could wander and run late rather than rigid, overly structured agendas.
(Note: While Amazon's official culture relies on silent reading in the room, some managers
and commenters on platforms like LinkedIn suggest distributing memos days in advance
so people have more time to digest complex information.)LinkedIn·Alvin Foo +2

## Slide 4

Multi-Agent Systems

## Slide 5

Multi-Agent System
orchestrator
coder
tester
reviewer
single agent
context
overload
result
sequential pipeline
parallel fan-out
latency & cost

## Slide 6

MULTI-AGENT PATTERNS: VISUAL GUIDE
SINGLE AGENT + TOOLS
ROUTER
SEQUENTIAL (PIPELINE)
(SWITCH)
A
息
B
C
REFLECT & CRITIQUE
HIERARCHICAL
PARALLEL (FAN-OUT)
(SUPERVISOR)
CONSENSUS (DEBATE)
PROMPT
SYNTHESIS

## Slide 7

Supervisor
User
个
route route
route
V
Agent 1
Agent 2
Agent 3

## Slide 8

Handoff
User Question
User Question
←
Triage Agent
No RAG - just routes
<haecs>ist
ONE
Specialist

## Slide 9

Parallel Fan-Out
Parallel Fan-Out Agent Pattern
Concurrent execution for speed and diverse perspectives - "The Swarm" approach
Security Auditor
(LImAgent)
• Check for vulnerabilities like
1. Request:
injection attacks
"Automated Code
· Output: security_report
· Tool: [LlmAgent]
Review (Pull Request)".
ParallelAgent
Synthesizer
(CodeReviewSwarm)
Style Enforcer
(PRSummarizer)
(LImAgent)
• Spawns parallel reviewers
• Aggregates outputs
· Waits for completion
· Check for PEP8 compliance
· Creates cohesive review comment
• Passes to synthesizer
and formatting issues
· Tool: [LImAgent]
· Tool: [ParallelAgent]
• Tool: [LImAgent]
· Instruction: Create consolidated
· Sub-agents: [SecurityAuditor,
· Output: style_report
review using {security_report},
USER
StyleEnforcer, PerformanceAnalyst]
{style_report}, and
{performance_report}
Performance Analyst
(LImAgent)
5. Response:
• Analyze time complexity and
"Consolidated Pull Request
resource usage
Review Comment"
· Tool: [LImAgent]
· Output: performance_report

## Slide 10

Evaluator-Optimizer
Evaluator-optimizer workflow
In
User query
Agent 1
Agent 2
Out
Results

## Slide 11

Debate
3. Vote: no
Agent 2
confidence: 0.8
Market Conditions
3.Vote: yes
1.Dispatch task
3.Vote: yes
confidence: 0.9
confidence: 0.7
Agent 1
1.Dispatch task
Agent
1.Dispatch task
Agent 3
Credit History
Coordinator
Fraud Signals
5.Final Decision
Output

## Slide 12

Hierarchical
Agent
Agent
Agent
Agent
hierarchical levels
Agent
Agent
Agent
Agent
Agent
Agent
Agent
Agent
Agent
Agent
Agent
Agent
Agent
n-6
n-5
n-4
n-3
n-2
n-1
n

## Slide 13

LangGraph

## Slide 14

LangGraph is one of the most popular and widely adopted open-source frameworks
for building stateful, multi-agent Al workflows. YouTube · Thomas ... +2
Key Popularity Metrics
• Downloads: LangGraph gets roughly 45 million to 65 million downloads per month
on PyPI.
• GitHub Stars: It has roughly 24,200 to 43,500 GitHub stars (as part of the broader
LangChain ecosystem, which sits around 85,000+ stars).
• Adoption: Data from TheirStack tracks over 23,700 companies using LangGraph,
including large enterprises like Uber, Klarna, J.P. Morgan, Accenture, and
Google. LangChain +5
Why It Gained Popularity
• State Control & Cycles: Unlike traditional linear LLM chains or Directed Acyclic
Graphs (DAGs) that only run step-by-step, LangGraph lets agents loop back, retry
steps, and maintain persistent state across actions.YouTube- Krish Naik +1
• Human-in-the-Loop: It natively supports checkpoints, approvals, and debugging
tools (like LangGraph Studio), making it a default choice for production enterprise use
cases.pecollective.com +1
• Community Consensus: Commenters on Reddit's r/LangChain generally agree that
LangGraph stands out when projects require fine-grained control over complex
agentic workflows and state persistence. Reddit-r/LangChain
• Ecosystem Shift: As the Al agent market matures past simple wrappers, developers
increasingly lean toward LangGraph or vendor-native SDKs over alternative multi-
agent frameworks like CrewAl or AutoGen.Medium· Vishal Raj..+1
Would you like a comparison of LangGraph with another framework (like CrewAl or
AutoGen), or help getting started with a basic graph architecture?

## Slide 15

OWASP: Open Worldwide Application Security Project

## Slide 16

X
Al Overview
OWASP stands for the Open Worldwide Application Security Project (originally the
Open Web Application Security Project), a nonprofit organization and global community
that publishes free, open-source tools, standards, and guides to help people build and
maintain secure software. Founded in 2001 and governed by the OWASP Foundation, it is
vendor-neutral and relies heavily on community contributions rather than selling
commercial products. wikipedia +2
What OWASP Is Best Known For
• OwAsP Top 10: Its flagship awareness list ranking the most critical security risks to
web applications (with the 2025 edition reflecting modern software threats), alongside
specialized lists for APIs, mobile apps, and Al/LLMs. owasp +3
Standards & Verification: Frameworks like the Application Security Verification
Standard (ASVS) and Software Assurance Maturity Model (SAMM) that help teams test
and mature their security practices.Barracuda Networks
• Open-Source Tools & Sandboxes: Resources such as OWASP ZAP (for security
testing), Dependency-Check or Dependency-Track (for third-party library risks), and
Juice Shop (an intentionally vulnerable app for hands-on practice). owasp +3
Guides & Cheat Sheets: Practical coding rules, testing guides, and cheat sheets used
by developers and referenced in compliance frameworks. Proofpoint +2
