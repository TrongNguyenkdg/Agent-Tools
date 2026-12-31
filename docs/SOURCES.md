# Sources

The companion only answers from the course slides. We used the sources below to check what the slides say and to write better questions. The agent never sees them. We looked them up in December 2026.

## Where a slide and its source differ

We found three slides that differ from their source. We did not change their text, because the program compares every answer with it.

| Slide | What the slide says | What the source says |
|---|---|---|
| [LLMs 1, slide 25](../data/lectures/llms-1.md#slide-25) | A lawyer used made-up cases from ChatGPT in June 2003 | The year is 2023. The judge's order in [Mata v. Avianca](https://law.justia.com/cases/federal/district-courts/new-york/nysdce/1:2022cv01461/575368/54) is from 22 June 2023. |
| [Agents week 2, slide 8](../data/lectures/agents-week-2.md#slide-8) | MCP clients offer sampling and roots | The [MCP version of 28 July 2026](https://modelcontextprotocol.io/specification/2026-07-28/changelog.md) marks sampling, roots and logging as deprecated. Our server uses none of them. |
| [LLMs 5, slide 15](../data/lectures/llms-5.md#slide-15) | LLaVA was trained on about 158K image conversations | The [LLaVA paper](https://arxiv.org/abs/2304.08485) has 158K examples in total. About 58K of them are conversations. The others are descriptions and reasoning questions. |

The first mistake is not in the question bank. The bank does ask about roots and about the LLaVA data, with the answer from the slide.

## Ideas we use in the code

| Idea | Where we use it | Source |
|---|---|---|
| Combine two rankings with `1 / (60 + rank)` | `search` in [retrieval.py](../companion/retrieval.py) | [Cormack and others, 2009](https://plg.uwaterloo.ca/~gvcormac/cormacksigir09-rrf.pdf) |
| A simple version first, and an agent only when it helps | The [single-prompt baseline](../companion/baseline.py) | [Anthropic: Building effective agents](https://www.anthropic.com/engineering/building-effective-agents) |
| Several attempts per case, with pass@k and pass^k | [evaluate.py](../companion/evaluate.py) | [Anthropic: Evals for AI agents](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents) |
| A check of the LLM judge against labels from people | [judge.py](../companion/judge.py) and [our labels](../data/judge_labels.csv) | [A survey on LLM as a judge](https://arxiv.org/pdf/2411.15594) |
| Private data, untrusted text and a way to send data out are dangerous together | Our tools only read. See the [threat model](THREAT_MODEL.md) | [Simon Willison: The lethal trifecta](https://simonwillison.net/2025/Jun/16/the-lethal-trifecta/) |
| The dependency list is copied before the code, so Docker can reuse that layer | [Dockerfile](../Dockerfile) | [Docker: Optimize the build cache](https://docs.docker.com/build/cache/optimize/) |

The survey also advises a score that corrects for agreement by chance, such as Cohen's kappa. Our `score` command does not do that. It prints the plain agreement and counts the wrong answers that the judge approved.

## Slides we compared with the original

| Slide | Claim | Source |
|---|---|---|
| [Agents week 1, slide 37](../data/lectures/agents-week-1.md#slide-37) | Models use facts in the middle of a long text less | [Lost in the middle](https://arxiv.org/abs/2307.03172) agrees |
| [Agents week 2, slide 24](../data/lectures/agents-week-2.md#slide-24) and [LLMs 3, slide 45](../data/lectures/llms-3.md#slide-45) | Contextual retrieval cuts failed searches roughly in half | [Anthropic](https://www.anthropic.com/engineering/contextual-retrieval) measured 49% fewer, and 67% fewer with reranking |
| [Agents week 2, slide 28](../data/lectures/agents-week-2.md#slide-28) | HyDE searches with a made-up answer | [The HyDE paper](https://arxiv.org/abs/2212.10496) agrees |

## How we wrote the bank questions

We followed three rules from guides for exam questions ([Haladyna and others](https://bookdown.org/stefanmosjos/manualesitems/_book/haladyna-2002.html), [UC Santa Cruz](https://people.ucsc.edu/~ktellez/mcitemguide.htm)):

- Each question asks about one important idea.
- We skip trivia, such as the title of an exercise or a date for the project.
- The question uses other words than the slide. A copied sentence only tests whether somebody recognises it.

The answer is still an exact quote, because our code has to check it.
