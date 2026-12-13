# Plan

Built one at a time, in ticket order. Each task waits for every lower-numbered ticket.

## 001: No test can call a model

- Ticket: `tickets/001-no-model-in-tests.md`
- Owned paths: `tests/conftest.py`, `tests/test_no_model.py`
- Waits for: nothing

Acceptance criteria:

- [ ] `tests/conftest.py` has an autouse fixture that, for every test, replaces `anthropic.Anthropic` (as `watchworthy.digest` sees it) and `subprocess.run` (as `watchworthy.digest` sees it) with stand-ins that raise an error whose message says a test tried to call a model.
- [ ] A test calls `digest.request(...)` on a prepared corpus video and asserts it raises that error, without touching the network.
- [ ] A test calls `digest.request_via_claude_code(...)` with `shutil.which` patched to return a fake `claude` path and asserts it raises that error, without starting a process.
- [ ] A test calls `cli.main([...vtt, "--backend", "api"])` and `cli.main([...vtt, "--backend", "claude-code"])` and asserts neither reaches a model (the guard's error is raised or reported, and the exit code is not 0).
- [ ] Tests that patch `digest.request` themselves (such as `test_missing_credentials_print_how_to_sign_in`) still pass, and `uv run pytest` is green with `ANTHROPIC_API_KEY` unset and no `claude` on the PATH.

## 002: A digest built from corpus/planted.json, with no model

- Ticket: `tickets/002-planted-digest-fixture.md`
- Owned paths: `tests/planted_digest.py`, `tests/test_planted_digest.py`
- Waits for: 001-no-model-in-tests.md

Acceptance criteria:

- [ ] `tests/planted_digest.py` has `prepared(slug)`, which loads `corpus/<slug>.en.vtt` with its SponsorBlock sidecar if one exists, and `planted_digest(slug, verdict="watch_parts")`, which returns a digest dict built only from `corpus/planted.json`: one claim per planted claim (same `t`, `label`, and its text as `claim`), one exact string per planted exact string whose `t` is outside every SponsorBlock segment (text = `heard` if present, else `text`), one `screen_only` entry per planted stretch, and fixed `one_line`, `verdict_reason`, `watch_parts` and `takeaways`.
- [ ] `planted_digest` accepts each of `watch`, `watch_parts` and `skip`; for `skip` and `watch` it returns an empty `watch_parts`.
- [ ] A small stdlib-only checker in the same module, `schema_errors(digest_dict)`, returns the list of ways a dict breaks `digest.SCHEMA` (missing or extra keys, wrong types, values outside an `enum`), checking nested array items too.
- [ ] For every slug in `planted.json` and every verdict, `schema_errors(planted_digest(slug, verdict))` is empty.
- [ ] `schema_errors` is not a rubber stamp: a test shows it reports a missing `claims` key, an extra top-level key, a claim with label `"Fact"`, and a verdict of `"maybe"`.
- [ ] Each planted digest's claims and exact strings match `planted.json` one for one (counts and texts), so a later test that passes on it really covered the corpus.

## 003: Gate: the digest's checks hold on every planted video

- Ticket: `tickets/003-gate-digest-check.md`
- Owned paths: `tests/test_gate_digest.py`
- Waits for: 001-no-model-in-tests.md, 002-planted-digest-fixture.md

Acceptance criteria:

- [ ] For every slug, `digest.check(planted_digest(slug), prepared(slug))` marks every exact string `verbatim: "exact"` for clean captions, and `"exact"` or `"case"` for the auto-captioned video.
- [ ] For every planted exact string outside a SponsorBlock segment, the same string with its last letter or digit changed to the next one (`9`→`0`, `z`→`a`), and with an `x` added to its end, is marked `"missing"`. (Do not drop the last character instead: `Atlas 5` would become `Atlas`, which really is in the captions.)
- [ ] For the auto-captioned video, each planted `text` that differs from its `heard` is marked `"missing"` when it does not appear in the captions file at all, ignoring case (for example `pass@1`, heard as something else), and never `"exact"` (`SWE-Lite`, which appears elsewhere only in lower case, is `"case"`).
- [ ] For every slug, a planted exact string that falls inside a SponsorBlock segment (such as `burrow.example.com/shipfast`) is marked `"missing"`: sponsor words are not kept text.
- [ ] For every slug, after `check` the `screen_only` list has one entry within 15 s of each planted stretch even when the input digest's `screen_only` is empty, and is sorted by `t`.
- [ ] For every slug, every `t` in claims, takeaways and exact strings is clamped to `0 <= t <= duration` (test with values of -5 and duration + 100).
- [ ] For every slug, `digest.user_message(prepared(slug), title, None)` contains the transcript, contains no word of any planted exact string whose `t` lies inside a SponsorBlock segment, and says how many seconds SponsorBlock marked (or that there were no segments, for the video with none).
- [ ] `digest.worth_minutes` is 0 for `skip`, equals (duration - skipped seconds) / 60 for `watch`, and equals the summed `watch_parts` minutes for `watch_parts`, on every slug.

## 004: Gate: claim labels stay the five the reader trusts

- Ticket: `tickets/004-gate-claim-labels.md`
- Owned paths: `tests/test_gate_labels.py`
- Waits for: 001-no-model-in-tests.md, 002-planted-digest-fixture.md, 003-gate-digest-check.md

Acceptance criteria:

- [ ] `set(digest.LABELS)` is exactly `{"Demonstrated", "Unverified", "Opinion", "Anecdote", "Promotional"}`, and the claims `label` enum in `digest.SCHEMA` equals `digest.LABELS`.
- [ ] Every label used in `corpus/planted.json` is in `digest.LABELS`.
- [ ] `digest.SYSTEM` defines each label in `digest.LABELS` by name, so the prompt and the schema cannot drift apart.
- [ ] For every slug, `render.render` on the checked planted digest prints each planted claim on one line that starts with `- ` followed by that claim's own label, and no claim appears under a different label.
- [ ] Claims are printed in trust order: every Demonstrated line before every Unverified line, then Opinion, Anecdote, Promotional; within a label, by time. Because `planted.json` has no Demonstrated claim, the test adds one to the planted digest.
- [ ] A claim with a label outside `digest.LABELS` fails `schema_errors`, and the test documents what `render` does with it today (asserts the current behaviour, so a change is seen).

## 005: Gate: rendering a planted digest gives the same page every time

- Ticket: `tickets/005-gate-rendering.md`
- Owned paths: `tests/test_gate_render.py`, `tests/golden/*.txt`
- Waits for: 001-no-model-in-tests.md, 002-planted-digest-fixture.md, 003-gate-digest-check.md, 004-gate-claim-labels.md

Acceptance criteria:

- [ ] `tests/golden/<slug>.txt` holds the rendered page for each slug in `planted.json` (checked planted digest, verdict `watch_parts`, title from `planted.json`), and a test asserts `render.render` output equals it byte for byte.
- [ ] When the output differs, the failure shows a unified diff, and the module says in one comment how to rewrite the golden files on purpose (for example an environment variable such as `UPDATE_GOLDEN=1`).
- [ ] For each verdict, the page's first line after the title starts with `WATCH IT:`, `WATCH PARTS:` or `SKIP IT:`, and the "Worth your time: about N min." line matches `digest.worth_minutes` rounded.
- [ ] An exact string marked `missing` prints the "NOT in the captions word for word" warning on its line, one marked `case` prints the "capitals differ" warning, and one marked `exact` prints neither.
- [ ] The SponsorBlock sentence appears for videos with segments, and "no SponsorBlock data" appears for the one without; the auto-captions note appears only for the auto-captioned video.
- [ ] Each section heading appears exactly when its list is non-empty: a digest with empty `watch_parts`, `takeaways`, `exact_strings`, `claims` and `screen_only` renders without any `## ` heading and without raising.
- [ ] Every exact string's text appears on the page inside backticks exactly as given, character for character.
