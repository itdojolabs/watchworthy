---
status: todo
paths:
  - src/watchworthy/locate.py
  - tests/test_locate_strings.py
---

# 003: Exact strings checked verbatim

Uses `Cue`, `parse_vtt` and `format_timestamp` from `src/watchworthy/captions.py` (001), and `load_sponsorblock` and `cut` from `src/watchworthy/sponsorblock.py` (002).

Interface later tickets rely on, in `src/watchworthy/locate.py`:

- `find_exact_strings(candidates: list[str], cues: list[Cue]) -> list[tuple[str, float]]`: the kept strings with their cue start (seconds, unrounded), in timestamp order, each string once.

## Acceptance criteria

- [ ] (spec 13) A candidate exact string is kept only if it occurs character for character in the text of a single cue of the cut captions (that cue's lines joined with one space). Otherwise it is dropped, with nothing in its place.
- [ ] (spec 14) An exact string's timestamp is the start of the first cue it occurs in. A string that occurs more than once is listed once.
- [ ] On the cut captions of i-tested-every-ai-coding-agent, the candidates `quill run --lock-tests` and `quill run --lock-test` give exactly one result: `quill run --lock-tests`, whose start formats as `31:02`.
- [ ] On the cut captions of i-tested-every-ai-coding-agent, the candidate `burrow.example.com/shipfast` (said only inside the sponsor segment) is dropped.
- [ ] `uv run pytest` passes.
