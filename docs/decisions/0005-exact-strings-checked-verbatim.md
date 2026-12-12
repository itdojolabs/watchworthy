# 0005: Exact strings are checked verbatim by code; anything else is dropped

## Choice

- Every exact string in a digest occurs character for character in the cut captions. Plain code checks this, not a model.
- A candidate that does not occur verbatim is **dropped** from the digest. It is not shown as "close" or flagged.
- An exact string's timestamp is the start of the caption cue it was found in, read from the captions.
- Screen-only text (shown in the video, never said) is not in this version. See "What was only on the screen" in the backlog.

## Rejected

- **Trusting the model's copy.** A model can change one character just as a person can, and one wrong character cost 20 minutes the last time.
- **Showing near-misses flagged as "not found".** A wrong flag sitting in the digest gets copied anyway, so dropping it is safer.
- **Fuzzy matching.** It would accept exactly the one-character error this check exists to catch.

## Limit

Auto-captions mishear. A string can match the captions exactly and still be wrong, because the captions themselves are wrong. The check proves that a string is in the captions, not that the captions are right.

## Why it is hard to undo

Readers will learn to copy exact strings without looking twice. That trust is only safe while the check holds, and loosening it later would break that trust without anyone noticing.
