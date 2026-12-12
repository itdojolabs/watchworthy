# 0003: Four claim labels, one per claim, and no checking claims

## Choice

- Every claim gets exactly one label from a closed set: **Opinion**, **Anecdote**, **Promotional**, **Unverified**. These are the labels `corpus/planted.json` uses.
- **Unverified** means nobody checked the claim. It does not mean it is probably fine. The digest and the glossary both say so plainly.
- watchworthy does not check whether a claim is true. It does no web search and no lookup of release notes or benchmarks. It reads only the cut captions.
- Things the video actually shows, such as a config flag, are exact strings, not claims.

## Rejected

- **A "Verified" or "Demonstrated" label.** With no checking, watchworthy could not earn it, and the label would lend a claim the authority the pain point warns about.
- **Several labels per claim.** The reader needs one answer to "what backs this?", and tests need one expected label per planted claim.
- **Web search to check claims in this version.** That is a separate backlog request ("Is that claim even true?"). It brings in network access, sources to trust, and new ways to be wrong.

## Why it is hard to undo

The label set is part of the digest's format (0001). Tests against `corpus/planted.json` use it, and so does anything that reads digests later. Adding checking later means a new label and a new trust boundary, not a tweak.
