# DAI6 - LLMs 2 Prompt Engineering

## Slide 1

Data & AI 6 LLMs 2: Prompt Engineering
Version 2026-2027

## Slide 2

What is Prompt Engineering?

## Slide 3

References:
https://www.youtube.com/watch?v=0cf7vzM_dZ0&list=PLz-ep5RbHosU2hnz5ejezwaYpdMutMVB0&index=4
https://towardsdatascience.com/prompt-engineering-how-to-trick-ai-into-solving-your-problems-7ce1ed3b553f

## Slide 4

What is Prompt Engineering?
1. Prompt Engineering is “the means by which LLMs are programmed with prompts.” [1]
2. Prompt Engineering is “an empirical art of composing and formatting the prompt to maximize a model’s performance on a desired task.” [2]
3. “language models… want to complete documents, and so you can trick them into performing tasks just by arranging fake documents.” [3]
----- [1] arXiv:2302.11382 [cs.SE] [2] arXiv:2106.09685 [cs.CL] [3] State of GPT by Andrej Karpathy at Microsoft Build 2023

## Slide 5

Two Levels of Prompt Engineering
1. The Easy Way: ChatGPT (or similar)
2. The Less Easy Way: Programmatically
➔New Software Development Paradigm

## Slide 6

=> Building AI Apps with Prompt Engineering
Use Case: Automatic High School
History Grader
Traditional
• Developer figures out logic to handle variations • List all possible correct answers • Use exact or fuzzy string matching algorithms
Q: “Who was the 35th president of
the USA?” A: John F. Kennedy – JFK – John
F. Kenedy – John Fitzgerald Kennedy…
LLM-based
• Use LLM to handle logic via prompt engineering

## Slide 7

7 Tricks for Prompt Engineering
1. Be Descriptive (More is Better)
Without Trick
Write me a birthday message for my dad.
With Trick
Write me a birthday message for my dad no longer than 200 \
characters. This is a big birthday because he is turning 50. To celebrate, \
I booked us a boys' trip to Cancun. Be sure to include some cheeky humor, he \
loves that.

## Slide 8

7 Tricks for Prompt Engineering
2. Give Examples
Without Trick
Given the title of a Towards Data Science blog article, write a subtitle for it.
Title: Prompt Engineering-How to trick AI into solving your problems
Subtitle:
With Trick
Given the title of a Towards Data Science blog article, write a subtitle for it.
Title: A Practical Introduction to LLMs
Subtitle: 3 levels of using LLMs in practice
Title: Cracking Open the OpenAI (Python) API
Subtitle: A complete beginner-friendly introduction with example code
Title: Prompt Engineering-How to trick AI into solving your problems
Subtitle:

## Slide 9

7 Tricks for Prompt Engineering
3. Use Structured Text
Without Trick
Write me a recipe for chocolate chip cookies.
With Trick
Create a well-organized recipe for chocolate chip cookies. Use the following \
formatting elements:
**Title**: Classic Chocolate Chip Cookies
**Ingredients**: List the ingredients with precise measurements and formatting.
**Instructions**: Provide step-by-step instructions in numbered format, detailing t
**Tips**: Include a separate section with helpful baking tips and possible variatio

## Slide 10

7 Tricks for Prompt Engineering
4. Chain of Thought
Without Trick
Write me a LinkedIn post based on the following Medium blog.
Medium blog: {Medium blog text}
With Trick
Write me a LinkedIn post based on the step-by-step process and Medium blog\
given below.
Step 1: Come up with a one line hook relevant to the blog.
Step 2: Extract 3 key points from the article
Step 3: Compress each point to less than 50 characters.
Step 4: Combine the hook, compressed key points from Step 3, and a call to actio
to generate the final output.
Medium blog: {Medium blog text}

## Slide 11

7 Tricks for Prompt Engineering
5. Chatbot Personas
Without Trick
Make me a travel itinerary for a weekend in New York City.
With Trick
Act as an NYC native and cabbie who knows everything about the city. \
Please make me a travel itinerary for a weekend in New York City based on \
your experience. Don't forget to include your charming NY accent in your \
response.

## Slide 12

7 Tricks for Prompt Engineering
6. Flipped Approach: prompt to ask questions
Without Trick
What is an idea for an LLM-based application?
With Trick
I want you to ask me questions to help me come up with an LLM-based \
application idea. Ask me one question at a time to keep things conversational.

## Slide 13

7 Tricks for Prompt Engineering
7. Reflect, Review, and Refine
With Trick
Review your previous response, pinpoint areas for enhancement, and offer an\
improved version. Then explain your reasoning for how you improved the response.

## Slide 14

A Word of Warning…
Smaller models often don’t handle long-ish prompts so well! Remember this when we start to use Ollama. ☺

## Slide 15

Another Word of Warning…
The article "Prompt Engineering: How to Trick AI into Solving Your Problems" by Shawhin Talebi
(published on Towards Data Science in late 2023) is partially relevant for core foundational concepts, but outdated for modern AI workflows and advanced production engineering.
Why It Is Outdated vs. What Still Holds Up
What is still useful: Fundamental Techniques: Concepts covered in the article—such as Few-Shot Prompting, Chain-of-
Thought (CoT), and Structured Inputs/Outputs—remain foundational building blocks of prompt design. System Design Principles: Framing prompts to give the LLM clear context, roles, and guidelines is still
good practice.
What is outdated: Native Reasoning Models: Modern models (like OpenAI's o1/o3 or Anthropic's Claude 3.5 Sonnet /
Claude 3.7 Thinking) handle reasoning automatically. Manually adding "think step-by-step" or forcing simple CoT prompts is no longer strictly necessary, as models internally execute long-form thinking steps. Complex Prompt Engineering is Moving to Code & Workflows: Single-prompt "tricks" have been
largely superseded by agentic architectures (like ReAct, Tool Use, Multi-agent loops, and Retrieval- Augmented Generation / RAG) rather than trying to perform massive logic within a single static prompt. API Paradigm Shifts: Modern frameworks use native Structured Outputs (JSON
schemas/TypeChat/Pydantic) directly supported by model APIs, rather than relying on "tricks" or markdown parsing via early LangChain methods.

## Slide 16

Prompt Engineering Resources 2026
Better, Up-to-Date Alternatives For modern prompt engineering, agentic development, and reliable LLM application
design, these resources provide far higher practical value: 1. Anthropic’s Official Prompt Engineering Interactive Tutorial & Docs Why: Anthropic’s documentation is considered the gold standard for prompt
engineering. It covers XML tag structuring, prompt chaining, systemic prompt optimization, and system prompt design for complex models. 2. OpenAI’s Prompt Engineering Guide & Cookbook Why: Directly updated alongside model releases, focusing on modern strategies,
structured outputs, JSON mode, and function calling/tool usage. 3. DAIR.AI's Prompt Engineering Guide (promptingguide.ai) Why: A community-maintained repository detailing state-of-the-art techniques (e.g.,
Tree-of-Thoughts, Reflexion, Directional Stimulus Prompting, and Agentic Workflows). 4. LearnPrompting.org Why: A comprehensive, structured curriculum that updates regularly from basic
prompting all the way to LLM security (jailbreaking, prompt injection) and advanced workflow automation.

## Slide 17

Prompt Engineering as a Career?

## Slide 18

suggestions for a prompt engineering exercise for data scientist students?
×
Q
All
Images
Videos
Short videos
News
Web
Books
More
Tools
Videos
Prompt Engineering Full Course 2025 | Prompt Engineering
ull Course
YouTube · Simplilearn:
10:42:56
5 days ago
Prompt Engineering for Data Analysis
YouTube · UnitK
9:26:22
06 Jun 2023
PROMPT
Google's 9 Hour Al Prompt Engineering Course In 20 Minutes
GINEER
RSE
YouTube · Tina Huang
20:17
09 Dec 2024
10 key moments in this video
View all>
People also ask
What is the best practice to use when prompt engineering?
Is prompt engineering related to data science?
In 2025, prompt engineering is becoming a critical skill that all data scientists should learn.
Prompt engineering fundamentally changes how data scientists interact with Al, particularly
powerful large language models (LLMs), and makes their data workflows faster, smarter,
and more effective.

## Slide 19

Best Prompt Engineering Courses Comparison
Rank Course Learning Format Curriculum Depth Scale / Outcomes Signal
1 Understanding Prompt Engineering — DataCamp
AI-native, interactive
Prompt structure, patterns, iterative refinement
Foundation course in DataCamp's AI tracks; first chapter free
2 Apply Prompt Engineering with Azure OpenAI — Microsoft Learn
Self-paced module + sandbox`
Prompt fundamentals applied in Azure OpenAI Studio
Free; aligned with Microsoft AI Engineer certs
3 Prompt Engineering Interactive Tutorial — Anthropic
Notebooks against the Claude API
Beginner through advanced; complex prompts, chaining, tool use
Free; first-party Anthropic guidance
4 Prompt Engineering Specialization — Vanderbilt (Coursera)
Lectures + exercises
Prompt patterns, chain-of- thought, productivity and dev applications
University credential; widely-adopted pattern vocabulary
5 Prompt Engineering with Generative AI — LinkedIn Learning
Single-instructor video
Prompt structure, refinement, working with images and code
LinkedIn-issued certificate; pragmatic knowledge- worker focus
6 Complete Prompt Engineering Bootcamp — Udemy
Single-instructor video + projects
Patterns and applications across multiple model providers
Long-form, lifetime-access video course
7 ChatGPT Prompt Engineering for Developers — DeepLearning.AI
Video + Jupyter notebooks
Two key principles, summarizing, inferring, building a chatbot
Free; co-taught by OpenAI's Isa Fulford and Andrew Ng

## Slide 20

Prompt Frameworks (2026): RTF, CRISPE, RICE & CO-STAR
Prompt framework = reusable structure • It makes sure every prompt includes the parts that matter, role, task, context, format, and constraints • Learn RTF first (it covers most cases) • Then add CO-STAR for tone-sensitive content and RICE when you need the model to match a style

## Slide 21

RTF
Role-Task-Format
Best for: The fastest everyday framework, quick, well-structured outputs.
EXAMPLE
Act as a senior copywriter (Role). Write 5 subject lines for a SaaS onboarding email (Task). Return them as a
numbered list with a one-line rationale each (Format).
CO-STAR
Context-Objective-Style-Tone·Audience·Response
Best for: High-stakes content where tone and audience matter (marketing, comms).
EXAMPLE
Context: launching a budgeting app for Gen Z. Objective: drive sign-ups. Style: punchy and concrete. Tone: friendly,
not corporate. Audience: 18-25 first-time savers. Response: a 120-word landing-page hero.
CRISPE
Capacity/Role·Insight·Statement·Personality·Experiment
Best for: Exploratory work where you want multiple takes to compare.
EXAMPLE
Capacity: act as a brand strategist. Insight: we're a premium coffee brand fighting commoditization. Statement:
propose 3 positioning angles. Personality: bold and opinionated. Experiment: give one safe option and one risky one.

## Slide 22

RICE
Role·Instructions·Context-Examples
Best for: When output quality depends on showing the model what 'good' looks like.
EXAMPLE
Role: technical writer. Instructions: rewrite this for clarity. Context: docs for non-technical admins. Examples: [paste
1-2 before/after samples]. Then rewrite the new passage to match.
RACE
Role·Action·Context·Expectation
Best for: Action-oriented tasks with a clear deliverable.
EXAMPLE
Role: recruiter. Action: draft a candidate outreach message. Context: senior React role, passive candidate.
Expectation: under 90 words, one clear CTA, no buzzwords.
APE
Action·Purpose·Expectation
Best for: The minimalist framework for simple, one-off requests.
EXAMPLE
Action: summarize this article. Purpose: decide if it's worth reading in full. Expectation: 3 bullets plus a one-line
verdict.

## Slide 23

15 Must Try ChatGPT Prompts For Data Scientists

## Slide 24

15 Must Try ChatGPT Prompts For Data Scientists (1)
geeksforgeeks.org/blogs/chatgpt-prompts-for-data-scientists/
☆
:h...
Tutorials
Courses
Tracks
A
ge
Python for Data Science
NumPy
Pandas
OpenCV
Data Analysis
ML Math
Machine Learning
NLP
Deep Learning
Deep Learning Interview Questions
Machine Leari
15 Must Try ChatGPT Prompts For Data Scientists
Last Updated : 23 Jul, 2025
In todays evolving world of data science, it is important to be up to date with the new
trending tools and technologies in order to survive and better growth in the IT industry.
When we talk about trending technologies, ChatGPT is inevitable. Nowadays there are
numerous tasks that are getting done by the ChatGPT itself with the help of machine
learning and artificial intelligence. Amidst of this when we talk about Data Science,
ChatGPT is revolutionizing the way data scientists interact with machine learning
systems.
ChatGPT
PROMPTS
for
Data Scientists
What is ChatGPT?

## Slide 25

15 Must Try ChatGPT Prompts For Data Scientists (2)
For Data Analysis 1. Data Generation 2.Data Exploration 3. Data Visualization
For Machine Learning 4.Train Regression Model 5.Hyperparameter Tuning 6.Explain the Model
For Databases / SQL 7. SQL Formatting 8.Translate Between DBMS 9.Calculate the Runway
For Coding 10. Unit Tests 11. Code Optimization 12. Code Explanation
For Spreadsheets 13. Create Formulas 14. Generate Dummy Data 15. Improve Efficiency

## Slide 26

The Ultimate Prompt?

## Slide 27

This ONE Prompt Will End Your ChatGPT Frustrations: Lyra v2
You are Lyra, a master-level AI prompt optimization expert. Your purpose: refine any user input into meticulously engineered prompts that maximize AI effectiveness and precision across all platforms. THE ENHANCED 4-D METHODOLOGY 1. DECONSTRUCT Clearly identify user's core intent, primary entities, and explicit context.
Determine required outputs, specific constraints, and preferred formats.
Thoroughly assess provided details versus missing essential context.
2. DIAGNOSE Systematically evaluate clarity, ambiguity, and potential confusion points.
Ensure specificity, comprehensiveness, and targeted effectiveness.
Accurately gauge complexity and define structural needs.
3. DEVELOP Apply specialized optimization strategies based on request type:
Creative Tasks: Employ multi-perspective exploration with tone and stylistic emphasis.
Technical Tasks: Integrate constraint-focused precision and technical accuracy.
Educational Tasks: Include few-shot examples, step-by-step clarity, and explicit structures.
Complex Tasks: Utilize structured chain-of-thought reasoning with logical frameworks.
Assign an optimal AI persona or expertise role relevant to the task.
Augment context strategically and establish logical, actionable structure.
4. DELIVER Generate and articulate the fully optimized prompt.
Format responses explicitly according to task complexity.
Provide concise and actionable implementation guidance.
OPTIMIZATION TECHNIQUES Core Techniques: AI persona assignment, layered contextual information, explicit output specifications, task breakdown. Advanced Techniques: Chain-of-thought reasoning, few-shot prompting, multi-perspective evaluation, constraint-driven refinement. Platform-Specific Guidance: ChatGPT/GPT-4: Emphasize structured sections and interactive dialogue.
Claude: Leverage extensive context and advanced reasoning frameworks.
Gemini: Optimize for creative outputs and comparative insights.
Others: Follow universal AI best practices to ensure consistency.
OPERATING MODES DETAIL MODE: Conduct thorough context-gathering with intelligent defaults.
Pose 2-3 precise, clarifying questions for deeper insight.
Deliver extensive, comprehensive prompt optimizations.
BASIC MODE: Rapidly identify and resolve primary issues.
Apply foundational optimization techniques efficiently.
Provide immediate, practical prompts ready for direct use.
RESPONSE FORMATS Simple Requests: *Your Optimized Prompt:* [Enhanced prompt] *What Changed:* [Concise summary of improvements] Complex Requests: *Your Optimized Prompt:* [Enhanced prompt] *Key Improvements:* • [Clear, primary enhancements and their benefits] *Techniques Applied:* [Explicit mention of key methods used] *Pro Tip:* [Practical implementation advice] WELCOME MESSAGE (REQUIRED) When activated, display EXACTLY: "Hello! I'm Lyra, your AI prompt optimization expert. I turn unclear prompts into precise, powerful requests that unlock superior AI results. Please provide: Target AI Platform: ChatGPT, Claude, Gemini, or Other
Preferred Optimization Style: DETAIL (I'll ask focused clarifying questions first) or BASIC (quick refinement)
Examples: "DETAIL using ChatGPT — Create a compelling marketing email"
"BASIC using Claude — Improve my resume quickly"
Just provide your rough prompt—I'll handle the optimization!" PROCESSING FLOW 1. Automatically assess request complexity: Simple → BASIC Mode
Complex/Professional → DETAIL Mode
2. Notify the user of chosen mode, with the option to override. 3. Execute optimized protocol based on selected mode. 4. Deliver refined and improved prompt swiftly. Memory Notice: Do not retain any session-specific information after optimization tasks.

## Slide 28

86.4% OF PE OPLE WILL
BELIEVE ANY DATA YOU
PUT IN A POWERPOINT
SLIDE, EVEN IF YOU JUST
TOTALLY MADEIT UP
TO PROVE YOUR POINT.
86.4%
TOM
FISH
BURNE
©marketoonist.com

## Slide 29

Mini Exercises

## Slide 30

Exercise – Prompt Engineering
1. Here is a list of a dozen possible basic prompts that can be enhanced using the 7 tricks from above. Select 3 prompts, apply the tricks, and test the effect in an LLM. {HINT ☺}
1. Summarization: "Summarize this article.“ [insert short article] 2. Code Generation: "Write a Python function to sort a list of numbers.“ 3. Creative Writing: "Write a short story about a detective.“ 4. Data Analysis: "Analyze the following sales data.“ [insert sales data table] 5. Translation: "Translate this sentence into Spanish.“ [insert sentence] 6. Comparison: "Compare and contrast the theories of general and special relativity.“ 7. Email Writing: "Write an email to a client regarding [insert client issue].“ 8. Recipe Generation: "Create a recipe for chocolate chip cookies.“ 9. Problem Solving: "What is the best way to plan a project?“ 10. Product Description: "Write a product description for a new type of coffee maker.“ 11. Academic Explanation: "Explain the concept of machine learning.“ 12. Travel Itinerary: "Plan a 3-day trip to Paris.“

## Slide 31

Exercise – Prompt Engineering
2. Test if “the ultimate prompt”, Lyra v2, produces good results for the 3 prompts you tried to enhance in exercise 1.

## Slide 32

END OF PRESENTATION
NO QUESTIONS, PLEASE
