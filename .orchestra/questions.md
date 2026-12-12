
## 010-claude-cli-and-codex-adapters

The adapters are built and my 109 tests pass, apart from one. tests/test_cli.py::test_unavailable_adapter_module runs `digest --adapter codex` and expects a non-zero exit, because the codex module didn't exist when it was written. That module now exists, so the test no longer holds. It is outside this ticket's paths, so I left it alone. May I change that test to use a module that really is unavailable, for example by monkeypatching ADAPTERS to point at a missing module? Or should the ticket's paths be widened to cover tests/test_cli.py?

### Answer (2026-12-12)

Widen the paths: 010 now owns tests/test_cli.py. Change test_unavailable_adapter_module so it uses a module that really is missing, since codex exists once 010 lands.
