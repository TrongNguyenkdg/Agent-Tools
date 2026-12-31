# Sources and reused code

The companion only answers from the course slides. We used the sources below to check the slides and our design. We looked them up in December 2026.

## Reused code

We built on the three course workshops: the agent loop and the model settings (1), the MCP server, client and hybrid search (2), and the evaluation and tracing (3).

## Slides that differ from their source

We left the slide text as it is, because our code compares every answer with it.

| Slide | What the slide says | What the source says |
|---|---|---|
| [LLMs 1, slide 25](../data/lectures/llms-1.md#slide-25) | A lawyer used made-up cases from ChatGPT in June 2003 | It was 2023 ([Mata v. Avianca](https://law.justia.com/cases/federal/district-courts/new-york/nysdce/1:2022cv01461/575368/54)) |
| [Agents week 2, slide 8](../data/lectures/agents-week-2.md#slide-8) | MCP clients offer sampling and roots | Both are deprecated since the [MCP version of 28 July 2026](https://modelcontextprotocol.io/specification/2026-07-28/changelog.md). Our server uses neither. |
| [LLMs 5, slide 15](../data/lectures/llms-5.md#slide-15) | LLaVA was trained on about 158K image conversations | 158K examples in total, of which about 58K are conversations ([LLaVA paper](https://arxiv.org/abs/2304.08485)) |

We also compared four slides with [Lost in the middle](https://arxiv.org/abs/2307.03172), [Anthropic on contextual retrieval](https://www.anthropic.com/engineering/contextual-retrieval) and [the HyDE paper](https://arxiv.org/abs/2212.10496). They agree.

## Ideas behind our design

| Idea | Source |
|---|---|
| Combine two rankings with `1 / (60 + rank)` | [Cormack and others, 2009](https://plg.uwaterloo.ca/~gvcormac/cormacksigir09-rrf.pdf) |
| Start simple, and use an agent only when it helps | [Anthropic: Building effective agents](https://www.anthropic.com/engineering/building-effective-agents) |
| Several attempts per case, with pass@k and pass^k | [Anthropic: Evals for AI agents](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents) |
| Check an LLM judge against labels from people | [A survey on LLM as a judge](https://arxiv.org/pdf/2411.15594) |
| Give the agent no way to send data out | [Simon Willison: The lethal trifecta](https://simonwillison.net/2025/Jun/16/the-lethal-trifecta/) |
| Copy the dependency list before the code in Docker | [Docker: Optimize the build cache](https://docs.docker.com/build/cache/optimize/) |
| Bank questions about one idea, in other words than the slide, without trivia | [Haladyna and others](https://bookdown.org/stefanmosjos/manualesitems/_book/haladyna-2002.html), [UC Santa Cruz](https://people.ucsc.edu/~ktellez/mcitemguide.htm) |
