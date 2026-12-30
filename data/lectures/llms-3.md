# DAI6 - LLMs 3 Fine-tuning - RAG - APIs

## Slide 1

Data & AI 6 LLMs 3 Fine-tuning, RAG, APIs, Ollama
Version 2026-2027

## Slide 2

LLMS
Content
1. Fine-tuning and RAG
2. Building Applications with LLMs: APIs 3. DIY – Options – Ollama – MCP 4. Exercises

## Slide 3

1. Fine-tuning and RAG

## Slide 4

1.1. Fine-Tuning
https://www.youtube.com/watch?v=XpoKB3usmKc&list=PLz-ep5RbHosU2hnz5ejezwaYpdMutMVB0&index=9
https://towardsdatascience.com/fine-tuning-large-language-models-llms-23473d763b91
https://towardsdatascience.com/qlora-how-to-fine-tune-an-llm-on-a-single-gpu-4e44d6b5be32

## Slide 5

Recap: LLMs - how do they work?
Out uext
Control the UI
Agent
Agent
Form Input
The weather in SF is 72°F ond sunny.
Humidity is 45% No rain expected.
→ The new problem
Submit
At runtime
typing.1
Text response
2×
Live Date Widget
区
..
Status: Active
Tem :72°P
000.0o0olo0
Static. Passive. Limited.
Dynamic. Active. Powerful.
Next word prediction
Low temperature
Previous words (Context)
response =openai_client.chat.completions.create(
model = "gpt-3.5-turbo",
Probability distribution
messages = [{"role":"user", "content": "Continue this: In 2013,..."}
The boy went to the
over the next word/token
temperature=0.1**50
Temperature close to zero
0.1
Cafe
print(response.choices[0].message.content)
the world was captivated by the birth of Prince George, the first child of Prince William and Kate Middleton.
0.05
Hospital
The royal baby's arrival brought joy and excitement to people around the globe, as they eagerly awaited his fi
rst public appearance and official photos. Prince George quickly became a beloved figure, charming the public
with his adorable smile and playful personality.
0.4
Playground
response = openai_client.chat.completions.create(
LLM
0.15
Park
model = "gpt-3.5-turbo",
messages = [("role":"user", "content": "Continue this: In 2013,..."}
Identical
0.3
School
temperature=0.1**50
Temperature close to zero
response
print(response.choices[0].message.content)
Word with the highest probability
the world was captivated by the birth of Prince George, the first child of Prince William and Kate Middleton.
The royal baby's arrival brought joy and excitement to people around the globe, as they eagerly awaited his fi
is chosen
rste t t e t t d ttt e ee t te
with his adorable smile and playful personality.

## Slide 6

Recap: LLMs – how do they work?
14 stages of Llm Training
Stage 0
What is
Randomly
an LLM?
Output
try peter
hand and
initialized
Query
deepseek
hello 4485n
model
User
Untrained LLM
Random output
What is an LLM?
Query
Stage 1
deepseek
②
deepseek
Uer
Pre-training
Train
Untrained
LLM
Pre-trained
LLM
How do LLMs work?
↑
What are LLM params?
Text corpus
Huge
The LLM simply learns to continue the
text instead of being conversational
Output
What is an LLM?
Instruction
Stage 2
Q&A
Train
Pre-trained
deepseek
②
deepseek
Instruction
Query
User
A
fine-tuning
Instruction
LLM
fine-tuned LLM
An LLM is a type of
response
ML model that trained...
pairs
The LLM becomes conversational,
providing helpful answers.
Output
③
Instruction
Preferred
response
Stage 3
an LLM?
What is
Response #1
| response
pair
Preference
Query
Instruction
deepseek
Fine-tuning
fine-tuned LLM
User
Response #2
To RLHF
Update model
Stage 4
Q&A
params to
deepseek
increase the
Reasoning
Preference
likelihood of
fine-tuning
withh a ive
Reasoning task
fine-tuned LLM
Reasoning-driven
Reward
higher-reward
answers.
answer
response
calculation

## Slide 7

What is Fine-Tuning?
Publically
available
Training
Foundation
LLM
Fine Tuning
Fine Tuned
LLM
Prompt / Response
User
data set
Fine tuning
Labeled,
Domain-
specific
workflow
dataset

## Slide 8

Fine-Tuning vs Pre-Training
Fine-tuning vs. Pre-training
Fine-tuning
• Pre-training
Compute
Compute
。1-2 CPU and GPU
。Thousands of CPUs and GPUs
Training time
Training time
。 Hours to days
。 Weeks to months
Data
Data
。~1 gigabyte
。Hundreds of gigabytes
datacamp
LARGE LANGUAGE MODELS (LLMS) CONCEPTS

## Slide 9

What is Fine-Tuning? 3 Types
1. Self-Supervised – e.g.: adding new documents
2. Supervised Learning – e.g.: feed good examples of Q&A
3. Reinforcement Learning – e.g.: RLHF – how ChatGPT was trained!

## Slide 10

Supervised Fine-Tuning Steps (High-level)
1.Choose fine-tuning task (e.g. summarization, question answering, text classification)
2.Prepare training dataset i.e. create (100–10k) input-output pairs and preprocess data (i.e. tokenize, truncate, and pad text).
3.Choose a base model (experiment with different models and choose one that performs best on the desired task).
4.Fine-tune model via supervised learning
5.Evaluate model performance

## Slide 11

Reinforcement Learning through Human Feedback
Cf. Datacamp LLM Concepts 11: Advanced Fine-Tuning
Advanced fine-
tuning
LARGE LANGUAGE MODELS (LLMS) CONCEPTS
Vidhi Chugh
Al strategist and ethicist
datacamp

## Slide 12

1.2. RAG: Recall-Augmented Generation
How to Improve LLMs with RAG | Towards Data Science (2024)
Beyond Basic RAG: Advanced Techniques for Better AI Retrieval | by Chris Mathias | Spillwave Solutions (2025)
How to Build RAG with LangChain + Ollama Locally (2026 Tutorial) (2026)

## Slide 13

What is RAG?
Chunk 1
Embedding 1
Chunk 2
Embedding 2
Chunk N
Embedding N
1) Load Docs
2) Chunk Docs
3) Embed Chunks
4) Load into VDB
Knowledge Base
↑↓
User Query
Prompt
Retriever
RAG Module
User Query
Prompt →
Response
RAG Module
LLM

## Slide 14

What is RAG?
RAG
Steps
Retrieval
Generation
Pipeline
Conversion
to Vector
Context
Indexing
Context
Similarity
Retrieval
Using
Reranking
Engineering
Prompt
Caching
Prompt
LLM Routing
Chunking
Passage
Dense
Top K
Re-ranker
Dent
Chain
Token
Multiple
Strategies
Retrieval
Selection
Models
of Thought
Optimizatior
LLMs
Embedding
Agentic
Distance
Top K
Buffer
Mixture of
Models
Chunking
Metrics
Selection
of Thought
Experts
Experiments
Raptor
Few-shot
Strategies
Graph
Reasoning
Indexing
Steps
Diagram by
Vignesh Baskaran

## Slide 15

What is RAG?
At a high level, RAG (Retrieval-Augmented Generation)
is basically:
“search + LLM” The important distinction is that RAG usually refers to a
specific architecture: 1. Retrieve relevant information from some corpus
• Search a database, document store, vector database, etc.
• Often uses embeddings/semantic search, keyword search, or a hybrid of both. 2. Augment the prompt
• Take the retrieved passages and put them into the LLM's context along with the user's question.
3. Generate
• The LLM uses those passages to formulate an answer.
User question
↓ Retriever
↓ Relevant documents /passages
↓ Prompt = question + retrieved context
↓ LLM
↓ Answer

## Slide 16

RAG doesn't require vector search
This is a common misconception. You can build RAG with: • keyword/BM25 search • vector/embedding search • SQL queries • graph queries • Elasticsearch • a normal API/database lookup • web search • a combination of these
For example: Google/Bing/Baidu search →relevant webpages →LLM →answer can reasonably be described as a retrieval-augmented generation
pipeline, although people often use "RAG" more specifically for systems retrieving from a controlled knowledge base.

## Slide 17

RAG vs Fine-Tuning
https://www.montecarlodata.com/blog-rag-vs-fine-tuning/

## Slide 18

When to Use Retrieval-Augmented Generation
(RAG)?
For most enterprise use cases, RAG is a better fitthan fine-tuning because it's more secure, more scalable, and more
reliable.
RAG allows for enhanced security and data privacy
With RAG, your proprietary data stays within your secured database environment, allowing for strict access control;
compared to fine-tuning, where the data becomes part of the model's training set and potentially exposing it to broader
access without commensurate visibility.
RAG is cost-efficient and scalable
Fine-tuning a large Al model is resource-intensive, requiring significant time and compute power. By leveraging first-party
data into responses instead of model parameters, RAG is able to limit resource cost at both the compute level and
eliminate the training stage, as well as the human level by avoiding the weeks- or months-long process of crafting and
labeling training sets.
RAG delivers trustworthy results
The value of Al rests on its ability to deliver accurate responses. RAG excels in this area by consistently pulling from the
latest curated datasets to inform its outputs. And if anything does go wrong, the data team can more easily trace the
source of the response to develop a clearer understanding of how the output was formulated—and where the data went
bad.

## Slide 19

Retrieval-Augmented Generation Use Case
In early 2024, Maxime Beauchemin, creator of Apache Airflow and Superset and the founder & CEO of Preset, told us how
his team uses RAG to bring Al-powered capabilities to Preset's BI tools.
Originally, Max and his team explored using OpenAl's API to enable Al-powered capabilities, such as customers using plain-
language text-to-SQL queries. But given the limits of ChatGPT's context window, it wasn't possible to provide the Al with all
the necessary information about their datasets — like their tables, naming conventions, column names, and data types.
And when they attempted fine-tuning models and custom training, they found the infrastructure wasn't quite there yet -
especially when they also needed to segment for each one of their customers.
“I can't wait to have infrastructure to be able to custom train or fine-tune with your own private information from your
organization, your GitHub, your Wiki, your dbt project, your Airflow DAGs, your database schema," says Max. “But we've
talked to a bunch of other founders and people working around this problem, and it became clear to me that custom
training and fine tuning is really difficult in this era."
Given that Max and his team couldn't take a customer's entire database, or even just the metadata, and fit it in the context
window, "We realized we needed to be really smart about RAG, which is retrieving the right information to generate the
right SQL. For now, it's all about retrieving the right information for the right questions," he says.

## Slide 20

When to Use Fine Tuning?
Depending on the resources available, some organizations may opt for fine tuning as an alternative to drive value from
their GenAl initiative.
By aligning the model with the nuances and terminologies of a niche domain, fine-tuning helps the model perform better
for specific tasks. It can be effective in domain-specific situations, like responding to detailed prompts in a niche tone or
style, i.e. a legal brief or customer support ticket. It is also a great fit for overcoming information bias and other
limitations, such as language repetitions or inconsistencies.
Like RAG, fine tuning requires building effective data pipelines that can make proprietary data available to the fine tuning
process in the first place.
Fine Tuning Use Cases
Several studies over the past year have shown that fine-tuned models significantly outperform off-the-shelf versions of
GPT-3 and other publically available models.
It has been established that for many use cases, a fine-tuned small model can outperform a large general purpose model –
making fine tuning a plausible path for cost efficiency in certain cases.
For example, Snorkel Al created a data-centric foundation model to bridge the gaps between their foundation models and
enterprise Al. Their Snorkel Flow capabilities include fine-tuning, along with a prompt builder and “warm start," to give
data science and machine learning teams the tools they need to effectively put foundation models to use for performance
critical enterprise use cases.
This resulted in the Snorkel Flow and Data-Centric Foundation Model Development achieving the same quality as a fine-
tuned GPT-3 model with a deployment model that was 1,4oox smaller, required <1% as many ground truth (GT) labels, and
costs o.1% as much to run in production.

## Slide 21

How to Choose Between RAG vs Fine Tuning
You should choose between RAG vs fine tuning based on your use case and available resources. While RAG is the preferred
option for most use cases, that doesn't mean that RAG and fine-tuning are mutually exclusive either. While fine tuning isn't
always the most practical solution – training an LLM requires a lot of time, compute, and labeling – RAG is also complex.
If you have the resources, there are certainly benefits to leveraging both—training your model to pull the most relevant
data from the most targeted contextual dataset. Consider your specific needs first, and make a decision that will drive the
most value for your stakeholders.
Regardless of which one you use, Al application development is going to require data pipelines that feed these models with
company data through some data store. And in order for your Al to work, you need to focus on the quality and reliability of
the data pipelines on which your models depend.
The only way for RAG or fine tuning to work is if you can trust the data. To achieve this, teams need to leverage data
observability – a scalable, automated solution to ensure reliability of data, identify root cause, and resolve issues quickly
before they impact the LLMs they service.

## Slide 22

×
Emerging LLM Application Architecture
Prompt Tuning /Soft Prompts
Hugging Face
LangChain
Supabase
FAISS
WeaviateOpenAI
cohere
Autonomous Agents
Qdrant
Elasticsearch
Pinecone
pgvector
Retrieval Augmented Generation (RAG)
Prompt Piplines
LangFlow
FlowiseAl
Increasing Complexity
OpenSearch
Neum Al
vespa
Vald
haystack
Chroma
Prompt Chaining
&stack
MongoDB Atlas
DUST
milvus
PromptChainer
Relevance Al
Vector Embeddings / Semantic Search
Contextual PromptsDRAFTER
Voiceflow
botpress
vellum
HumanFirst
Prompts Composition
Baseplate
ChainForge
damno
HoneyHive
AFIXIE
▲Vercel
prisms
Prompt Templates
Everyprompt
: re:tune
PromptTools
PROMPTABLE
Spellbook
Dyno
Prompt Engineering IDE
Static Prompts
8ChainForge
Promptity
Flux
PROMPTSTACKS
Increasing Flexibility

## Slide 23

2. Building Applications with LLMs: APIs

## Slide 24

Last year's screenshot
Springs
Industries
Services
Case Studies
Blog
August 5, 2025
Large Language Model (LLM) API:
Full Guide 2025
An overview of Large Language Model (LLM) APIs, including their principles, top
providers, key features, integration strategies, and considerations for choosing the
right API.
Written by
Serhii Uspenskyi
COO
https://springsapps.com/knowledge/large-language-model-Ilm-api-full-guide-2o24
-or-
https://www.softermii.com/blog/large-language-model-Ilm-api-guide

## Slide 25

(screenshot from 2 years ago © - find the differences)
Springs
Al Agents
Services
Case Studies
Blog
July 22, 2024
Large Language Model (LLM) API:
Full Guide 2024
An overview of Large Language Model (LLM) APIs, including their principles, top
providers, key features, integration strategies, and considerations for choosing the
right API.
Written by
Serhii Uspenskyi
CEO
LLMs
https://springsapps.com/knowledge/large-language-model-Ilm-api-full-guide-2o24
-or-
https://www.softermii.com/blog/large-language-model-llm-api-guide

## Slide 26

According to Statista, the top 10 industries that are using ChatGPT in their businesses are
Technical, Education, Business Services, Manufacturing, Finance, Retail, Health Care, Government,
Media and Construction. And seems like 2025 will be pretty much the same in this way.
Technical
Education
Business services
Manufacturing
Finance
Retail
Heathcare
Goverment
Media & Internot
Construction
Top 10 Industries to integrate ChatGPT in 2025

## Slide 27

Training
Integration
and
and
Learning
Accessibility
LLM
API
Continual
NLU, NLP,
下.
Learning and
and NLG
Updates
Fine-tuning,
Scalability, and
Customization
Springs

## Slide 28

Top LLM APIs
LLM API Providers Leaderboard
OpenAl
GPT-4
8k
$37.50
26.9
0.71
0.48
Microsoft
GPT-4
8k
$37.50
15.7
0.48
0.36
OpenAl
128k
$15.00
22.7
0.59
0.39
Microsoft
GPT-4 Turbo
128k
$15.00
13.5
0.54
0.38
OpenAl
GPT-4 Vision
128k
$15.00
24.4
0.41
OpenAl
GPT-3.5 Turbo
16k
$0.75
57.9
0.47
0.30
Microsoft
GP -Trbo
16k
$0.75
42.8
0.32
0.24
OpenAl
GPT-3.5 Turbo Instruct
4k
$1.63
82.5
0.34
0.24
Microsoft
4k
$1.63
153.7
0.58
0.48
mazon
8Llama 2 Chat (70B)
4k
$2.10
18.6
0.42
0.29
&OctoAl
∞Llama 2 Chat (70B)
4k
$0.3
24.3
0.35
0.14
∞Llama 2 Chat (70B)
4k
$1.60
16.7
2.75
2.42
V Fireworks AILlama 2 Chat (70B)
4k
$0.90
112.6
0.15
0.12

## Slide 29

LLM APIs Key Features
LLM APIs Key Features
Springs
H
Understanding
Customizability
of Context
Generation of
Answering
Content
Questions
Multi-Lingual
Translations
Support
Learning and
Sentiment
Improvement
Analysis

## Slide 30

LLMs have shown a 15% increase in efficiency in natural language understanding tasks compared to previous models
LLMs'
15%
Efficiency
Increase
Springs

## Slide 31

Top 5 LLM API Integration Strategies (2024)
1. Modular Integration
smaller, manageable modules that can be integrated sequentially
2. API Gateway
Use an API gateway to centralize and streamline LLM API integration
3. Microservices Architecture
independent development, deployment, and scaling of LLM functionalities
4. Customization and Fine-Tuning
customization options provided by LLM APIs to tailor them to your specific use case; finetune with domain-specific data
5. Continuous Monitoring and Optimization
ensure the ongoing performance and reliability

## Slide 32

5 patterns for scalable LLM service integration | Latitude
• Hybrid Architecture: Combines monolithic and microservices for flexibility and
cost efficiency.
• Pipeline Workflow: Breaks operations into stages, making scaling and updates
easier.
• Adapter Integration: Acts as a translator between LLMs and legacy systems,
simplifying compatibility.
• Parallelization and Routing: Speeds up processing by splitting tasks and routing
queries to the best-fit model.
• Orchestrator-Worker: Centralizes task management, delegating specific jobs to
specialized workers.
Pattern
Key Benefit
Best For
Cost Efficiency
Hybrid Architecture
Flexibility + low latency
Mixed workloads, sensitive data
High
Pipeline Workflow
Modular + scalable
Batch processing, multi-step tasks
High
Adapter Integration
Simplifies legacy integration
Gradual Al adoption
Medium
Parallelization & Routing
Faster + smarter processing
High-volume, diverse queries
Very High
Orchestrator-Worker
Centralized management
Complex workflows, fault tolerance
High

## Slide 33

Considerations
Key features to consider when choosing an LLM API
When choosing an LLM APl, there are several key factors to consider,
including:
Model size:The size of the LLM model is a key factor to consider, as it will
affect the model's capabilities and performance. Larger models are
generally more powerful and capable of performing a wider range of
tasks, but they can also be slower to run and more expensive to use.
Task support: It is important to choose an LLM API that supports the
specific tasks you need it for. Some APls are specifically designed for
certain tasks, such as text generation or translation, while others are more
general-purpose.
Pricing: LLM APls can vary widely in terms of pricing. Some APls are free
to use, while others charge a fee per request or month. It is important to
choose an APl that fits your budget.
Documentation and support: It is important to choose an LLM with good
documentation and support. This will help you when you run into issues.

## Slide 34

About pricing… know what you’re doing! 
https://www.reddit.com/r/LocalLLaMA/comments/1meep6o/the_great_deception_of_low_prices_in_llm_apis/
( Or... The adventures of a newbie )
Today I learned something really important — and honestly, I had no idea how using API-hosted LLMs can quietly become a black hole for your wallet.💸💰
At first glance, the pricing seems super appealing. You see those spicy “low” prices from big US companies — something like $0.002 per 1,000 tokens, and you think, "Wow, that’s cheap!"
But… let’s do the math.
You start using a 128k context model on a platform like OpenRouter, and you don’t realize that with every new interaction, your entire chat history is being resent to the API. That’s the only way the model can "remember" the conversation. So after just a few minutes, each message you're sending might carry along 10k tokens — or even more.
Now imagine you’re chatting for hours. Every tiny reply — even a simple “ok” — could trigger a payload of 50,000 or 100,000 tokens being sent again and again. It’s like buying an entire book just to read the next letter.
In just a few hours, you may have burned through $5 to $10, just for a basic conversation. And now think monthly... or worse — imagine you’re editing a software file with 800 lines of code. Every time you tweak a line and hit send, it could cost you $1 or $2 per second.
I mean... what?!

## Slide 35

3. DIY – Options – Ollama – Frameworks

## Slide 36

Working With LLM APIs: Doing It Yourself – Options
1. Create an account at one of the Top LLM API players
• quality – $
• Free Tier, Free Credits
2. Hugging Face Transformer Library • https://towardsdatascience.com/cracking-open-the-hugging-face-transformers-library-350aa0ef0161
• https://www.youtube.com/watch?v=jan07gloaRg&list=PLz-ep5RbHosU2hnz5ejezwaYpdMutMVB0
• https://www.youtube.com/watch?v=Ay5K4tog5NQ
3. Local setup: Ollama
– MCP (Model Context Protocol)
– FASTAPI

## Slide 37

A Brief Introduction to Ollama
• No need for subscription or API credits, which can be costly
• Ability to configure and customize the language model
• Significantly increased privacy and data security
• Independence from third parties like OpenAI or Perplexity

## Slide 38

Model library
Ollama supports a list of models available on ollama.com/library
Here are some example models that can be downloaded:
Model
Parameters
Size
Download
Llama 3.2
3B
2.0GB
ollama run 1lama3.2
Llama 3.2
1B
1.3GB
ollama run 1lama3.2:1b
Llama 3.2 Vision
11B
7.9GB
ollama run llama3.2-vision
Llama 3.2 Vision
90B
55GB
ollama run 1lama3.2-vision:90b
Llama 3.1
8B
4.7GB
ollama run llama3.1
Llama 3.1
70B
40GB
ollama run 1lama3.1:70b
Llama 3.1
405B
231GB
ollama run 1lama3.1:405b
Phi 3 Mini
3.8B
2.3GB
ollama run phi3
Phi 3 Medium
14B
7.9GB
ollama run phi3:medium
Gemma 2
2B
1.6GB
ollama run gemma2:2b
Gemma 2
9B
5.5GB
ollama run gemma2
Gemma 2
27B
16GB
ollama run gemma2:27b
Mistral
7B
41GB
ollama run mistral

## Slide 39

• You’re not allowed to have Ollama running locally during laptop exams • Even if you don’t actually use it, the service will be detected by the exam monitoring software; this will be considered FRAUD
and results in an immediate 0 for the exam.
• Last year several dozen students were caught unaware and had to redo their exams in August as a result…
• So prior to any laptop exam: make sure you stop and/or remove any of your local Ollama services!

## Slide 40

Good further references (2025-09-25)
Top 1o Best Ollama Models for Developers in 2025
1. What is Ollama and Why Developers Choose It
1.1. Key Benefits for Developers
2. Top 5 Ollama Models for Development in 2025
2.1. 1. CodeLlama 34B – Best for Code Generation
2.2. 2. Deepseek-Coder 33B – Best for Complex Programming Tasks
2.3. 3. Mistral 7B Instruct – Best for Resource-Constrained Environments
2.4. 4. Llama 3.1 70B – Best for Complex Reasoning and Architecture
2.5. 5. Qwen2.5-Coder 32B – Best for Multi-Language Development
3. Performance Comparison and Benchmarks
4. Setting Up Your Development Environment
4.1. Installation and Configuration
4.2. Docker Integration for Team Development
5. Advanced Integration Patterns
5.1. VS Code Extension Integration
5.2. CI/CD Integration for Code Review
6. Best Practices and Optimization Tips
6.1. Memory Management
6.2. Model Selection Strategy
6.3. Performance Optimization
7. Conclusion

## Slide 41

Best Ollama Models in 2o26: Which Local Model Should
You Run? | WhatLLM.org
Ollama guide · Editorially updated July 2026
Best Ollama Models
2026 picks for coding, chat, and reasoning
Every pick below is matched to a specific use case and VRAM tier — so you can go
straight from decision to a running model without wading through specs that don't
apply to your hardware.
BEST OLLAMA MODEL FOR CODING
BEST OLLAMA MODEL FOR GENERAL USE
Qwen3-Coder 30B-A3B
Qwen3.6 27B
The practical 24GB-class coding pick: agentic training, a
A current general-purpose open-weight model with
256K supported context, and a roughly 19GB Ollama Q4
coding, reasoning, vision, and tool-use support for larger
artifact.
local systems.
BEST SMALL OLLAMA MODEL
BEST OLLAMA MODEL FOR REASONING
Qwen3 8B
Qwen3-Coder-Next
A practical small-machine fallback for chat, snippets, and
The high-memory coding and agentic pick when a 52GB
bounded coding help.
Q4 artifact fits your workstation.

## Slide 42

🚀 The Best Ollama Models in 2026 — Finally Simplified
Everyone keeps asking:👉 “Which is the best Ollama model?”The truth?There is no single best model — it depends on your hardware + use case.After deep research across Qwen, OpenAI, Google, and Mistral models, here’s the reality:🔹 Best overall model: qwen3:30b🔹 Best for reasoning (mid-range systems): gpt-oss:20b🔹 Best multimodal: gemma4 family🔹 Best coding agent: devstral-small-2🔹 Best coding assistant: qwen3-coder:30b💡 Key insight most people miss:“:latest ≠ best model” — it’s just the default tag.And the real shift in 2026:👉 Models are becoming more efficient, not just bigger👉 MoE architectures give better performance with less hardware📊 Example:Qwen3-Coder 30B → best for coding workflowsGPT-OSS 20B → strong reasoning on ~16GB systemsGemma 4 → multimodal + efficient performance (Hyaking)🖥️ The real game:Match the model to your machine — not the hype✔ 8GB → small Qwen / DeepSeek✔ 16GB → GPT-OSS / Gemma✔ 32GB+ → Qwen3 30B (sweet spot)✔ 60GB+ → GPT-OSS 120B / Qwen3-Coder-Next📖 I broke everything down (with exact configs + recommendations) in this blog:👉 https://lnkd.in/gM8GGeKb💬 Curious — what are you running locally right now?

## Slide 43

The Best Ollama Models in 2026:
Which Model Should You Run on Your Hardware?
Finding the right model for your system configuration:
8GB-Class Laptops
16GB-Class Systems
32GB+ Workstations
High-End Setups
• qwen3:4b
• gpt-oss:20b
• qwen3:30b
gpt-oss:120b
• deepseek-r1:8b
qwen3:14b
• gemm4:26b
qwen3-coder-next
• gemma4:e2b
gemma4:e4b
qwen3-coder:30b
• deepseek-r1:70b
devstral-small-2
• deepseek-r1:32b
Match the Model to the Machine
Chat
Reasoning
Multimodal
Coding

## Slide 44

How to Build RAG with LangChain + Ollama Locally
(2026 Tutorial)
LangChain gives you every RAG component as a building block
Ollama gives you the models, fully local
Together they're the fastest path to a working RAG system in an
afternoon — no API keys, no cloud, no cost
This tutorial builds the complete pipeline:
load → split → embed → store → retrieve → answer
in runnable Python.
Quick Takeaways
One stack, all local: LangChain + Ollama (ChatOllama + OllamaEmbeddings) + ChromaDB
~60 lines of Python covers the whole pipeline
BGE-M3 via Ollama is the embedding default — strong multilingual, no API key
Pin your LangChain version — its API shifts between releases
This article is to be studied carefully -you will be asked about it at
the exams at the end of P1 and P2!

## Slide 45

What's the deal with chunking?
Advanced RAG: Chunking Strategies Compared (2o26 Guide)
Quick Takeaways
Chunking is the highest-leverage RAG decision — it decides what retrieval can even find
Structure-aware chunking beats size-based chunking — headings and code boundaries are free metadata
Contextual retrieval is the biggest recent win — adds context to each chunk, cutting retrieval failures roughly in half
Benchmark your own corpus — the "best" chunk size is the one your eval set says is best
The Five Strategies Compared
Strategy
How it splits
Cost
Best for
Fixed-size
N tokens per chunk, with overlap
Free
Baseline, homogeneous text
Recursive
Hierarchical separators (headings → paragraphs → sentences)
Free
Default starting point
Semantic
Embedding-similarity drops between sentences
Embedding compute
Prose with shifting topics
Document-aware
Structure: headings, code blocks, tables, sections
Parser work
Markdown, code, PDFs, HTML
Contextual
Any base split + LLM-generated context per chunk
LLM calls per chunk
When retrieval quality matters most

## Slide 46

MCP using Ollama
Model Context Protocol (MCP) using Ollama | by Mehul Gupta |
Data Science in Your Pocket | Medium
• Setting up Ollama • Prepare config.json • Setting up MCPHost

## Slide 47

Select text
descop
Before MCP
After MCP
LLM
LLM
Unified API
Unique API
Unique API
Unique API
Mode
Protoc
Unique API
Unique API
Unique API
MCP Architecture
desc@pe
MCP Server A
Local Data Source A
MCP Protocol
MCP Protocol
MCP Server B
ヒQ
Local Data Source B
Host with MCP
MCP Protocol
Internet
Client (Claude,
IDE, Tools)
MCP Server C
Web
Remote Service C
APIs

## Slide 48

FASTAPI
https://www.reddit.com/r/FastAPI/comments/1q7e9d5/fastapi_for_
ai_apps_in_2026_still_the_best_choice/
• Cf. DAI5 NLP Lecture Week 1
https://www.geeksforgeeks.org/python/introduction-to-fastapi/
https://fastapi.tiangolo.com/tutorial/

## Slide 49

4. Portfolio Exercise
-create a log book (document) with screenshots and comments about the different exercises -create Jupyter notebooks for the different scripts

## Slide 50

Exercises – Preparation for your LLM project (1 of 3)
1. Make your own hobby ChatGPT-like chatbot: create a Jupyter notebook with a script that prompts the user for questions and generates answers about a topic of your choice (hobby). Call one of the free LLM APIs.
– Optional: give it a nice Web GUI
2. Create a variant of your script where the user can switch to one of several LLM APIs (at least 4 – at least 2 of them from Hugging Face) – through a command-line parameter, or at runtime through a prompt, or, if you have a nice GUI, through a selection menu.

## Slide 51

Exercises – Preparation for your LLM project (2 of 3)
3. Set up Ollama on your local machine, loading one of the Ollama library models.
4. Create another variant of your script where you call your local Ollama LLM. You could implement MCP (optional).
5. Run 5 of your prompts from last class through your Ollama chatbot. See any differences? Regression? Anything you could fix through prompt engineering?

## Slide 52

Exercises – Preparation for your LLM project (3 of 3)
6. Improve your Ollama hobby chatbot script by applying RAG using some hand-picked documents of your choice (a manual, a set of Wikipedia pages, some website pages…) – For the RAG application, follow one these tutorials: ▪ https://www.youtube.com/watch?v=Oe-7dGDyzPM ▪ https://www.youtube.com/watch?v=tVwdpQyjtOc ▪ https://www.youtube.com/watch?v=kfbTZFAikcE ▪ Or propose one of your own (quickly double-check with your friendly lecturer)
– Show the improvement by means of screenshots *before* and *after* RAG
