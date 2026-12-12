# 0001: The output is a digest, never a summary

## Choice

For each video watchworthy produces a digest, made of separate parts rather than one block of prose:

1. a TL;DR: two or three sentences on what the video covers, stating no claim;
2. the chaff ratio: one number, the share of the runtime that is sponsor reads, intros and filler;
3. a verdict;
4. the exact strings, verbatim, each with its timestamp;
5. the claims, each labelled with what backs it.

Apart from the TL;DR, there is no free prose.

## Rejected

- **A prose summary**, as YouTube's summary or a chatbot reading the transcript gives you. Its tidiness is the problem: it rounds an exact flag off to "a setting that protects your tests" and states the creator's opinion in the same voice as the demo.
- **A digest with no TL;DR at all.** Rejected because a short orientation at the top is useful. It is safe only as long as it states no claim, so claims stay where their labels are.

## Why it is hard to undo

Everything downstream reads this shape: tests against `corpus/planted.json`, and any later reader, such as the backlog's phone and playlist requests.
