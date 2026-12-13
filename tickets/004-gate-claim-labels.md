---
status: todo
paths:
  - tests/test_gate_labels.py
---

# Gate: claim labels stay the five the reader trusts

Relies on 002. There is no spec yet; these criteria come from the slicing brief ("tests that would catch the claim labels breaking").

- [ ] `set(digest.LABELS)` is exactly `{"Demonstrated", "Unverified", "Opinion", "Anecdote", "Promotional"}`, and the claims `label` enum in `digest.SCHEMA` equals `digest.LABELS`.
- [ ] Every label used in `corpus/planted.json` is in `digest.LABELS`.
- [ ] `digest.SYSTEM` defines each label in `digest.LABELS` by name, so the prompt and the schema cannot drift apart.
- [ ] For every slug, `render.render` on the checked planted digest prints each planted claim on one line that starts with `- ` followed by that claim's own label, and no claim appears under a different label.
- [ ] Claims are printed in trust order: every Demonstrated line before every Unverified line, then Opinion, Anecdote, Promotional; within a label, by time. Because `planted.json` has no Demonstrated claim, the test adds one to the planted digest.
- [ ] A claim with a label outside `digest.LABELS` fails `schema_errors`, and the test documents what `render` does with it today (asserts the current behaviour, so a change is seen).
