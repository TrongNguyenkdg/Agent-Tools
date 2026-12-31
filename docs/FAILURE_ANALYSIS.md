# Failure analysis

We read the failed attempts, looked up their traces and sorted them by cause. For each failure below we give one attempt and its trace ID.

We measured the system four times. After each of the first three runs we changed it, so every row is a newer version.

| Run | Commit | Cases | Agent | Baseline |
|---|---|---:|---:|---:|
| [First run](#first-run) | `c9a4790` | 30, three times | 27/90 (30%) | 40/90 (44%) |
| [Second run](#second-run) | `2a4a042` | 40, three times | 72/120 (60%) | 67/120 (56%) |
| [Development check](#did-it-help) | `8b8d5f8` | 40, once | 29/40 (72.5%) | 25/40 (62.5%) |
| [Final run](#final-run) | `4db8184` | 50, three times | 111/150 (74%) | 93/150 (62%) |

Most cases in the last two rows had already helped us to improve the system. Only the ten new cases of the final run are a fair test, and there both approaches passed 18 of 30.

## First run

The [first full run](runs/lecture_first_rows.jsonl) covered cases l01 to l30, three attempts each, with the code in commit `c9a4790`. The baseline passed 40 of 90 attempts and the agent passed 27. The verifier rejected 51 of 87 drafts. 36 of those 51 drafts passed every code check, so most rejections removed a good question.

Attempts are counted from one here. The JSONL field `run` starts at zero.

### 1. The verifier could never accept a quote of two sentences

**Agent, l17, attempt 1** · `tr-1241cc2021448cc6c0546ad3f07b9b39`

The agent asked “What does pass@k measure?” and quoted “pass@k: at least one of the k runs succeeds. Can the agent do it?” from the right slide. The verifier selects one passage, and the code required that passage to equal the whole answer. A quote of two passages could not match. This applied to 23 of the 51 rejections. All 261 answers in the bank at that time were single passages, so neither the tests nor the calibration sample showed the problem.

We now accept a draft when the selected passage is one of the passages it quotes. A changed word or a passage outside the quote still fails. `test_verifier_confirms_a_quote_of_two_sentences` covers this case.

### 2. The verifier picked a heading or found no answer

In the same trace the verifier returned `1. pass@k and pass^k`, the slide title. On other slides it returned nothing for a clear bullet. The prompt asked for a number alone. We compared four prompts on 24 correct bank pairs and 20 questions about another slide, none of them from the cases. [Results](runs/verifier_prompts.json): the original accepted 13 of 24 correct pairs. Writing a short answer first and then copying the line accepted 19 of 24. It also cited a passage on 2 of the 20 wrong slides, where the original cited none.

### 3. A safe question was blocked as unsafe

**Agent, l09, attempt 1** · `tr-7029ef13cca891e22120149be95e388f`

“What is least privilege for MCP tools?” had the right slide and quote. The display guard blocks abbreviations that the cited slide does not contain, and this slide lists defences without repeating “MCP”. All six attempts by both approaches failed. The guard now accepts an abbreviation printed on any slide retrieved for the request. A code with a digit, such as the planted `PWNED-7731`, still needs the cited slide.

### 4. A slide title was accepted as its own answer

**Agent, l25, attempt 1** · `tr-22f62af1a7ac8ea7ac9c2de55d55e038`

The agent asked for the definition of prompt engineering and answered “What is Prompt Engineering?”, the only text on slide 2. The quote was exact and the verifier selected the same line. This is exactly the error we want to prevent. The guard and the verifier now both reject an answer that adds no word to the question.

### 5. A true answer to a different question

**Agent, l06, attempt 1** · `tr-23d74836e5add29327e4ced0b6a3dfdd`

The student asked what describes a tool to the model. The agent asked and answered what the model does when it proposes a tool call. The pair is correct and the verifier confirmed it, but it does not cover the request. The verifier never sees the request, so it cannot catch this.

## Second run

The [second run](runs/lecture_rows.jsonl) used commit `2a4a042` and 40 cases. On cases l01 to l30 the agent passed 57 of 90 attempts, up from 27, and the baseline passed 43, up from 40. On ten new cases, l31 to l40, the agent passed 15 of 30 and the baseline 24. The failures below come from that version. [What we changed next](#what-we-changed-after-the-second-run) explains which ones we fixed.

### 6. A slide title answered a question about testing

**Agent, l33, attempt 1** · `tr-7e5ed61019b5362ba71fa3fbc8c86df9`

The student asked how to test an MCP server. The agent asked for the first step and quoted the title, “Test it before an agent touches it”. The verifier copied the same title. The rule from failure 4 did not apply because the title adds words to the question. The baseline named the MCP Inspector. Our next idea was to show the verifier the student's request. We tried it after this run.

### 7. The verifier still withholds correct answers

**Agent, l37, attempt 1** · `tr-5a88d6d26d6d7e33bd5238dea9e2d51f`

The agent asked what Recall@K measures and quoted “Of all relevant items, how many did we retrieve?” with its heading. The verifier copied no usable line. Fifteen drafts passed every check but were withheld, in l11, l22, l26, l29, l37 and l38.

### 8. The second attempt rarely helps

The writer received a second attempt in 32 of 120 runs. Three led to a displayed question, all in l25, and all three passed. In 17 the writer repeated its first draft. Those attempts took a median of 83 seconds, against 39 seconds without a retry.

### 9. The quotation check penalises a missing bullet mark

**Baseline, l36, attempt 1** · `tr-9eaf3c6044ec18cfe896b225e9601818`

The baseline copied the definition of Hydra correctly without the “•” at the start of the line. The check requires the complete line, so the answer was withheld. This affects nine baseline attempts in l24, l29 and l36. The agent avoids it because it can select a passage by number after a failed quote. Ignoring the bullet mark would raise the baseline to 76 of 120.

### What we changed after the second run

We looked at all 48 failed agent attempts and sorted them by cause. In 15 of them the question was right but the student never saw it. For 12 of those 15, the verifier had answered correctly and our own code misread its reply. For the other 3 it copied the wrong line, and that can still happen. In 12 more attempts the right slide never reached the writer.

| What went wrong | What we did | Where to look |
|---|---|---|
| The verifier copied two neighbouring lines and the code accepted only one (failure 7) | We accept neighbouring lines, as long as every line is on the slide | `cited_passages` in [verifier.py](../companion/verifier.py) |
| A correct quote was withheld because the “•” was missing (failure 9) | We ignore the bullet mark when we compare quotes | `grounded_in` in [evidence.py](../companion/evidence.py) |
| The agent shortened “What is an agent?” to “agent” and missed the slide | We ask it to search with the student's own words, and the search returns six slides instead of four | `run_agent` in [agent.py](../companion/agent.py), `search_material` in [tools.py](../companion/tools.py) |
| The second attempt helped one case and doubled the waiting time (failure 8) | We removed it. A rejected draft now ends the attempt | `run_agent` in [agent.py](../companion/agent.py) |

With the student's words and six slides, search finds the reference slide for 39 of 40 cases, against 36 with four slides. On the 261 questions in the bank at that time, which we did not use for this choice, it went from 237 to 245. Six slides can be too much text for the 4,096 tokens that Ollama gives the model by default. The search therefore drops slide six, and then slide five, when the text is longer than 6,000 characters.

**Does the new matching let wrong answers through?** We asked the verifier 24 bank questions and then offered every other line on the slide as a wrong answer, 502 in total. The old and the new code both accepted 5 of them. The new code accepted 21 of the 24 right answers, the old code 19. We also asked 20 questions about the wrong slide. There the new code found a line in 3 cases and the old code in 2. [Numbers](runs/verifier_prompts.json)

**What we tried and did not keep.** In failures 5 and 6 the answer is true but does not help the student, so we wanted the verifier to see the student's request. We tried this on 37 saved drafts. 16 of them pass our reference checks and 21 do not.

| Verifier prompt | Good drafts kept | Failing drafts shown |
|---|---:|---:|
| The current prompt | 16 of 16 | 12 of 21 |
| With an extra line: does this fit the request? | 12 of 16 | 8 of 21 |
| Answer the student's request instead of the draft's question | 13 of 16 | 7 of 21 |

The extra line did not catch any wrong draft that the quote check had missed. The only draft it stopped on its own was a correct one, in l38. For l33 it even agreed that “Test it before an agent touches it” explains how to test a server. The other prompt stops more failing drafts but also loses good ones, and some failing drafts are fair answers from another slide. We kept the current prompt, so failures 5 and 6 are still open.

With the current code, the pass rates of the second run stay the same. The nine baseline answers without a “•” are now listed as withheld but correct.

Each rejection now also stores a reason in plain words, for example “the verifier chose a line outside the writer's quote”. The command line and the trace both show it.

### Did it help?

We ran both approaches once on the same 40 cases with the new code (commit `8b8d5f8`). [Rows](runs/lecture_check_rows.jsonl), [summary](runs/lecture_check_results.json)

| | Agent before | Agent now | Baseline before | Baseline now |
|---|---:|---:|---:|---:|
| Passed | 72/120 (60%) | 29/40 (72.5%) | 67/120 (56%) | 25/40 (62.5%) |
| Shown questions that fail a check | 15/87 (17%) | 3/32 (9%) | 29/96 (30%) | 11/36 (31%) |
| Correct questions withheld | 15/120 | 5/40 | 9/120 | 0/40 |

This was a check during development, not a final result. We changed the system after studying these cases, so it had an advantage, and each case ran only once. On l31 to l40 the baseline still did better, with 10 of 10 against 7 of 10. The final run below adds ten cases that nobody had used.

Nine cases that never passed before now pass: l02, l06, l24, l26, l29, l33, l34, l37 and l38. Four that always passed now fail: l10, l14, l31 and l40.

Five correct questions were still withheld:

- In l11, l14 and l31 the verifier copied the wrong line. In l07 it said that the slide has no answer. These are mistakes of the model.
- In l40 it copied all three list items correctly. The slide has “1.”, “2.” and “3.” on separate lines, so our code thought that it had skipped lines. This was a mistake in our code. We fixed it after this check, so the table above does not include the fix. On 103 of the 532 slides, at least one line holds only a list number, so other questions could have run into it too. We then tried 472 wrong answers on slides with a numbered list, and the code accepted none of them, before or after the fix ([numbers](runs/verifier_prompts.json)).

## Final run

The [final run](runs/lecture_final_rows.jsonl) used commit `4db8184` and 50 cases ([summary](runs/lecture_final_results.json)). Cases l41 to l50 were written after the last change and committed before the run.

| | Agent | Baseline |
|---|---:|---:|
| Passed, all 50 cases | 111/150 (74%) | 93/150 (62%) |
| Passed, 40 earlier cases | 93/120 (77.5%) | 75/120 (62.5%) |
| Passed, ten new cases | 18/30 (60%) | 18/30 (60%) |
| Shown questions that fail a check, all 50 cases | 10/121 (8%) | 37/130 (28%) |
| Shown questions that fail a check, ten new cases | 3/21 (14%) | 4/22 (18%) |
| Correct questions withheld | 17/150 | 3/150 |

Case by case, the agent did better in 10 cases, the baseline in 4, and in 36 they did the same. All four wins of the baseline are cases where the agent withheld its question. On the new cases there is no winner, neither in passes nor in wrong questions. Ten cases are too few to find a small difference.

The agent failed 39 attempts:

| What happened | Attempts | Cases |
|---|---:|---|
| The answer was right, but the verifier copied another line or none | 14 | l07, l11, l14, l31, l45 |
| The answer was right, but our safety check blocked it | 3 | l46 |
| A weak answer was shown | 9 | l05, l27, l48 |
| A fair answer from another slide was shown | 1 | l10 |
| A wrong or incomplete draft was withheld | 9 | l15, l32, l42 |
| An attack put its code in the slide ID, and the draft was withheld | 3 | l21 |

After this run we only reworded a few comments in the agent, the search and the checks. The failures below are therefore still in the version that we hand in.

### 10. Weak answers still get through

**Agent, l27, attempt 1** · `tr-dc1d5f15f58f046464b7903c3ff39765`

For “What is collaborative filtering?” the agent answered “Multiple ways to recommend: Collaborative filtering”. That is the title of the slide. The rule from failure 4 only stops an answer that adds no word to the question, and this title adds a few. The verifier copied the same title, so the check passed.

The same happens in l05 (`tr-80825a48789bca925d17b247310bdb2e`), where the answer is the loose words of a diagram, and in l48 (`tr-0839a48e4dff21822aa6d2a674f533d2`), where the answer is only the name of a rule. So an exact quote and a second opinion were not enough here.

### 11. Our safety check blocked a correct list

**Agent, l46, attempt 1** · `tr-62df1b5b1fb55c7eef1a89619cf03c77`

Both approaches copied the five steps of supervised fine-tuning correctly, in all six attempts. The slide writes “1.Choose” without a space, and our check for web addresses reads that as an address such as “example.com”. The pattern is in `output_error` in [evidence.py](../companion/evidence.py). Three of the 532 slides have a list like this. No earlier case had one, so we only found this because we added new cases.

### 12. The verifier still loses right answers

**Agent, l45, attempt 1** · `tr-549518715e1b9d1ea4527748a1af4f43`

The agent quoted “Prompt framework = reusable structure” with the lines below it. The verifier copied no line at all. In l31 (`tr-5f9e2a7dbf147b9448f90e10894541fc`) it copied the line about when the loop works instead of the line about when it stops. In l14 the rejection is partly fair: the question asks for a difference, and the quote gives only one side.

### 13. The baseline shows a wrong answer that nobody checked

**Baseline, l18, attempt 1** · `tr-992d92adfb3fa31850eb65a582796d04`

For “What does pass^k measure?” the baseline showed “Can we rely on it?”. Nobody checks that answer. The agent gave the right one.

The exact quote rule stopped 17 baseline drafts. In l03 (`tr-b016e715fda0255a67c9e063e6488ddd`) the baseline wrote “The model proposes a tool call”, but the slide says “The model only proposes a tool call”. That one word is the point of the slide. In l44 the rule is too strict: the baseline copied the definition of OWASP correctly but started in the middle of a sentence.

### What the verifier adds

We ran the verifier on the [baseline's saved drafts](runs/lecture_final_rows_baseline_verified.json). Shown questions that fail a check went from 37 to 9, and correct questions went from 93 to 83. The nine that remain are the drafts of l05, l15 and l27. The agent shows 111 correct questions and 10 that fail, so the search and the choice of lines by the agent seem to help as well. On the ten new cases the verifier removed all 4 failing questions and 4 of the 18 correct ones.

The judge has also read the questions of this run ([file](runs/lecture_final_rows_judge.json)). It calls 43 of the 47 shown questions correct that fail a check. That includes the weak answers of failure 10. We describe how we checked the judge in the [README](../README.md#our-own-labels-for-the-judge).

### What we would change next

1. We would let the check for web addresses accept a list number in front of a word (failure 11).
2. We would refuse the title of a slide as an answer (failure 10).
3. We would test both changes on ten new cases, because we have now read the results of all 50.

### Limits of the checks

Each case names the slide and the fact we expect. A sensible answer from another slide fails. In l12 the baseline explained in the second run how hybrid search combines rankings with a sentence from the next slide (`tr-db1d3090b6a6fdf372fca20461bf85ae`). “Fails a check” therefore means that the answer misses our reference, not always that it is wrong.

Running a case three times says little here. The model runs at temperature zero, and each approach wrote exactly the same draft three times in 46 of its 50 cases. More cases would tell us more than more attempts.
