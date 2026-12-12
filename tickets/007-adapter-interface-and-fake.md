---
status: done
paths:
  - src/watchworthy/adapters/__init__.py
  - src/watchworthy/adapters/fake.py
  - tests/recorded/i-tested-every-ai-coding-agent.json
  - tests/test_fake_adapter.py
---

# 007: The model adapter interface and the fake adapter

Interface later tickets rely on, in `src/watchworthy/adapters/__init__.py`:

- `AdapterError(Exception)`
- `validate(obj) -> dict`: returns `obj` if it is the structured output below, and raises `AdapterError` otherwise.
- A model adapter is any object with `run(self, name: str, cut_captions: str) -> dict`. It returns validated structured output and raises `AdapterError` on failure. `cut_captions` is the cut captions' text, the cue texts joined with one space.

In `src/watchworthy/adapters/fake.py`:

- `FakeAdapter(recorded_dir="tests/recorded")`: replays `<recorded_dir>/<name>.json`. A missing recording raises `AdapterError`.
- `FakeAdapter.from_response(response: dict)`: replays that one response, whatever the name. Used by tests that build responses in memory.
- Each `FakeAdapter` keeps the last `cut_captions` it was given, in `.received`.

Write the recorded response `tests/recorded/i-tested-every-ai-coding-agent.json` by hand from `corpus/planted.json`:

- `exact_strings`: every planted exact string for that video, plus the one-character-off `quill run --lock-test`.
- `claims`: every planted claim for that video, with its planted label and its planted `text` as `quote`. This includes the claims inside the sponsor segment.
- `verdict`: `Jump to`. `jump_to`: one quote copied from the captions cue that contains `quill run --lock-tests`.
- `tldr`: two or three neutral sentences on what the video covers, quoting no claim.

## Acceptance criteria

- [ ] (spec 10) Every model adapter returns one JSON object with exactly these keys:

    ```json
    {
      "tldr": "two or three sentences",
      "exact_strings": ["..."],
      "claims": [{"label": "Opinion", "quote": "..."}],
      "verdict": "Jump to",
      "jump_to": ["quote where a worthwhile part starts"]
    }
    ```

    `validate` rejects a missing key, an extra key, or a value of the wrong type.
- [ ] (spec 11) The fake adapter replays the recorded response `tests/recorded/<name>.json` for the captions file `<name>.en.vtt`, and never starts a process or opens a socket.
- [ ] (spec 24) A verdict value other than `Watch`, `Jump to` or `Skip` is an adapter failure: `validate` raises `AdapterError`.
- [ ] (spec 6, the adapter side) Output that is not the structured output above raises `AdapterError`.
- [ ] `FakeAdapter().run("i-tested-every-ai-coding-agent", "...")` returns the recording, and it passes `validate`.
- [ ] `uv run pytest` passes.
