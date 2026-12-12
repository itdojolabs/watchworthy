---
status: todo
paths:
  - src/watchworthy/digest.py
  - tests/test_digest.py
---

# 005: Building the digest: TL;DR, verdict, reason line

Uses `Cue` and `format_timestamp` from `src/watchworthy/captions.py` (001), and `find_exact_strings`, `find_quote`, `find_claims`, `Claim` and `LABELS` from `src/watchworthy/locate.py` (003, 004).

Interface later tickets rely on, in `src/watchworthy/digest.py`:

- `Digest`: a dataclass with `name: str`, `tldr: str | None` (None means unavailable), `chaff_ratio: int | None` (None means unknown), `verdict: str` (`Watch`, `Skip` or `Jump to`), `jump_to: list[float]`, `exact_strings: list[tuple[str, float]]`, `claims: list[Claim]`.
- `build_digest(name, response: dict, cut_cues: list[Cue], chaff_ratio: int | None) -> Digest`. `response` is the structured output, already validated: keys `tldr`, `exact_strings`, `claims` (dicts with `label` and `quote`), `verdict`, `jump_to` (quotes).
- `reason_line(d: Digest) -> str`

Tests build `response` dicts and small `Cue` lists by hand.

## Acceptance criteria

- [ ] (spec 21) The TL;DR is kept as the model gave it unless it contains an accepted claim's quote, in which case it is unavailable (`None`). The rest of the digest is unaffected.
- [ ] (spec 22) The verdict is exactly one of `Watch`, `Skip`, or `Jump to` with one or more timestamps.
- [ ] (spec 23) The timestamps after `Jump to` come from the `jump_to` quotes, located as claims are (`find_quote`). Quotes that are not found are dropped. If none is found, the verdict becomes `Watch`.
- [ ] (spec 25) The reason line has exactly this form, with counts from the digest itself: `Reason: 11 exact strings; claims: 8 Opinion, 4 Anecdote, 1 Promotional, 8 Unverified; chaff ratio 14%`. With an unknown chaff ratio it ends `chaff ratio unknown`.
- [ ] `uv run pytest` passes.
