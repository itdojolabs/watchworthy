---
status: done
paths:
  - src/watchworthy/render.py
  - tests/test_render.py
---

# 006: Render the digest as Markdown

Uses `format_timestamp` from `src/watchworthy/captions.py` (001), `Claim` from `src/watchworthy/locate.py` (004), and `Digest` and `reason_line` from `src/watchworthy/digest.py` (005).

Interface: `render(d: Digest) -> str` in `src/watchworthy/render.py`. Tests build `Digest` values by hand.

## Acceptance criteria

- [ ] (spec 26) The digest prints in this order, and only these lines:

    ```
    # <name>

    TL;DR: <tldr>

    Chaff ratio: <ratio>
    Verdict: <verdict>
    Reason: <reason line>

    ## Exact strings
    - `<string>` <timestamp>

    ## Claims
    ### Opinion
    - <timestamp> "<quote>"
    ### Anecdote
    ### Promotional
    ### Unverified
    Unverified means nobody checked it. It does not mean it is probably fine.
    - <timestamp> "<quote>"
    ```

    Exact strings and claims are each in timestamp order. A heading with nothing under it still prints, with `- none` beneath it. The Unverified sentence always prints.
- [ ] (spec 8, the line) An unknown chaff ratio prints `Chaff ratio: unknown (no SponsorBlock segments)`, never `0%`. A known one prints, for example, `Chaff ratio: 14%`.
- [ ] (spec 21, the line) An unavailable TL;DR prints `TL;DR: unavailable`.
- [ ] (spec 22, the line) The verdict line is exactly one of `Verdict: Watch`, `Verdict: Skip`, or `Verdict: Jump to` followed by one or more comma-separated timestamps, for example `Verdict: Jump to 16:02, 31:02`.
- [ ] (spec 27, the render part) A test checks one full rendered digest, line for line, against an expected string.
- [ ] `uv run pytest` passes.
