# DAI6 - LLMs 5 Multimodal LLMs

## Slide 1

Data & AI 6 LLMs 5 Multimodal Large Language Models (MLLMs)
Version 2026-2027

## Slide 2

Content
1. MLLMs – Introduction 2. MLLM Architectures and Applications 1. Image IO 2. Audio IO 3. Video IO
3. Portfolio Exercise

## Slide 3

1. MLLMs – Introduction

## Slide 4

Multimodal LLMs - what are they, and how do they work?
https://www.ionio.ai/blog/a-comprehensive-guide-to-multimodal-llms-and-how-they-work
Unimodal Learning
Dog is an animal
Describe dog
W77
which can...
Multimodal Learning
Make a song about dog
Describe this image
LLM
This is an image of a dog
sitting on grass
Give me the image of dog

## Slide 5

What is a Multimodal LLM?
A multimodal Language model is an advanced version of
artificial intelligence model that is capable of generating and processing multiple modalities or forms of data. Unlike traditional language models that primarily focus on textual data, multimodal LLMs have the ability to understand and generate content from diverse sources such as text, images, audio, and even video.
In simpler terms, a multimodal LLM is an AI system that can
perceive and create content that involves more than just text. It can understand and generate information that combines text with visual elements like images or diagrams, audio recordings, or even videos.

## Slide 6

Multimodal Understanding
Multimodal Understanding
LLM Backbone
GPT
LLaMA-2
Modality Encoder
Input Projector
Chinchilla
TXT
Flan-T5

## Slide 7

Multimodal Generation
Multimodal Generation
LLM Backbone
GPT
LLaMA-2
Output Projector
Modality Generator
Chinchilla
TXT
Flan-T5

## Slide 8

MULTIMODAL LLMS · HISTORICAL PERSPECTIVE
Multimodal AI,
2018–2026
From CLIP to Multimodal Agents
Represent → Align → Connect → Instruct → Reason → Act

## Slide 9

Rchearte
Intro
KEY FINDINGS
Side7
- Compelave Anolyia
Jan Sn Sas
YY20M
"What is the person probably trying to
«¿op

## Slide 10

THE PROBLEM?
An LLM cannot see
“What is the person probably trying to do?”
What has to happen before a language model can answer?
Today’s question: how did we build that bridge?
PIXELS
Image
↓
visual representation
TOKENS
Text
↓
token representation
↓
??? — the bridge
↓
LLM
2018–20 Represent 2021 Align 2022 Connect 2023 Instruct 2024–26 Reason & act

## Slide 11

2018–20 · PREH ISTORY
Two separate worlds
Computer vision
• ImageNet, CNNs
• Classification, detection
• Segmentation
Learned fixed visual categories
no shared
semantic
space
Language
• Word embeddings
• Transformers
• BERT, GPT pretraining
Learned textual concepts
2019 ViLBERT · VisualBERT · LXMERT — first try: can we learn joint representations of images and words?
2018–20 Represent 2021 Align 2022 Connect 2023 Instruct 2024–26 Reason & act

## Slide 12

2021 · RADFORD ET AL., OPENAI
CLIP: images and words, one space
Image → Image encoder → vector
Text → Text encoder → vector
similarity: pull matching pairs together, push others apart
Trained on 400M image–text pairs from the web · zero-shot: classify by prompting with text
BEFORE
“This image is class 17.”
AFTER
“This image matches a dog playing in snow.”
CAVEAT
Not an MLLM: it retrieves and classifies, but cannot write a description.
Principle: natural language becomes a universal interface to visual concepts.
2018–20 Represent 2021 Align 2022 Connect 2023 Instruct 2024–26 Reason & act

## Slide 13

2022 · ALAYRAC ET AL., DEEPMIND
Flamingo: let the LLM see
Image / video
→
FROZEN
Vision encoder
→
NEW
Perceiver Resampler
→ NEW · FROZEN LLM
Cross-attention into the LLM
→
Text
CLIP · 2021
“Images and words mean similar things.”
FLAMINGO · 2022
“The language model can condition its generation on what it sees.”
Handles interleaved images, video and text, and learns new tasks from a few examples in the prompt.
2018–20 Represent 2021 Align 2022 Connect 2023 Instruct 2024–26 Reason & act

## Slide 14

2023 · LI ET AL., SALESFORCE
BLIP-2: a small, learned bridge
Image
→ FROZEN
Vision encoder
→ TRAINABLE · SMALL
Q-Former
→ FROZEN
LLM
→
Text
A set of learned query vectors pulls the visually relevant features out of the frozen encoder and hands them to the frozen LLM.
Only the bridge is trained, so the method is cheap to adapt to new encoders and LLMs.
“Don’t rebuild the models. Learn the interface.”
2018–20 Represent 2021 Align 2022 Connect 2023 Instruct 2024–26 Reason & act

## Slide 15

2023 · LIU ET AL.
LLaVA: the recipe everyone copied
Image → CLIP vision encoder
sees
→ Projection
translates
→ LLM (Vicuna)
reasons + writes
→ Helpful answer
THE FORMULA FOR 2023–24 PAPERS
MLLM = Vision encoder + Connector + LLM + multimodal instruction tuning
Instruction data: ~158K image conversations generated with GPT-4 from captions and boxes.
2018–20 Represent 2021 Align 2022 Connect 2023 Instruct 2024–26 Reason & act

## Slide 16

2023–24 · FROM RESEA RCH MO DULE T O PROD UCT
Multimodality becomes a product
GPT-4V Gemini Claude 3 GPT-4o Llama 3.2 Vision Qwen2-VL
EARLIER VLM
image → encoder → adapter → LLM → text
Vision bolted onto a text model
MULTIMODAL FOUNDATION MODEL
image
text
audio
video
screen
→
one multimodal model
→
text
audio
actions
“Multimodal LLM” becomes too narrow a name: modalities are first-class inputs and outputs.
2018–20 Represent 2021 Align 2022 Connect 2023 Instruct 2024–26 Reason & act

## Slide 17

2024–26 · COMP UTER U SE AND AGENT S
From seeing to acting
SEE
↓
UNDERSTAND
↓
REASON
↓
ACT
↓
VERIFY
↺act again
INPUTS NOW INCLUDE
Text Images Audio Video Documents Screenshots UI states
Tool / API outputs
The question shifts from
“Can the model understand an image?”
to
“Can it perceive an environment, reason about it, and act within it?”
2018–20 Represent 2021 Align 2022 Connect 2023 Instruct 2024–26 Reason & act

## Slide 18

RECAP
The whole story in one slide
2018–20
Represent
ViLBERT, VisualBERT, LXMERT
Align
CLIP, ALIGN
Connect
Flamingo, BLIP
Instruct
BLIP-2, LLaVA, GPT-4V
2024–26
Reason + act
GPT-4o, Gemini, Claude, Qwen-VL, agents
WHAT CHANGED?
Represent ──► Align ──► Connect ──► Instruct ──► Reason ──► Act
2018–20 Represent
2021 Align
2022 Connect
2023 Instruct
2024–26 Reason & act

## Slide 19

14:00 · FOR THE REST OF THE COURSE
Three questions for any model
Where does visual information enter?
vision encoder
native tokens
cross-attention
early fusion
How is it connected to language?
projection Q-Former
cross-attention
shared transformer
What can it actually do?
retrieve classify
describe reason
generate use tools
act
The history of multimodal AI is largely the history of better interfaces between modalities.
2018–20 Represent 2021 Align 2022 Connect 2023 Instruct 2024–26 Reason & act

## Slide 20

APPENDIX · HANDOUT
The question each model answered
Model The question it answered
ViLBERT / VisualBERT Can we learn joint vision–language representations?
CLIP Can language supervise visual learning at web scale?
Flamingo Can an LLM consume visual information?
BLIP-2 Can we efficiently connect frozen vision and language models?
LLaVA Can that connection become an instruction-following assistant?
GPT-4V / Gemini Can multimodality be a general foundation-model capability?
Multimodal agents Can a model perceive, reason and act across modalities?
2018–20 Represent 2021 Align 2022 Connect 2023 Instruct 2024–26 Reason & act

## Slide 21

Major Families of Multimodal LLMs - 2026
Model family Organization Major modalities Why it matters
GPT-6 / GPT-6 Astra OpenAI Text, images, vision, computer/screen interaction
Frontier general-purpose reasoning and agentic/computer-use capabilities
Gemini 3.x / Gemini 4 Google DeepMind Text, image, audio, video, documents Probably the broadest native multimodal stack; especially strong for video/audio
Claude 5.x Anthropic Text + images Strong vision + reasoning, coding, documents and professional workflows
Qwen 3.x / Qwen-VL Alibaba Text, image, video depending on model Major open/open-weight ecosystem, particularly strong in vision-language
Llama 4 Meta Text + image Important open-weight multimodal family and widely used for customization
Mistral multimodal models Mistral AI Text + image/document vision Efficient models, European ecosystem, strong document/OCR applications
Gemma 3 / newer Gemma models Google Text + image Smaller/open-weight models suitable for local deployment
Grok xAI Text, image and increasingly richer media/tool interaction
Consumer-facing multimodal model integrated with the X ecosystem
InternVL / InternLM-VL Shanghai AI Lab / open ecosystem Text + image/video Important open vision-language research models
DeepSeek multimodal variants DeepSeek Increasingly multimodal Major open-model ecosystem, especially notable for reasoning/coding

## Slide 22

Applications of Multimodal LLMs
• Revolutionizing Search Engines: Imagine you can search for images, audios or videos from single search engine and you can also get results in the form of different modalities. Multimodal LLMs can make revolution in this capability of search engines. • Boosting E-commerce Experiences: Imagine trying on clothes virtually without leaving your home! Multimodal LLMs could analyze your body measurements and a chosen garment (image or video) to create a realistic simulation of how it would look on you. Also it can provide suggestions on clothes according to your fashion. • Medical Diagnosis and Treatment: Multimodal LLMs could analyze medical images (X-rays, MRIs) alongside patient medical history and even speech patterns during consultations to assist doctors in diagnosis. They could also generate reports summarizing findings and suggest potential treatment plans based on the combined information. • Empowering Education: Learning can be more engaging and interactive with multimodal LLMs after support of multiple modalities. It will also increase the ability of customer service chatbots of working with human support tickets by analyzing the images or videos of customer issues to provide more detailed solution or feedback on tickets.

## Slide 23

Future Directions and Trends
• Increased Modality Support: While current multimodal LLMs primarily focus on integrating text, images, and sometimes audio, future research is likely to explore incorporating a wider range of modalities. This could include video, 3D data, sensor data, and even virtual or augmented reality inputs. Handling diverse modalities will enable more natural and comprehensive human-machine interactions. • Self-Supervised Multimodal Learning: Self-supervised learning has been a game-changer for unimodal models, allowing them to learn rich representations from vast amounts of unlabeled data. Future research is likely to explore self-supervised learning techniques specifically tailored for multimodal data, leading to more powerful multimodal representations without relying on extensive annotated datasets. • Enhanced Reasoning and Grounding: Current MLMs excel at processing information, but the next step is true multimodal reasoning. Imagine an LLM that analyzes a medical image, reads a patient's medical history, and generates a diagnosis with explanations – that's the power of future multimodal reasoning. • Focus on Explainability and Trust: As MLMs become more complex, ensuring explainability and trust will be paramount. Users will need to understand how these models arrive at their outputs, especially in critical domains like healthcare and finance. • Challenges and Considerations: While the potential of multimodal LLMs is vast, challenges such as the need for extensive and diverse datasets for training, ethical concerns regarding sensitive data handling, and high computational requirements remain significant considerations in the development and deployment of these models.

## Slide 24

2. Multimodal LLM Architectures and Applications

## Slide 25

Large Multimodal Models
Towards Building and Surpassing Multimodal GPT-4
https://datarelease.blob.core.windows.net/tutorial/vision_foundati
on_models_2023/slides/Chunyuan_cvpr2023_tutorial_Imm.pdf
JUNE 18-22, 2023
Microsoft
CVPR
VANCOUVER, CANADA
Large Multimodal Models
Towards Building and Surpassing Multimodal GPT-4
June 2023
Chunyuan Li
Deep Learning Team
Microsoft Research, Redmond
https://chunyuan.li

## Slide 26

Multitask Instruct with
Multimodal
Established Datasets
More Modalities
In-Context Learning
(Beyond VL)
mPlug-Owl
OpenFlamingo
Multilnstruct
ChatBridge
Otter/MIMIC-IT
InstructBLIP
M3IT
MetaVL
Multimodal GPT
X-LLM
PandaGPT
Evaluation
SpeechGPT
Video
Dense
InstructViT
Efficient
OCR
Videochat
Prediction
Adaptation
POPE: Hallucination
Video-LLaMA
VisionLLM
LLaMA-Adapter v2
LAMM
LVM-eHUB
Valley
Contextual DET
LAVIN
Applications
Adversarial Robustness,
Image
Embodied
PathAsst
Generation
Agent
PMC-VQA
EmbodiedGPT
GILL
LLaVA-Med
LLaVA
MiniGPT-4
(Liu et al. 2023)
(Zhu et al. 2023)
Seminal LMM
Multimodal GPT4
Flamingo
PaLM-E
KOSMOS-1

## Slide 27

Exploring Multimodal Large Language Models:
A Step Forward in Al
https://medium.com/@cout.shubham/exploring-multimodal-large-
language-models-a-step-forward-in-ai-626918c6a3ec
Vision Transformer (ViT)
Transformer Encoder
Class
L×
Bird
MLP
+
Ball
Head
Car
MLP
...
Norm
Transformer Encoder
Patch + Position
Multi-Head
Emhding
Attention
* Extra learnable
[class] embedding
Linear Projection of Flattened Patches
Norm
Embedded
Patches

## Slide 28

When to use and not use (M)LLMs
Non-
Use Case
Generative
Generative
Optimisation
simulation
Rules
Graphs
Families
Models
ML
Forecasting
Low
High
Low
High
Medium
LOW
Planning
Low
Low
High
Medium
Medium
High
DecisionIntelligence
Low
Medlum
High
High
High
Medium
Autonomous System
Low
Medium
High
Medium
Medium
Low
Segmentation
Medium
High
Low
Low
High
High
Recommender
Medium
High
Medium
Low
Medium
High
Perception
Medium
High
Low
Low
Low
Low
Intelligent Automation
Medium
High
Low
Low
High
Medium
Anomaly Detection
Medium
High
Low
Medium
Medium
High
Content Generation
High
Low
Low
High
Low
LOW
Chatbots
High
High
Low
Low
Medium
High

## Slide 29

The Evolution of Multimodal Model Architectures
https://arxiv.org/html/2405.17927v1
Single Modality
Any-to-Any Modality
Models
Models
J
Unified-IO-2
Type-D
4M
TEAL
Unified-IO
Type-C
CoDI
Next-GPT
CoDI-2
ModaVerse
Type-B
Transformers
ViT CLIP VL-T5 S4 Flamingo
Type-A
Jan-Mar
Apr-June
July-Sep
Oct-Dec
Jan-May
Mamba
VL-Mamba
Cobra

## Slide 30

Cross-attention
Self-attention
before
MultiModal-GPT, PaLI-X, IDEFICS, Dolphins
Flamingo, OpenFlamingo, Otter,
Type-A
(SČDF)
Cross-attention
after
VL-BART, VL-T5
Self-attention
Deep
Fusion
Custom
LLaMA-Adapter, LLaMA-Adapter-v2,
Cross-attention
CogVLM, mPLUG-Owl2, CogAgent,
layer
InternVL, MM-Interleaved, CogCoM
Type-B
(ČLDF)
Custom layer
InternLM-XComposer2,
MoE-LLaVA, LION
DeepSeek-VL, LLaVA, LLaVA-Med,
LLaVAR, LLaVA-1.5, LLaVA-Phi,
Multimodal Models
Linear/MLP
MiniGPT-v2, DetGPT, PandaGPT, GILL,
LLaVA-NeXT, FROMAGe, PaLM-E,
Shikra, GPT4Rol, ChatSpot, NExT-GPT,
Fuyu, ShareGPT4V-7B, GroundingGPT,
ModaVerse, MLLM-Tool,
ViGoR, CoDi-2
BLIP-2, MiniGPT-4, X-LLM, InstructBLIP-2,
Q-former and
EMU, Video-LLaMA, BLIVA, SALMONN, X-
Linear/MLP
InstructBLIP, BuboGPT, VILA, TinyGPT-V,
SPHINX, SPHINX-X
Type-C
(NTEF)
Perceiver
Idefics2, InternLM-XComposer,
resampler
KOSMOS-2.5, Monkey, V*, Kosmos-G
MM1, mPLUG-Owl, mPLUG-DocOwl,
EmbodiedGPT, Video-ChatGPT, Qwen-VL,
Fusion
Early
Custom layer
AnyMAL, DocPedia, mPLUG-PaperOwl,
VisLingInstruct, MobileVLM,
Osprey, EMU2, KAM-CoT,
MobileVLM-V2
Decoder (LLM)
LaVIT, TEAL, CM3Leon,
Core
VL-GPT, Unicode, SEED
Type-D
(TEF)
Encoder-Decoder
Core
Unified-IO, Unified-IO 2, 4M

## Slide 31

Multimodal LLMs: Image I/O
Hugging Face Image-to-text https://huggingface.co/models?pipeline_tag=image-to-text
Top Text-to-Image Generative AI Models https://artificialanalysis.ai/image/leaderboard/text-to-image

## Slide 32

Multimodal LLMs: Audio IO
Text-to-Audio
https://tango-web.github.io/
https://github.com/declare-lab/tango
Audio
Z1
Z2
Z,N-1
Encoder
Forward Process
VAE
Diffusion Model
ZN
Reverse Process
Audio
- ZN-1
Decoder
€
HiFi
GAN
A dog is barking and
N(0, I)
growling,
FLAN-T5
as a siren is blaring
Legend:
Inference only
Train only
Train + Inference
Frozen Params.
Trainable Params.

## Slide 33

Multimodal LLMs: Video IO
How to transform YouTube videos into Searchable Text using LLM
and Python https://danielsepulvedaestay.medium.com/how-to-transform-youtube-videos-into-searchable-
text-using-llm-and-python-6d311a3e99db
Create any Video-to-Text LLM with Claude-3 https://lightning.ai/cvetkotim/studios/create-any-video-to-text-llm-with-claude-3
Exploring Top Open Source Text-to-Video Models in Generative AI https://medium.com/spheronfdn/exploring-top-open-source-text-to-video-models-in-
generative-ai-2a4653bc32a9
Hugging Face: Text-to-video https://huggingface.co/tasks/text-to-video

## Slide 34

3. Portfolio Exercise: Multimodal In Industry Slides

## Slide 35

2. Find, Summarize & Present 3 MLLM Business Applications
• Search 3 different MLLM applications (3 different companies in 3 different industries, using 3 different types of MLLM – image, audio, video – in any direction)
• Make a slide deck with 5 slides for each of the 3 LLM applications:
1. Title + references (URLs)
2. Summary of the use case
3. Diagram for the application’s business logic
4. Your guess of what the key prompt(s) look like
5. Screenshot(s) of the application

## Slide 36

oops
NO
CONTEXT
LLM
I got this
LLM
SOME
CONTEXT
Let delete
LLM
everything
and try again
TOO MUCH
CONTEXT
