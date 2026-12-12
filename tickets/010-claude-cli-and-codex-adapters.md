---
status: todo
paths:
  - src/watchworthy/adapters/claude_cli.py
  - src/watchworthy/adapters/codex.py
  - src/watchworthy/adapters/prompt.py
  - tests/test_cli_adapters.py
  - tests/test_cli.py
---

# 010: The claude-cli and codex model adapters

Implement `ClaudeCliAdapter` in `src/watchworthy/adapters/claude_cli.py` and `CodexAdapter` in `src/watchworthy/adapters/codex.py`. Both follow the model adapter interface in `src/watchworthy/adapters/__init__.py` (ticket 007): `run(name, cut_captions) -> dict`, which raises `AdapterError` on failure and returns output that passes `validate`.

- The fixed prompt is in `src/watchworthy/adapters/prompt.py`. It asks for exactly the structured output's JSON object and nothing else. Quotes and exact strings must be copied verbatim from the captions. Labels are only the four. The TL;DR is two or three sentences and states no claim. No timestamps.
- claude-cli runs `claude -p`, and codex runs `codex exec -`. Each is given the prompt followed by the cut captions on stdin, using `subprocess` from the standard library. The reply on stdout is parsed as JSON. A single surrounding Markdown code fence is allowed and stripped.
- A non-zero exit, a missing executable, or a reply that does not parse or `validate` raises `AdapterError`.

Tests put a stub executable named `claude` or `codex` (a small script written under `tmp_path`) first on `PATH` with `monkeypatch`. The stub records its arguments and stdin, then prints a canned reply or exits non-zero.

## Acceptance criteria

- [ ] (spec 12) claude-cli runs `claude -p`, and codex runs `codex exec`. Each sends the cut captions and a fixed prompt, and parses the reply into the structured output. A test checks the command line and the parsing with a stub executable named `claude` or `codex` on `PATH`. No test runs the real CLI.
- [ ] (spec 6, these adapters) A stub that exits non-zero, or that prints something that is not the structured output, makes `run` raise `AdapterError`.
- [ ] (spec 2, the network) Neither adapter opens a network connection itself; the only network use is inside the `claude` or `codex` process.
- [ ] (spec 28) `uv run pytest` passes with no network and no Claude or Codex sign-in.
