---
status: todo
paths:
  - pyproject.toml
  - uv.lock
  - .python-version
  - .gitignore
  - src/watchworthy/__init__.py
  - src/watchworthy/captions.py
  - tests/test_captions.py
---

# 001: Project skeleton, captions parsing and timestamps

Set up watchworthy as a uv project (Python, standard library only at runtime, `pytest` as the only dev dependency, src layout, package `watchworthy`). Then read captions files and format timestamps.

Interface later tickets rely on, in `src/watchworthy/captions.py`:

- `Cue(start: float, end: float, text: str)`: a frozen dataclass. `text` is the cue's lines joined with one space.
- `parse_vtt(path) -> list[Cue]`: reads a WebVTT file as yt-dlp saves it (header lines such as `Kind:` and `Language:` are skipped), in file order.
- `video_name(path) -> str`: `<dir>/<name>.en.vtt` gives `<name>`.
- `captions_text(cues) -> str`: the cue texts joined with one space.
- `format_timestamp(seconds: float) -> str`: see below.

## Acceptance criteria

- [ ] (from spec 14, format only) A timestamp is rounded to the nearest second and printed as `M:SS`, or `H:MM:SS` from one hour on. `1861.624` prints `31:02`, `962.114` prints `16:02`, `5.0` prints `0:05`, `3600.0` prints `1:00:00`.
- [ ] `parse_vtt("corpus/i-tested-every-ai-coding-agent.en.vtt")` returns 767 cues. The first starts at `1.0`, and its text begins `Ship it fast, ship it right`.
- [ ] `video_name("corpus/i-tested-every-ai-coding-agent.en.vtt") == "i-tested-every-ai-coding-agent"`.
- [ ] `.gitignore` ignores `.venv/` and `.pytest_cache/` and keeps its existing entries (`data/`, `__pycache__/`). After `uv run pytest`, `git status --porcelain` shows neither folder.
- [ ] `uv run pytest` passes.
