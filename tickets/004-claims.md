---
status: todo
paths:
  - src/watchworthy/locate.py
  - tests/test_locate_claims.py
---

# 004: Claims located by verbatim quote

Uses `Cue`, `parse_vtt` and `format_timestamp` from `src/watchworthy/captions.py` (001), `load_sponsorblock` and `cut` from `src/watchworthy/sponsorblock.py` (002), and `src/watchworthy/locate.py` (003, which this ticket adds to).

Interface later tickets rely on, added to `src/watchworthy/locate.py`:

- `LABELS = ("Opinion", "Anecdote", "Promotional", "Unverified")`
- `Claim(label: str, quote: str, start: float)`: a frozen dataclass.
- `find_quote(quote: str, cues: list[Cue]) -> float | None`: searches the cue texts joined with one space, and returns the start of the cue in which the quote begins, or `None`.
- `find_claims(claims: list[dict], cues: list[Cue]) -> list[Claim]`: each input dict has `label` and `quote`. Returns the kept claims in timestamp order.

## Acceptance criteria

- [ ] (spec 17) A claim is kept only if its `label` is one of `Opinion`, `Anecdote`, `Promotional`, `Unverified` and its `quote` occurs verbatim in the cut captions. The quote may run across cues; cues are joined with one space. Any other label (for example `Verified`) or a quote that is not found drops the claim.
- [ ] (spec 18) A claim's timestamp is the start of the cue in which its quote begins.
- [ ] On the cut captions of i-tested-every-ai-coding-agent, `{"label": "Opinion", "quote": "Quill scores 20 points higher on every benchmark"}` is kept, with a start that formats as `16:02`. The same quote labelled `Verified` is dropped.
- [ ] On the cut captions of i-tested-every-ai-coding-agent, the planted claim at `t` 415 (inside the sponsor segment, 362–610 s) is dropped.
- [ ] `uv run pytest` passes.
