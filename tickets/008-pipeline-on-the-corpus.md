---
status: todo
paths:
  - src/watchworthy/pipeline.py
  - tests/test_pipeline.py
  - tests/expected/i-tested-every-ai-coding-agent.md
---

# 008: The pipeline, checked against the corpus

Put the parts together: `make_digest(captions_path, adapter) -> Digest` in `src/watchworthy/pipeline.py`. It parses the captions (`captions.parse_vtt`), loads SponsorBlock (`sponsorblock.load_sponsorblock`), cuts (`sponsorblock.cut`), calls `adapter.run(name, captions.captions_text(cut_cues))`, then builds the digest (`digest.build_digest`) with `sponsorblock.chaff_ratio`. Errors (`SponsorBlockError`, `AdapterError`) propagate.

Uses tickets 001–007. Tests use `FakeAdapter()` for i-tested-every-ai-coding-agent. For other videos, they use `FakeAdapter.from_response(...)` with responses built in the test from `corpus/planted.json`.

## Acceptance criteria

- [ ] (spec 9, the adapter side) The model adapter receives only the cut captions. A test using the fake adapter checks that the text it was given contains no cue that starts inside a segment. For i-tested-every-ai-coding-agent, that text does not contain `burrow.example.com/shipfast`.
- [ ] (spec 15) Given the recorded response for i-tested-every-ai-coding-agent, which contains `quill run --lock-tests` and a planted one-character-off `quill run --lock-test`, the rendered digest has the line `` - `quill run --lock-tests` 31:02 `` and no line containing `--lock-test` followed by a space or a backtick.
- [ ] (spec 16) Given responses that propose every exact string in `corpus/planted.json`, the digest for each clean-caption video lists exactly the distinct planted strings whose `t` is outside every SponsorBlock segment. Each is listed once, at the first cue it occurs in; for a string that occurs once, that is its planted `t`. For why-benchmark-scores-lie, whose auto-captions are lowercase, a planted string that does not occur verbatim in the captions is dropped.
- [ ] (spec 19) Given the recorded response for i-tested-every-ai-coding-agent, the digest lists `Quill scores 20 points higher on every benchmark` under `### Opinion` at `16:02`. It lists no claim from inside the sponsor segment (362–610 s), even though the recorded response proposes one there.
- [ ] (spec 20) Given responses that propose every claim in `corpus/planted.json` with its planted label, each digest for the four clean-caption videos lists exactly the planted claims whose `t` is outside every SponsorBlock segment, under their planted label, at their planted `t`. For agents-in-production-ep-112, which has no SponsorBlock file, the Tollgate claim appears under `### Promotional`.
- [ ] (spec 25) For i-tested-every-ai-coding-agent from its recorded response, the reason line is exactly `Reason: 11 exact strings; claims: 8 Opinion, 4 Anecdote, 1 Promotional, 8 Unverified; chaff ratio 14%`.
- [ ] (spec 27) The full rendered digest of i-tested-every-ai-coding-agent from its recorded response equals `tests/expected/i-tested-every-ai-coding-agent.md`, line for line.
- [ ] `uv run pytest` passes.
