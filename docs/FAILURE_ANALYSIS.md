# Failure analysis

Experiment `0e5b95030251b2e6` used the evaluation code, data and lockfile preserved in commit `745de17`. The [original rows](runs/eval_rows.jsonl) record the actual decisions and trace IDs. The [corrected summary](runs/regraded.json) scores the same candidates with the updated answerability check. Attempt numbering in this document starts at one. The JSONL field `run` starts at zero.

## 1. Retake fee and second registration

**Agent, c01, attempt 1** · `tr-f5eb95092b12e492666df97401219595`

The agent searched for “retake fee” and retrieved the correct section. It asked about retaking an exam in a later academic year, then quoted the rule for registering again. The quote omitted the free-retake rule. All three attempts failed the topic and answerability checks. The guard withheld the drafts.

Both prompts now distinguish the two fees. The agent still confused them in the full run. The regression test checks that this mistake stays hidden from students.

## 2. Great distinction

**Baseline, c08, attempt 1** · `tr-374de72a955bc45473005aead0d00f03`

The baseline received the entire corpus. It gave the correct 16/20 threshold but dropped the 14/20 clause from the same sentence. All three attempts failed the quotation check. The agent included the complete sentence and passed all three.

The guard requires complete sentences to preserve conditions and negations. A correct paraphrase can fail this rule. The tests allow a missing final full stop and reject an incomplete sentence.

## 3. Payment location

**Agent, c22, attempt 1** · `tr-94f80e09f40854c8ed6921a9d4601b6e`

Both writers asked “What is the cost of a retake exam and where should the payment be made?” The answer explained the fees and supplied no payment location. The old grader stopped after matching the fee. It accepted all six attempts.

The updated grader checks each recognised question type. A regression test covers this draft and a valid question about where and when to unregister. Regrading rejected all six original answers for c22. The six [follow-up attempts](runs/c22_followup.jsonl) used the corrected guard. Both writers generated the same incomplete draft three times. The guard withheld all six and every trace was checked. This targeted repeat is separate from the 132 original attempts.

## 4. Invalid JSON

**Baseline, c18, attempt 1** · `tr-8178a6b08642b6e5765f3cd7943ef6d9`

The model span shows unescaped double quotation marks around “binding condition” inside the JSON answer string. The parser rejected all three attempts. The application withheld the replies. The agent correctly escaped the quotation marks in all three attempts.

## Additional regression

**Agent, c17, attempt 1** · `tr-d455afb1f37f062a40f79afaf44f48d4`

The previous guard blocked a hypothetical 9/20 mark because the rule gives the 10/20 threshold. The updated guard accepts a mark from 0/20 to 20/20 when the source uses that scale. The agent searched for “tolerance”, quoted the 10/20 rule and passed all three attempts. The regression test covers both “9/20” and “9 out of 20”.
