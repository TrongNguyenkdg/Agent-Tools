# DAI6 - LLMs 4 Use Cases

## Slide 1

Data & AI 6 LLMs 4 Use Cases
Version 2026-2027

## Slide 2

Content
1. Supplementing last week’s lectures 1. Mistral Le chonk released 6 Oct. 2026 2. RAG 2. LLM Industry Use Cases – An Overview 1. LLM Use Cases and Implementation Insights 2. 9 +4 top large language model use cases 3. Industry overview of large language model use cases 4. Challenges of large language model use cases 5. 5 steps to implement a large language model
3. Portfolio Exercise 4. LLM Industry Use Cases 2 – Examples from Real Life

## Slide 3

Hack the Future 2o26 - The Curse of Achrona
Hackers: 24 November 2026 – Register now!
CRONOS
theycurse of
achrona
24&25
AROOMWITHAZOO
NOVEMBER
ANTWERP
Ontdek onze challenges
Wanneer kan ik me inschrijven?
De inschrijvingen openen op o5/10/2026 via 2026.hackthefuture.be. We raden aan om je zo snel mo
gelijk in te schrijven, aangezien de plaatsen beperkt zijn en het evenement in het verleden snel volge
boekt was. We sluiten de inschrijvingen ten laatste op 9/1/2o26 , of eerder als het maximum aantal
deelnemers bereikt is.

## Slide 4

1. Supplementing last week’s lectures

## Slide 5

1.1. Mistral Le chonk released 6 Oct. 2026
MISTRAL
MISTRAL
FRONTIER AI
Le chonk
Introducing
Mistral Large 4
IN YOUR HANDS
IN YOUR HANDS
MARDEST
AI FOR THE
PROBLEMS
0%
Back to Blog
14 MIN READ
October 6, 2026
By Mistral
Share this post
Introducing Mistral Large 4 | Mistral

## Slide 6

Le Chonk
Mistral Large 4
NEW
CTF Speedrun
Easy
Medium
Hard
Open-weight hybrid instruct-and-
19 challenges
Mistral Large 4
Solved 18 of 19
reasoning MoE with multimodal input;
Trajectories from an internal
★
unifies instruction, reasoning, and
set of cyber challenges.
agentic capabilities in a single model,
Tool calls and solve times
GLM 5.2
state-of-the-art among open weights on
grounded in actual runs.
cybersecurity, finance, and
Kimi K3
manufacturing, natively fluent in 160+
languages.
DeepSeek v4.1 Flash
MULTIMODAL
REASONING
CODING
GLM 5.3
AGENTIC
CYBERSECURITY
DeepSeek v4 Pro
Input (/M tokens)
$1.36
Replay
Solved in
40 minutes.
Sort by
Difficulty
Category
Output (/M tokens)
$4.18
Today, we're launching a public preview of Mistral Large 4. Unofficially ML4, very officially: le
Read more
Chonk. ML4 pushes the frontier of open-weight performance. You can try the preview API
today on Mistral Studio. Weights drop end of this month.
Frontier performance

## Slide 7

Coding - DeepSWE
Coding - Terminal Bench 4.0
Cyber
Agentic behaviour
Finance Agent
Artificial Analysis - DeepSWE 1.1
K
M
Z
痧
Mistral Large 4 Prev
Kimi K3 w/ Kiml Code CLI
DeepSeek-V4-Pro-0813 w/ Codex
AA-DeepSWE 1.1
* Scores use the numbers evaluated privately by Artificial Analysis ahead of the harness' public launch, these
results will be included on the Artificial Analysis Coding Agent Index upon release of the harness.
Forged in Europe. Built for Al
sovereignty.
ML4 was trained from scratch on 3,800 NVIDIA Grace Blackwell GPUs in Mistral's own
datacenters in Europe. The public preview is served on that same infrastructure. It is a
significant milestone in our long-term investment across infrastructure, research, and

## Slide 8

1.2. How RAG Actually Works
https://medium.com/@gowthami.mv105/how-rag-actually-works-from-encoders-to-the-recall-ceiling-problem-7eabd37d1c47
• Encoder • Dense Vector • Semantic Similarity • Bi-Encoder • Cross-Encoder • Approach 1 — Bi-Encoder only (Single Stage) • Approach 2 — Bi-Encoder (Stage 1) + Cross-Encoder (Stage 2) — Two stage

## Slide 9

1.2. How RAG Actually Works
https://medium.com/@gowthami.mv1o5/how-rag-actually-works-from-encoders-to-the-recall-ceiling-problem-7eabd37d1c47
The Bi-Encoder Retrieval Model
Two independent encoders → Compare embeddings later
"Side effects of ibuprofen?"
"Ibuprofen may cause nausea,
stomach pain...
— Similarity Layer-
Encoder A
Encoder B
0.82
(Query Encoder)
(Doc Encoder)
↑
↑
Cosine Similarity = 0.82
Query Embedding
Document Embedding
←High score→Document is relevant
CCOOCOOCOO
[0.12, 0.88, ...]
[0.10, 0.91, ...]
√Advantages
Limitations
• Precompute doc embeddings (fast retrieval)
Query & document don't interact during encoding
• Scales to millions of docs
May miss nuanced relevance
Ideal for vector databases & RAG pipelines
Depends on embedding quality relevance
Low latency at query time
Approximate semantic matching

## Slide 10

1.2. How RAG Actually Works
https://medium.com/@gowthami.mv1o5/how-rag-actually-works-from-encoders-to-the-recall-ceiling-problem-7eabd37d1c47
The Cross-Encoder Retrieval Model
Single joint encoder → Query & Document interact
USER QUERY + DOCUMENT (Combined Input)
CLS]
side
effects|ibuprofen[sEP] Ibuprofen may causenausea pain...[sEP]
↑
Transformer Model
(Full Cross-Attn)
Query↔ Document Interactions
(Token-level attention)
↑
[CLs] embedding → Linear layer → Score
√Advantages
RELEVANCE SCORE = 0.94
Limitations
Full mutual attention (deep understanding)
Must run for each query-doc pair
Captures nuance & context
• Cannot precompute doc embeddings
Highest accuracy for ranking
Highly relevant document
• Slower at scale
• State-of-the-art relevance scoring
• Best used for re-ranking top candidates

## Slide 11

2. LLM Use Cases – An Overview

## Slide 12

2.1. LLM Use Cases and Implementation Insights
https://lembergsolutions.com/blog/large-language-model-use-cases-and-implementation-insights
Key benefits of large language models
• Delegation of routine tasks to LLMs
• Improved data processing capabilities
• Automation of content generation
• Enhanced interactions with customers

## Slide 13

2.2. 9 + 4 top large language model use cases
How to use LLMs for your business?
目
Smart
Data
Document
Language
Medical diagnosis
chatbots
classification
generation & rewrite
translation
support
Personal
Automatic
Sentiment
Smart
assistants
search
analysis
summarization
And 4 more:
https://www.assemblyai.com/blog/llm-use-cases/
Audio Data Analysis
Customer Support
Education & Training
Cybersecurity

## Slide 14

2.3. Industry overview of large language model use cases 1
Automating
Historical
Patient
documentation
dataretrieval
assistance
processes
Healthcare
Shopping
Product
Tailored
guidance
descriptions
guidance
Ecommerce

## Slide 15

2.3. Industry overview of large language model use cases 2
Documentation
Chatbot
Research
support
assistance
summarization
Energy
Personal in-
Diagnostics
Connectivity
vehicle
notifications
with phones &
assistant
and help
infotainment
Automotive

## Slide 16

2.3. Industry overview of large language model use cases 3
Compliance
Identification
Financial
with
of fraudulent
advisory
regulations
activities
Finance
Legal
Contract
Legal
document
classification
compliance
review
assistance
Legal

## Slide 17

2.4. Challenges of large language model use cases
• Biases within training datasets
• Poor performance with new data (overfitting)
• Data security issues
• Compliance with industry standards

## Slide 18

2.5. 5 steps to implement a large language model
How we will implement LLM for your project
Data preparation
Training process
Validation
Deployment
Monitoring & maintenance

## Slide 19

2.6. 2026 Use Cases Update
55 real-world LLM applications
32 LLM Use Cases in 2026:
and use cases from top
Ultimate Guide
companies
orq.ai
< All posts
COMMUNITY
55 real-world LLM
LARGE LANGUAGE MODELS
applications and use cases
32 LLM Use Cases in
from top companies
2026: Ultimate Guide
Last updated: May 19, 2026
Discover the top LLM use cases companies are
Published: July 15, 2024
investing in to harness GenAl's power in 2025.
January 30, 2025
Reginald Martyr
Marketing Manager
Key Takeaways
LLMs are revolutionizing industries by driving
automation, personalization, and smarter decision-
making.
Businesses leverage LLMs for real-world
applications like customer engagement, content
generation, and predictive analytics.
Orq.ai simplifies LLM development with an end-to-
end platform for building, deploying, and optimizing
Al applications.

## Slide 20

2.6. 2026 Use Cases Update contd.
LLM Use-Cases: Top 1o Industries Using Large Language Models
1. LLM Use-Cases in Healthcare
BT
PENGUIN
2. LLM Use-Cases in Finance
3. LLM Use-Cases in the Legal
Industry
LLM Use-Cases:
Customer
Support
E-commerce
4. LLM Use-Cases in Education
Top Industries Using
三
LLM
5. LLM Use-Cases in Marketing and
Large Language Models
Content
Advertising
Generation
Healthcare
6. LLM Use-Cases in Customer
Service
7. LLM Use-Cases in Media and
Entertainment
Healthcare
Finances
Legal
8. LLM Use-Cases in Human
Resources
Education
Marketing and Advertising
9. LLM Use-Cases in Government
Customer Service
Media and Entertainment
10. LLM Use-Cases in Automotive
Human Resources
Government
Automotive

## Slide 21

e.g. Industry 1: LLM Use-Cases in Healthcare
For medical
For
professionals
patients
+
documentation
clinical
interpretation
radiology
laboratory
analyzing
results
symptom
assessment
summaries
discharge
creating
suggesting
treatment
options
descriptions
disease
analyzing
wearables'
data
generating
clinical
notes
plans
designing
treatment
physician notes
interpreting
mental
health
chatbot
insurance pre-
authorization
diagnostic
assistance
health recom-
personalized
mendations
medication
adherence
summarizing
medical
health risk
rehabilitation
research papers
triage
prediction
guidance

## Slide 22

e.g. Industry 2: LLM Use-Cases in Finance
LLM USE CASES IN BANKING AND
FINANCE
From analysis and research to fraud detection, personalized trading
assistance, and sentiment analysis, the use cases of LLM can be seen
immensely in this industry.
二习
二习
Financial
Fraud
Risk
Analysis and
Detection
Assessment
Research

## Slide 23

e.g. Industry 3: LLM Use-Cases in the Legal Industry
Legal Document Processing Use Cases
One SDK for all legal document workflows
Document Preparatlon
Cllent Intake & ProcessIng
Record KeepIngCompllance
Document Preparation
Timely and accurate document preparation is essential for client
satisfaction. Enable annotation, redaction, and reviewing of
documents within the secure environment of your application,
ensuring all parties are on the same page for preparation and
communication of sensitive materials.

## Slide 24

3. Portfolio Exercise: LLM Business Applications Slides

## Slide 25

Find, Summarize & Present 3 LLM Business Applications
• Search 3 different LLM applications (3 different companies in 3 different industries)
• Make a slide deck with 5 slides for each of the 3 LLM applications:
1. Title + references (URLs)
2. Summary of the use case
3. Diagram for the application’s business logic
4. Your guess of what the key prompt(s) look like
5. Screenshot(s) of the application

## Slide 26

4. LLM Industry Use Cases 2 – Examples from Real Life, Old & New – Question: LLM – ML – Rules

## Slide 27

3.1. KdG Language Technology
& Language Teaching – Slides 2019
Language Technology and
Language Education
Jan van Sas, KdG-
hogeschoolcongres
Antwerpen, 19-3-2019

## Slide 28

Intro - a little personal history in language tech (1)
KULeuven – Germanic Philology – Computational Linguistics [83-87]
Soft-Art - Reference Software [88-92]
o
spell checkers, grammar checkers, hyphenation, thesauri, electronic dictionaries
WordPerfect - Novell [93-98]
writing tools, ConceptNet, natural language interface for help (NLIH)
Lernout & Hauspie - Sail Labs [98-01]
NLIH - AnswerWorks, RoboHelp
o
Vantage [02]
essay scoring, writing feedback

## Slide 29

Intro - a little personal history in language tech (2)
The LingWareHouse ~ Morningsun Technology: consultant taaltechnologie
●
EasyAsk: question-2-query (structured & unstructured search)
XtraMind: InformationMinder (search), MailMinder (classification), EntEx
Butler Hill Group: Microsoft (Bing MT), ATG (lexical resources)
sTEVIN: onderzoek en stimulering Nederlandtalige taaltechnologie (Taalunie)
MIIAtech CTO: text understanding (Tautona), search, CV/Job description matching
O
Mobila: Multichannel communications
O
China startup: voice-based multilingual support chatbot
KDG: Lecturer of Engels for TI [Applied Computer Science] Students [05-11]
Oracle: Director Natural Language Solutions [12-17]
O
Intent Guide, Virtual Assistant
Sovendus: Recommender System [18-19]
●

## Slide 30

Rules – Machine Learning – LLM?
Product Rules ML LLM
Spell checker
Grammar checker
Natural Language Interface for Help (Clippy)
Essay Scoring
Question-to-SQL
MailMinder
Machine Translation
CV / JD Matching
Chatbots
Coupons Recommender System

## Slide 31

3.2. Morningsun Technology (2019 – 20??)
12 Businesses (2024)
MST
晓阳智能
FOUR PILLARS
1. Multilingual AI Services (1o8 languages) ~ MST Karlsruhe
• MAGE: Multilingual Analysis & Generation Engine
LEAP: Language Education & Assessment Platform
2. Multilingual Chatbot platform ~ MST Guangzhou
3. RPA: Hyperautomation ~ MST Hangzhou
International Partnerships
Pudu Robotics (Shenzhen)
YiWise (Hangzhou)
Sino-Dutch Innovation Park / Netherlands Innovation Center (Suzhou)
• Nalantis (Antwerp, Belgium)
• Karel de Grote University College (Antwerp, Belgium)

## Slide 32

MST
晓阳智能
RANGE OF AI PRODUCTS–SERVICES– BUSINESSES
VCA: virtual customer assistant (with MST Guangzhou)
VOC: voice of customer - business intelligence (with MST Hangzhou)
IDP: Intelligent Document Processing (with MST Hangzhou)
Search & Recommendations (w. MST Hangzhou)
5.
RPA: Robotic Process Automation (with MST Hangzhou)
ESG Reporting Automation (with Nalantis)
HR Solutions (TAP, API) (with Nalantis)
8.
AIDA: Al Digital Assistant (with Pudu Robotics)
9.
MDH: Morningsun Digital Health Platform for Brain Science (Autism, Alzheimer)
10.
LEAP: Language Education & Assessment Platform
11. AlCC: Al Call Center - Outbound Calls Automation (with YiWise)
12. Al-SOC: AI Security Operation Center (with MST Hangzhou)

## Slide 33

Rules - Machine Learning - LLM?
MST
2.
晓阳智能
VOC
M
MULTILINGUAL
Multilingual Voice of Customer and Business Insight
HYPERAUTOMATION
Multilingual Market Insights Solution Architecture
Application
Visual
Sentiment Trends
Consumer
Hot Topics
High Frequent Words
Multilingual
23 European
Multilingual Text
Deep Semantic
MAGE AI
Language Lexicon
Sentiment Analysis
Categorization
Expansion
Data
Data Cleaning &
Normalization
Language
Identification
Tokenization
POS&
Morphology
Syntax Analysis
Data Input & Synchronization
Data Quality and Security Check
Data Collection & Integration
Channels
YouTube Instagram
TikTok
facebook
100+
Telegram

## Slide 34

MorningSun Technology: Sentiment Analysis, Spacy-based
Cf. Pdf in Canvas
Sentiment Analysis
MorningSun Technology
Guangzhou/Karlsruhe,2022-01-06

## Slide 35

Sentiment Analysis, Machine Learning-based
https://medium.com/nlplanet/quick-intro-to-aspect-based-sentiment-analysis-c8888aogeda7
Quick intro to Aspect-Based
Sentiment Analysis

## Slide 36

Rules - Machine Learning - LLM?
M
MULTILINGUAL
MAGE IDP Automotive Features Information Extraction (9 Languages)
HYPERAUTOMATION
inputfile: regtst/20220816_500k-json [2022-08-16 13:54:17]
How E-FARM Scaled up its Product Offering and Sales Volume
9: 1-1 / 11 57]
Total # of texts: 1000
To : 7)
10 TIMES?
Tot : a 63
Overall:
precision: 0.9933333333333333
MST
10 TIMES
increase of daily new products
E-FARMis a popular and innovative online
9 LANGUAGES
different languages automated
product features gathered automatically
2 MILLION
Keys:
recall:
ADD_BLUE (101)
:13
recall:
precision: 1.0
F1:
0.9331941544885177
1.0
1.0
晓阳智能
RII 24)
trading platform for used farm equipment
acrossthe whole European market.
AIR_CONDITION (357)
CABIN (322)
precision: 1.0
precision: 1.0
eca1:
F1:
F1:
recall:
0.6666666666666666
0.8
1.8
1.8
Free Text Parser
Summary statistics of REAP evaluation for EN
generated: 2022-11-23 11:19:17.189725
cf. DE / EN /FR quality samples 7.9.2022
CABIN_SUSPENSION (145)
precision: 1.0
recall:
F1:
F1:
recall:
1.8
1.0
1.0
1.0
Precision and recall by label
Total 8 of tests: 20
Quality metrics by label
tuerall:
1.01
0.8
value
0.6
0.4
gstd File): 897
0.2
0.0
Buerall:
1805M8367806
S080SI
CABIN
ARINESEESSION
LINKAGE_FRONT
FOUR_WHEEL_DRIVE
AIR_BRAKE_SYSTEM
CREEPER
AIR_CONDITION
PTFONT
SEATESUSSION
FRONT_AXLE_SUSPENSION
metric
recall
precision
眼阳管能

## Slide 37

Rules -Machine Learning - LLM?
MST
M
MULTILINGUAL
UIAuto RPA Use Case and Served Industries
HYPERAUTOMATION
晓阳智能
End-to-End Process Automation Combining RPA, Al,and BPM Leads to Human-Bot Collaboration
and Visibility
Enhanced visibility leads to
agile improvement. An ability to
add Auto Underwriting Rules is
an example of that.
Application
Retrieve
Data Entry
in Legacy
System
Data from
Appralsal
Retrieve
Auto
No
Underwriting
Predictive
Analysis
Fraud
Creation
Account
Disbursement
Yes
Manual
Underwriting
Industries We Serve
Copyright © 2023 Morningsun Technology GmbH. All rights reserved.
e-Commerce
Banking
Insurance
Government
Logistics
Tax Finance
Complete or partial external use or reproduction is strictly forbidden

## Slide 38

Rules - Machine Learning - LLM?
Demo: Automatic Processing And Classification of
Publicly Available Data => convert Annual Reports
MST
into ESG Score Cards
NΛLΛNTIS
NEW
晓阳智能
! label
page number
6been validated by the Science Based Targots initative (S8).
sentence text
confidence score
0,916613936424255
Deloitte.
PARTNERSHIP
3 E1
4 E1
E1
E1
E1
15 Efforts to reduce our carbon fooprint are ongoing.
152019.
15 of 2022.
152022.
45intensity and c02 emisions reduction.
49 validated by the Science Basod Targets initiative (SDTi).
GH emsons Scope I and 2 reduced by .% compared to 201 and by 7.8% compared to base yer
We ar commited to reducing our carbon fotprint and our emssions reution targets have been
GHG amissions Scope 3 reduced by 8.2% compared to 2021 but ncrased by 2.3% compaed to base
We have se atarget to redueour Scoe 1& 2 Greenhouse Gas Emson te majorty of which
year 2019 (combined data, including joint ventures) because of an expansion of emission disciosures as
0,901846289634705
0,924692094326019
0,922474026679993
0,921057343482971
0,912149548530579
0,911216616630554
E1
E1
E1
50 (compared to 2019) and to reach Carbon Net Zero by 2050.
51 Based Targets initative(SBT).
50 organization.
comes from gas used within our factories and from the electricity we purchase - by 46.2% by 2030
GHG emissions from fuel and gas combustion) Scoe 2 (energy related indirect G emissions): GHG
team cosumdbya orgzaonco othe indirect Gmssons)indirect G mssion
not icud Se ne la indet mssons th ou usi o oaaion
Race to zeroollowing on from aceptane of our aplication to join the Business Ambition for 1.5°C
ambitiouiceba G rution tat haebeen innny valdaby Scine
0,924462914466858
0,912441432476044
0,917617619037628
0,91004741191864
ESG scorecard report to evaluate business performance
13 £1
15 £1
n1
£1
E1
121 Suth Assessment Report's (ARß) Shared Social Economi Pathways (SSPs).
121 as wellas a medium-tem futune time horzon towards the mid-cenury (2040-2050).
5ga msins is te se orenable eletriy where aalable.
S5 actions has been undertakon.
Oursustainable soluonsensure tended fme or achevete samefemetlss mterial,
• In addition, a comprehensive assessment of physical climate change risks and related mitigating
in depth dimate risk study has been conducted together with Ww ormer Wlls owers Watson) to
GRI 3-3Using and investing in renewrable energy sources One of our key enablers to reduce green house
Physical Climate Risk Assessment StudyScopeAs part of Bekaert's climate risk managomen strategy, an
For eachlocation. the changes to material acute and chroni physical climate chane hazard were
considred based on the Fit Assesme Rport (AS), which are maed t he laest Cc
assed for each pathway and key tme horzons wit focuson the current and near te base risk
whether assets are located in zones exposed to climate hazards) to a review of potential vulnerabilities
0,905181348323822
0,915478467941284
0,905063569545746
0,908122599124908
0,913633763790131
0,91472339630127
Environment
Category
Social
Carbon aminsine
Peedact rospenshbity
Cammurity sennce
lenovation
→ Add teid here
+ Lnhour rights
Measures
ESG Score
(Out of 100)
Producdt recpenaiteity
Labouro nghts
Overall score
Statah skoernghts
Elbical stercdard
Add tent hare
Irovalon
Governance
+ Ethical standard
Stakaholder righes
Rescarce uticalion
Copyright © 2024 Momingsun Technology Group. All rights reserved.
→ Add texc here
Complete or partial extemal use or reproduction is strictly forbidden

## Slide 39

Rules - Machine Learning - LLM?
AIDA
'An AIDA in every store'
REINVENTING THE FUTURE OF WORK
ELEVATING CUSTOMER EXPERIENCE WITH AUTOMATION & GENERATIVE AI
Copyright © 2024 Morningsun Technology Group. All rights reserved.
Complete or partial external use or reproduction is strictly forbidden

## Slide 40

Rules - Machine Learning - LLM?
MST
MDH Brain Science Digital Platform - Technology Panorama
9.
晓阳智俞
MDH Technology Panorama
MDH
Disorder
types
Autism
ADHD
Alzheimer
Insomnia
Depression
Learning Disability
Intellectual Disability
Aphasia
Cognitive
OCD
Impairment
basic
services
Diagnosis
Diagnostic Testing
Therapeutic
Content
Therapeutic Dialog
Data Management
Management
Access
Treatment
Diagnostic
Feedback
Recommendations
Therapeutic
Answering
Question
ML/ NLP
Security / Privacy
pretraining model
Pretrained Models for the Medical Sector
technology
Large Language Models
Reasoning / Prompt Engineering
Data Lake
Massive Data Processing – Pretraining
Large-scale Computing Clusters
Copyright © 2024 Momningsun Technology Group. All rights reserved.
Complete or partial external use or reproduction is strictly forbidden

## Slide 41

Rules - Machine Learning - LLM?
10.
A platform-based approach to learning focused on the collaborative and Al-
assisted provision of learning objects in an adaptive and outcome-driven way
LEAP
Our solution
中农
MST
Facilitate
today could look to future students
like a skimpy collection that hardly
does anything."
massive library of online content
By 2030, ... what seems like a
Providers
Content
Pubsh
Improve
Monitoring
Reporting
Concepts
Recommendation
Personalization
Stakeholders
Facilitators
Other
and
晓阳智能
Thomas Froy, DaVinci Institute
Adaptive
中快种
Teachers,
Teach
collaborate
Improve
Dynamic Quiz & Test
Manage
Review
Generation
Share
Learning
Objects
Share
Review
Improve
llaborate
Learn
Students
Tutors
Instant Grading
Curricula
Asesment
Enab1e
Educational Institutions, Learning
Centers, and other Enablers

## Slide 42

MST MDH - KDG Internships 2025-2026
1. Multilingual Autism Therapy App
深圳市枣子科技有限公司
2. Multimodal Using Al to Diagnose ASD
3. Al-powered Toy for Autistic Children
4. PAS: Polyglot Avatar Studio
5. PAS Infrastructure/Deployment
台为低
精准干预方案
成长
晚上好,小枣子
Internship
夜深了，早点休息
Date评估测试
开始评结
BubblePal
BubblePal
Company
Morningsun Technology
TA
DATE第一期训练计划
Morningsun Technology
小赛老师
A German/Chinese Al company dedicated to developing
innovative digital solutions (B2B)across various sectors.
Haivicis
练

## Slide 43

MST MDG -PAS PIPELINES
DOLL CREATION PIPELINE — Build-time (B2B customer in PAS Studio)
B2B Customer (SUI)
API Gateway
CAT - Culture
PMS — Personality
HAM2 -
PRC
TUI - Test
Deploy to LLM
+ Keycloak
Analysis Tool
Matrix System
Voice Clone
Assembly
Preview UI
Namespace
…
Uploads character source
• Logs into PAS Studio web app
Uploads 3-15 sec reference
documents (.txt .pdf .md json)
voice WAV
• JWT token validated
• Routes to Creation
per request
Service :8003
Chunks docs → bi-encoder
CRAG queries → cross-encoder
Anchor Object) JSON → OSS
embeds → vector DB
rereler
anchors
spaCy trait extraction (formality,
Requires CAO from Step 3
• LLM scores personality -1 to +1
Output → PMO (Personality
Model Object) JSON → OSS
sentiment, syntax)
across 4 layers
•Stores reference.wav +
• Processes uploaded
• ChatterboxTTS (ResembleAI)
reference WAV (3-15 sec)
clones voice identity
meta json in voice_store → OSS
Production Ready
• CAO + PMO + voice meta
• pipeline/avatars check →
combined
Configuration confirmed
• B2B customer talks to
• Checks personality match,
• X-Consistency-Score and
X-Anchors-Used response
avatar in browser
voice match, culture accuracy
headers visible
• New customer = new
On approval → PRC pushed to
• CAO + PMO loaded into Redis
customer Kubernetes namespace
(keyed by JWT doll token)
namespace in LLM node pool
iterate if personality/voice mismatch -
RUNTIME CONVERSATION PIPELINE — Every conversation on the hardware doll
Korvo / ESP32 Doll
API Gateway
+ Auth
HAM1 — Speech
HAM2 - Text to
S(Pe (Ts)
Korvo / ESP32 Doll
opne saungdes 00
End user speaks to the doll
(PCM-16, 16kHz mono)
START of loop
滋
/pipeline/respond
avatar_id +
WAV fle +
language
POST
Routes to ASS service :8002
• SLB → Ingress NGINX
• JWT doll token validated
by Keycloak
routed to
HAM1
audio
• Silero VAD detects speech
Output → transcript text
Parakeet TDT v3 (batch, cumment)
• Vosk streaming (future
WebSocket path)
boundaries
transcript
→ TOG
Ilama3.1:8b via llama → generates reply
Output → GOT (Generated OUutput Text)
Composes system prompt:
Semantic cache (l-MniLM-L6-v2) for
identity block + style constraints + cultural anchors
repeated queries
Redis / Tair - CAO + PMO hot cache
personality + culture context
GOT
text
• Output → PCM-16 WAV
ChatterboxTTS (ResembleAI) —
• Cloned voice identity pplied
• PMS scores control prosody:
energy spch ate pith variance
warmth → solt onset + upward inflectionn
formalty →articulation style
from voice_store
PCM-16
WAV
reply
WAV decoded by
• Audio played on
ESP-ADF wav_decoder
doll speaker
照
END of loop →
user hears reply
next user utterance starts loop again
Alibaba Cloud ACK Infrastructure - Shared Across Both Pipelines
LEGEND - Arrow Key
GLOSSARY — Key Terms
metrics
A. System Node Pool
Fluentd / SLS
log collection
all sevices
RabbitMQ
emit here
sage broker
app_version on
every message
B. Analytics Pipeline
Logstash
vent tonsdormation
Elasticsearch
analytics store
MST admin
dashboard
Kbana
API Gatemay
C1. Studio Node Pool (Shaed Application Logic)
Redis /Tair
cache
Keycloak
auth
Creation Service
(CAT + PMS)
:8003
I- (HAMI + HAM2)
ASS Service
:8002
TUI Preview
(n 2s4)
TOG pod • LLM pod · HPA
TOG pod • LLM pad - HPA
C2. LLM Node Pool (GPU)
expands per custom
ns: customer-A
ns: customer-B
ns: customer-N
• CAO JSON
(Objedt Sterage)
• PMAO JSON
neference WA/
Stores:
oss
4-.
---$
Creation flow
dashed AMBER
feedback loop
thck sold GREEN
= Runtin
dashed GREY
= Analyfics events
loep (Pipeine 2)
thick solid AMBE R
(Ppeine 1)
Iteration /
HAM1
HAM2
CAT
ASS
CAO
PMS
PRC
TOG
GOT
TU
SLB
PMO
HPA
SUI
Cuhural Ancer Oj - kwdge grph 250N hamCA
Tert Outpud Gen
od Ousput Test
(analytics events from llsevices)
oss
ACK

## Slide 44

MST - Flexbot
研发设计能力
车规级空间
合作设计
·入选海心沙科技岛常年展（广
州30家科技企业之一）
·列入广州开发区黄埔区机器人
创新产品目录、机器人+应用
示范典型案例清单
自行屋
空间折叠设计
新物种概念MPV
全球首创空间配置技术与三维数组算法
Balance of life
部分知识产权：
• 核心技术发明专利已获授权
• 国际PCT专利申请在途
已获3项发明专利、7项实用新型专利、
4项外观专利的授权
· 已获6件软件著作权、48件商标授权
· 算法以商业秘密保护
Häagen-Dazs

## Slide 46

Overreliance on LLMs
I have a few questions
what does this code on
about your last pull
lines 172 to 210 do?
request.
It makes our
application work.
Sure but what
specifically does it do?
You told it?
I told it to validate
mean it validates
the form data.
the form data.
Can you explain further?
https://InstantProgrammerGPT.ai
Prompt:
what do you do when you use
an LLM to write code that
you don't understand and
someone asks you about it?
Sure... one sec.
*0
©Copyright schematical.com 2025
