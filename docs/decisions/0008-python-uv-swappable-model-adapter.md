# 0008: Python with uv, the standard library where possible, and a swappable model adapter

## Choice

- watchworthy is Python, managed with uv, and uses the standard library wherever it can.
- No Anthropic SDK and no API key. The user has a Claude sign-in, not an API account.
- The model call sits behind a **model adapter** with one interface: captions in, structured output (candidate exact strings and claims with labels) out. Three adapters:
  - **claude-cli** (the default): runs `claude -p` on the user's own sign-in.
  - **codex**: runs `codex exec`.
  - **fake**: replays recorded responses. Every test uses the fake adapter, so tests are offline, free and the same on every run.
- The model returns structured output, never prose. Code does everything that must be right: cutting SponsorBlock segments (0002), the verbatim check and timestamps (0005), the chaff ratio and the reason line (0004).

## Rejected

- **The Anthropic Python SDK with an API key.** The user has no API account, and paying for one separately just to run their own tool is not worth it.
- **Hard-wiring one CLI.** That would lock watchworthy to one vendor's sign-in and make tests call a real model.
- **Tests that call a real model.** They would be slow, cost money, need a sign-in, and give different answers each run. Checking how accurate the model is would be a separate eval, not part of the test suite.
- **Third-party libraries for WebVTT or JSON parsing.** The formats are simple, and the standard library covers them.

## Why it is hard to undo

The adapter interface is the boundary between what a model guesses and what code guarantees. Every adapter and every recorded response depends on its shape. Running through a CLI rather than an SDK decides how prompts, structured output and errors are passed.
