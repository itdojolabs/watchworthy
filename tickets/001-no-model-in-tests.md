---
status: doing
paths:
  - tests/conftest.py
  - tests/test_no_model.py
---

# No test can call a model

There is no spec yet; these criteria come from the slicing brief ("run without calling a model").

- [ ] `tests/conftest.py` has an autouse fixture that, for every test, replaces `anthropic.Anthropic` (as `watchworthy.digest` sees it) and `subprocess.run` (as `watchworthy.digest` sees it) with stand-ins that raise an error whose message says a test tried to call a model.
- [ ] A test calls `digest.request(...)` on a prepared corpus video and asserts it raises that error, without touching the network.
- [ ] A test calls `digest.request_via_claude_code(...)` with `shutil.which` patched to return a fake `claude` path and asserts it raises that error, without starting a process.
- [ ] A test calls `cli.main([...vtt, "--backend", "api"])` and `cli.main([...vtt, "--backend", "claude-code"])` and asserts neither reaches a model (the guard's error is raised or reported, and the exit code is not 0).
- [ ] Tests that patch `digest.request` themselves (such as `test_missing_credentials_print_how_to_sign_in`) still pass, and `uv run pytest` is green with `ANTHROPIC_API_KEY` unset and no `claude` on the PATH.
