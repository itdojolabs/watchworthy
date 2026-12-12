# Spec: watchworthy, first version

The smallest version that fixes `docs/pain-point.md`. Given one video's captions, watchworthy prints a digest. The digest shows the flag exactly as the video says it, with its timestamp, labels the "20 points higher" claim for what it is, and says whether the video was worth the time. Words are as in `docs/glossary.md`; choices are as in `docs/decisions/`.

## Done when

### Command and intake

1. `watchworthy digest --adapter fake corpus/i-tested-every-ai-coding-agent.en.vtt` exits 0 and prints a digest as Markdown to stdout. It writes no files: the working tree is unchanged after the run.
2. Given `<dir>/<name>.en.vtt`, watchworthy reads the SponsorBlock file `<dir>/<name>.sponsorblock.json` if one exists. It takes no other input and makes no network request except the model call.
3. Given a captions file path that does not exist, watchworthy exits non-zero, prints nothing to stdout, and prints one line to stderr naming the path.
4. Given a SponsorBlock file that is not valid JSON, watchworthy exits non-zero, prints nothing to stdout, and prints one line to stderr naming the file.
5. `--adapter claude-cli`, `--adapter codex` and `--adapter fake` choose the model adapter. With no `--adapter`, claude-cli is used. Any other value exits non-zero with a stderr line that lists the three names.
6. If the model adapter fails (the CLI exits non-zero, or its output is not the structured output below), watchworthy exits non-zero and prints nothing to stdout. A partial digest is never printed.

### Chaff and cut captions

7. The chaff ratio is the total time covered by every SponsorBlock segment in the file, whatever its category or action type (overlaps counted once), divided by the `videoDuration` in the SponsorBlock file. It is printed as a whole percent, rounded. For the corpus, that gives:

   | Video | Chaff ratio |
   | --- | --- |
   | i-tested-every-ai-coding-agent | `14%` |
   | atlas-5-changes-everything | `18%` |
   | test-runner-your-agent-cannot-argue-with | `9%` |
   | why-benchmark-scores-lie | `14%` |
   | agents-in-production-ep-112 | `unknown` |

   The seconds behind each percent match `sponsorblock_seconds` in `corpus/planted.json` to within 0.01 s.
8. When there is no SponsorBlock file, or the file holds an empty list, the chaff ratio line reads `Chaff ratio: unknown (no SponsorBlock segments)`. It never reads `0%`.
9. The cut captions are the captions without every cue whose start time falls inside a SponsorBlock segment (start ≤ cue start < end). The model adapter receives only the cut captions. A test using the fake adapter checks that the text it was given contains no cue that starts inside a segment. For i-tested-every-ai-coding-agent, that text does not contain `burrow.example.com/shipfast`.

### Structured output from the model adapter

10. Every model adapter returns one JSON object with exactly these keys:

    ```json
    {
      "tldr": "two or three sentences",
      "exact_strings": ["..."],
      "claims": [{"label": "Opinion", "quote": "..."}],
      "verdict": "Jump to",
      "jump_to": ["quote where a worthwhile part starts"]
    }
    ```

    `quote` and each `jump_to` entry are words copied from the cut captions. The adapter never returns timestamps.
11. The fake adapter replays the recorded response `tests/recorded/<name>.json` for the captions file `<name>.en.vtt`, and never starts a process or opens a socket. Every test uses it.
12. claude-cli runs `claude -p`, and codex runs `codex exec`. Each sends the cut captions and a fixed prompt, and parses the reply into the object in 10. A test checks the command line and the parsing by putting a stub executable named `claude` or `codex` on `PATH`. No test runs the real CLI.

### Exact strings

13. A candidate exact string appears in the digest only if it occurs character for character in the text of a single cue of the cut captions (that cue's lines joined with one space). Otherwise it is dropped and nothing is printed in its place.
14. An exact string's timestamp is the start of the first cue it occurs in, rounded to the nearest second and printed as `M:SS`, or `H:MM:SS` from one hour on. A string that occurs more than once is listed once.
15. Given the recorded response for i-tested-every-ai-coding-agent, which contains `quill run --lock-tests` and a planted one-character-off `quill run --lock-test`, the digest has the line `` - `quill run --lock-tests` 31:02 `` and no line containing `--lock-test` followed by a space or a backtick.
16. Given recorded responses that propose every exact string in `corpus/planted.json`, the digest for each clean-caption video lists exactly the distinct planted strings whose `t` is outside every SponsorBlock segment. Each is listed once, at the first cue it occurs in. For a string that occurs once, that is its planted `t`. For why-benchmark-scores-lie, whose auto-captions are lowercase, a planted string that does not occur verbatim in the captions is dropped (decision 0005's limit, shown working).

### Claims

17. A claim appears only if its `label` is one of `Opinion`, `Anecdote`, `Promotional`, `Unverified` and its `quote` occurs verbatim in the cut captions. The quote may run across cues; cues are joined with one space. Any other label (for example `Verified`) or a quote that is not found drops the claim.
18. A claim's timestamp is the start of the cue in which its quote begins, printed as in 14.
19. Given the recorded response for i-tested-every-ai-coding-agent, the digest lists `Quill scores 20 points higher on every benchmark` under `### Opinion` at `16:02`. It lists no claim from inside the sponsor segment (362–610 s), even though the recorded response proposes one there.
20. Given recorded responses that propose every claim in `corpus/planted.json` with its planted label, each digest for the four clean-caption videos lists exactly the planted claims whose `t` is outside every SponsorBlock segment, under their planted label, at their planted `t`. For agents-in-production-ep-112, which has no SponsorBlock file, the Tollgate claim appears under `### Promotional`.

### TL;DR

21. The TL;DR is printed as the model gave it unless it contains an accepted claim's quote, in which case the TL;DR line reads `TL;DR: unavailable`. The rest of the digest is unaffected.

### Verdict and reason line

22. The verdict line is exactly one of `Verdict: Watch`, `Verdict: Skip`, or `Verdict: Jump to` followed by one or more comma-separated timestamps.
23. The timestamps after `Jump to` come from the `jump_to` quotes, located as in 18. Quotes that aren't found are dropped. If none is found, the verdict line reads `Verdict: Watch`, so a video is never written off because of a lookup failure.
24. A verdict value other than the three is treated as an adapter failure (6).
25. The reason line is printed under the verdict in exactly this form, with counts from the digest itself:
    `Reason: 11 exact strings; claims: 8 Opinion, 4 Anecdote, 1 Promotional, 8 Unverified; chaff ratio 14%`
    That is the line for i-tested-every-ai-coding-agent from recorded responses built from `corpus/planted.json`. With no SponsorBlock segments it ends `chaff ratio unknown`.

### Layout

26. The digest prints in this order, and only these lines:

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
27. Tests check the in-memory digest for 7–25, and check one full rendered digest from a recorded response, line for line, for 26.
28. `uv run pytest` passes with no network and no Claude or Codex sign-in.

## Not now

- Taking a link, or fetching captions or SponsorBlock segments (backlog: "Fetching the captions myself").
- More than one video per run (backlog: "A whole playlist at once").
- Checking whether a claim is true, web search, a Verified label (backlog: "Is that claim even true?").
- Screen-only text (backlog: "What was only on the screen").
- Videos with no captions (backlog: "Videos with no captions").
- An interest profile, or verdicts that take the user into account (backlog: "It doesn't know what I care about").
- Knowing what the user has already read (backlog: "The same news, five times").
- Reading digests anywhere but a terminal (backlog: "Reading digests away from my desk").
- A `--json` format, writing digest files.
- Recording new responses from a real adapter: recorded responses are written by hand from `corpus/planted.json`.
- An eval of how accurate the real model's claims and labels are.
