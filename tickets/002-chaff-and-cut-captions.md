---
status: todo
paths:
  - src/watchworthy/sponsorblock.py
  - tests/test_sponsorblock.py
---

# 002: SponsorBlock file, chaff ratio and cut captions

Uses `Cue` and `video_name` from `src/watchworthy/captions.py` (ticket 001).

Interface later tickets rely on, in `src/watchworthy/sponsorblock.py`:

- `SponsorBlockError(Exception)`: its message names the file.
- `SponsorBlock(segments: list[tuple[float, float]], video_duration: float | None)`: a dataclass.
- `load_sponsorblock(captions_path) -> SponsorBlock | None`: reads `<dir>/<name>.sponsorblock.json` beside `<dir>/<name>.en.vtt` (the SponsorBlock `skipSegments` shape). Returns `None` if there is no such file. Raises `SponsorBlockError` if it is not valid JSON.
- `chaff_seconds(sb) -> float`, and `chaff_ratio(sb: SponsorBlock | None) -> int | None`: `None` means unknown.
- `cut(cues, sb) -> list[Cue]`: the cut captions.

## Acceptance criteria

- [ ] (spec 7) The chaff ratio is the total time covered by every SponsorBlock segment in the file, whatever its category or action type (overlaps counted once), divided by the `videoDuration` in the SponsorBlock file. It is a whole percent, rounded. For the corpus: i-tested-every-ai-coding-agent `14`, atlas-5-changes-everything `18`, test-runner-your-agent-cannot-argue-with `9`, why-benchmark-scores-lie `14`, agents-in-production-ep-112 unknown. The seconds behind each percent match `sponsorblock_seconds` in `corpus/planted.json` to within 0.01 s.
- [ ] (spec 8) When there is no SponsorBlock file, or the file holds an empty list, the chaff ratio is unknown (`None`), never `0`.
- [ ] (spec 9, the cut) The cut captions are the captions without every cue whose start time falls inside a SponsorBlock segment (start ≤ cue start < end). For i-tested-every-ai-coding-agent, no cut cue's text contains `burrow.example.com/shipfast`.
- [ ] (spec 4, the error) Given a SponsorBlock file that is not valid JSON, `load_sponsorblock` raises `SponsorBlockError`, and its message contains the file's path. Tests write such a file under `tmp_path`.
- [ ] `uv run pytest` passes.
