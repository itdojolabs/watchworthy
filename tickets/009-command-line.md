---
status: done
paths:
  - src/watchworthy/cli.py
  - pyproject.toml
  - uv.lock
  - tests/test_cli.py
---

# 009: The `watchworthy digest` command

`main(argv=None) -> int` in `src/watchworthy/cli.py`, installed as the `watchworthy` script (`[project.scripts]` in `pyproject.toml`). It runs `pipeline.make_digest` with the chosen adapter and prints `render.render(...)` to stdout.

Uses tickets 001–008. Only `fake` exists as an adapter so far. Wire the names `claude-cli` and `codex` to the modules `watchworthy.adapters.claude_cli` (`ClaudeCliAdapter`) and `watchworthy.adapters.codex` (`CodexAdapter`), imported only when chosen. Ticket 010 writes those modules. Until then, choosing either one fails like any adapter failure (criterion 6). Tests call `main([...])` with `capsys`, and run from the repository root so `tests/recorded` is found.

## Acceptance criteria

- [ ] (spec 1) `watchworthy digest --adapter fake corpus/i-tested-every-ai-coding-agent.en.vtt` exits 0 and prints a digest as Markdown to stdout. It writes no files: the working tree is unchanged after the run.
- [ ] (spec 2) Given `<dir>/<name>.en.vtt`, watchworthy reads the SponsorBlock file `<dir>/<name>.sponsorblock.json` if one exists. It takes no other input.
- [ ] (spec 3) Given a captions file path that does not exist, watchworthy exits non-zero, prints nothing to stdout, and prints one line to stderr naming the path.
- [ ] (spec 4) Given a SponsorBlock file that is not valid JSON, watchworthy exits non-zero, prints nothing to stdout, and prints one line to stderr naming the file.
- [ ] (spec 5) `--adapter claude-cli`, `--adapter codex` and `--adapter fake` choose the model adapter. With no `--adapter`, claude-cli is used. Any other value exits non-zero with a stderr line that lists the three names.
- [ ] (spec 6) If the model adapter fails, watchworthy exits non-zero and prints nothing to stdout. A partial digest is never printed.
- [ ] `uv run pytest` passes.
