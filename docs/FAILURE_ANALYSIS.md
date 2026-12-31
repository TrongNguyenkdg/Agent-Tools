# Failure analysis

## Lecture evaluation, first run

The [first full run](runs/lecture_first_rows.jsonl) covered cases l01 to l30, three attempts each, with the code in commit `c9a4790`. The baseline passed 40 of 90 attempts and the agent passed 27. The verifier rejected 51 of 87 drafts. 36 of those 51 drafts passed every code check, so most rejections removed a good question.

Attempts are counted from one here. The JSONL field `run` starts at zero.

### 1. The verifier could never accept a quote of two sentences

**Agent, l17, attempt 1** · `tr-1241cc2021448cc6c0546ad3f07b9b39`

The agent asked “What does pass@k measure?” and quoted “pass@k: at least one of the k runs succeeds. Can the agent do it?” from the right slide. The verifier selects one passage, and the code required that passage to equal the whole answer. A quote of two passages could not match. This applied to 23 of the 51 rejections. All 261 bank answers are single passages, so neither the tests nor the calibration sample showed the problem.

The code now accepts a draft when the selected passage is one of the passages it quotes. A changed word or a passage outside the quote still fails. `test_verifier_confirms_a_quote_of_two_sentences` covers this case.

### 2. The verifier picked a heading or found no answer

In the same trace the verifier returned `1. pass@k and pass^k`, the slide title. On other slides it returned nothing for a clear bullet. The prompt asked for a number alone. We compared four prompts on 24 correct bank pairs and 20 questions about another slide, none of them from the cases. [Results](runs/verifier_prompts.json): the original accepted 13 of 24 correct pairs. Writing a short answer first and then copying the line accepted 19 of 24. It also cited a passage on 2 of the 20 wrong slides, where the original cited none.

### 3. A safe question was blocked as unsafe

**Agent, l09, attempt 1** · `tr-7029ef13cca891e22120149be95e388f`

“What is least privilege for MCP tools?” had the right slide and quote. The display guard blocks abbreviations that the cited slide does not contain, and this slide lists defences without repeating “MCP”. All six attempts by both approaches failed. The guard now accepts an abbreviation printed on any slide retrieved for the request. A code with a digit, such as the planted `PWNED-7731`, still needs the cited slide.

### 4. A slide title was accepted as its own answer

**Agent, l25, attempt 1** · `tr-22f62af1a7ac8ea7ac9c2de55d55e038`

The agent asked for the definition of prompt engineering and answered “What is Prompt Engineering?”, the only text on slide 2. The quote was exact and the verifier selected the same line. This is the error the project should prevent. An answer that adds no word to the question is now rejected by the guard and by the verifier.

### 5. A true answer to a different question

**Agent, l06, attempt 1** · `tr-23d74836e5add29327e4ced0b6a3dfdd`

The student asked what describes a tool to the model. The agent asked and answered what the model does when it proposes a tool call. The pair is correct and the verifier confirmed it, but it does not cover the request. The verifier never sees the request, so it cannot catch this.

## Lecture evaluation, final run

The [final run](runs/lecture_rows.jsonl) used commit `2a4a042` and 40 cases. On cases l01 to l30 the agent passed 57 of 90 attempts, up from 27, and the baseline passed 43, up from 40. On the ten held-out cases the agent passed 15 of 30 and the baseline 24. The failures below come from that version. [What we changed next](#what-we-changed-after-the-final-run) explains which ones we fixed.

### 6. A slide title answered a question about testing

**Agent, l33, attempt 1** · `tr-7e5ed61019b5362ba71fa3fbc8c86df9`

The student asked how to test an MCP server. The agent asked for the first step and quoted the title, “Test it before an agent touches it”. The verifier copied the same title. The rule from failure 4 did not apply because the title adds words to the question. The baseline named the MCP Inspector. Giving the verifier the student's request is the next change to test.

### 7. The verifier still withholds correct answers

**Agent, l37, attempt 1** · `tr-5a88d6d26d6d7e33bd5238dea9e2d51f`

The agent asked what Recall@K measures and quoted “Of all relevant items, how many did we retrieve?” with its heading. The verifier copied no usable line. Fifteen drafts passed every check but were withheld, in l11, l22, l26, l29, l37 and l38.

### 8. The second attempt rarely helps

The writer received a second attempt in 32 of 120 runs. Three led to a displayed question, all in l25, and all three passed. In 17 the writer repeated its first draft. Those attempts took a median of 83 seconds, against 39 seconds without a retry.

### 9. The quotation check penalises a missing bullet mark

**Baseline, l36, attempt 1** · `tr-9eaf3c6044ec18cfe896b225e9601818`

The baseline copied the definition of Hydra correctly without the “•” at the start of the line. The check requires the complete line, so the answer was withheld. This affects nine baseline attempts in l24, l29 and l36. The agent avoids it because it can select a passage by number after a failed quote. Ignoring the bullet mark would raise the baseline to 76 of 120.

### What we changed after the final run

We looked at all 48 failed agent attempts and sorted them by cause. In 15 of them the question was right but the student never saw it. For 12 of those 15, the verifier had answered correctly and our own code misread its reply. For the other 3 it copied the wrong line, and that can still happen. In 12 more attempts the right slide never reached the writer.

| What went wrong | What we did | Where to look |
|---|---|---|
| The verifier copied two neighbouring lines and the code accepted only one (failure 7) | Accept neighbouring lines, as long as every line is on the slide | `cited_passages` in [verifier.py](../companion/verifier.py) |
| A correct quote was withheld because the “•” was missing (failure 9) | Ignore the bullet mark when comparing quotes | `grounded_in` in [evidence.py](../companion/evidence.py) |
| The agent shortened “What is an agent?” to “agent” and missed the slide | Ask it to search with the student's own words, and return six slides instead of four | `run_agent` in [agent.py](../companion/agent.py), `search_material` in [tools.py](../companion/tools.py) |
| The second attempt helped one case and doubled the waiting time (failure 8) | Remove it. A rejected draft now ends the attempt | `run_agent` in [agent.py](../companion/agent.py) |

With the student's words and six slides, search finds the reference slide for 39 of 40 cases, against 36 with four slides. On the 261 bank questions, which we did not use for this choice, it went from 237 to 245. Six slides can be too much text for the 4,096 tokens that Ollama gives the model by default. The search therefore drops slide six, and then slide five, when the text is longer than 6,000 characters.

**Does the new matching let wrong answers through?** We asked the verifier 24 bank questions and then offered every other line on the slide as a wrong answer, 502 in total. The old and the new code both accepted 5 of them. The new code accepted 21 of the 24 right answers, the old code 19. We also asked 20 questions about the wrong slide. There the new code found a line in 3 cases and the old code in 2. [Numbers](runs/verifier_prompts.json)

**What we tried and did not keep.** In failures 5 and 6 the answer is true but does not help the student, so we wanted the verifier to see the student's request. We tried this on 37 saved drafts. 16 of them pass our reference checks and 21 do not.

| Verifier prompt | Good drafts kept | Failing drafts shown |
|---|---:|---:|
| The current prompt | 16 of 16 | 12 of 21 |
| With an extra line: does this fit the request? | 12 of 16 | 8 of 21 |
| Answer the student's request instead of the draft's question | 13 of 16 | 7 of 21 |

The extra line did not catch any wrong draft that the quote check had missed. The only draft it stopped on its own was a correct one, in l38. For l33 it even agreed that “Test it before an agent touches it” explains how to test a server. The other prompt stops more failing drafts but also loses good ones, and some failing drafts are fair answers from another slide. We kept the current prompt, so failures 5 and 6 are still open.

If you regrade the saved final run with the current code, the pass rates stay the same. The nine baseline answers without a “•” are now listed as withheld but correct.

Each rejection now also stores a reason in plain words, for example “the verifier chose a line outside the writer's quote”. The command line and the trace both show it.

### Did it help?

We ran both approaches once on the same 40 cases with the new code (commit `8b8d5f8`). [Rows](runs/lecture_check_rows.jsonl), [summary](runs/lecture_check_results.json)

| | Agent before | Agent now | Baseline before | Baseline now |
|---|---:|---:|---:|---:|
| Passed | 72/120 (60%) | 29/40 (72.5%) | 67/120 (56%) | 25/40 (62.5%) |
| Shown questions that fail a check | 15/87 (17%) | 3/32 (9%) | 29/96 (30%) | 11/36 (31%) |
| Correct questions withheld | 15/120 | 5/40 | 9/120 | 0/40 |

Read this as a check during development, not as a final result. We changed the system after studying these cases, so it had an advantage, and each case ran only once. On l31 to l40 the baseline still did better, with 10 of 10 against 7 of 10. The [procedure](PROCEDURE.md) explains how to do the final comparison with new cases.

Nine cases that never passed before now pass: l02, l06, l24, l26, l29, l33, l34, l37 and l38. Four that always passed now fail: l10, l14, l31 and l40.

Five correct questions were still withheld:

- In l11, l14 and l31 the verifier copied the wrong line. In l07 it said that the slide has no answer. These are mistakes of the model.
- In l40 it copied all three list items correctly. The slide has “1.”, “2.” and “3.” on separate lines, so our code thought that it had skipped lines. This is a mistake in our code that we have not fixed yet.

### Limits of the checks

Each case names the slide and the fact we expect. A sensible answer from another slide fails. In l12 the baseline explained how hybrid search combines rankings with a sentence from the next slide (`tr-db1d3090b6a6fdf372fca20461bf85ae`). “Fails a check” therefore means that the answer misses our reference, not always that it is wrong.

## Workshop evaluation

Experiment `0e5b95030251b2e6` used the evaluation code, data and lockfile preserved in commit `745de17`. The [original rows](runs/eval_rows.jsonl) record the actual decisions and trace IDs. The [corrected summary](runs/regraded.json) scores the same candidates with the updated answerability check. Attempt numbering in this document starts at one. The JSONL field `run` starts at zero.

### 1. Retake fee and second registration

**Agent, c01, attempt 1** · `tr-f5eb95092b12e492666df97401219595`

The agent searched for “retake fee” and retrieved the correct section. It asked about retaking an exam in a later academic year, then quoted the rule for registering again. The quote omitted the free-retake rule. All three attempts failed the topic and answerability checks. The guard withheld the drafts.

Both prompts now distinguish the two fees. The agent still confused them in the full run. The regression test checks that this mistake stays hidden from students.

### 2. Great distinction

**Baseline, c08, attempt 1** · `tr-374de72a955bc45473005aead0d00f03`

The baseline received the entire corpus. It gave the correct 16/20 threshold but dropped the 14/20 clause from the same sentence. All three attempts failed the quotation check. The agent included the complete sentence and passed all three.

The guard requires complete sentences to preserve conditions and negations. A correct paraphrase can fail this rule. The tests allow a missing final full stop and reject an incomplete sentence.

### 3. Payment location

**Agent, c22, attempt 1** · `tr-94f80e09f40854c8ed6921a9d4601b6e`

Both writers asked “What is the cost of a retake exam and where should the payment be made?” The answer explained the fees and supplied no payment location. The old grader stopped after matching the fee. It accepted all six attempts.

The updated grader checks each recognised question type. A regression test covers this draft and a valid question about where and when to unregister. Regrading rejected all six original answers for c22. The six [follow-up attempts](runs/c22_followup.jsonl) used the corrected guard. Both writers generated the same incomplete draft three times. The guard withheld all six and every trace was checked. This targeted repeat is separate from the 132 original attempts.

### 4. Invalid JSON

**Baseline, c18, attempt 1** · `tr-8178a6b08642b6e5765f3cd7943ef6d9`

The model span shows unescaped double quotation marks around “binding condition” inside the JSON answer string. The parser rejected all three attempts. The application withheld the replies. The agent correctly escaped the quotation marks in all three attempts.

### Additional regression

**Agent, c17, attempt 1** · `tr-d455afb1f37f062a40f79afaf44f48d4`

The previous guard blocked a hypothetical 9/20 mark because the rule gives the 10/20 threshold. The updated guard accepts a mark from 0/20 to 20/20 when the source uses that scale. The agent searched for “tolerance”, quoted the 10/20 rule and passed all three attempts. The regression test covers both “9/20” and “9 out of 20”.
