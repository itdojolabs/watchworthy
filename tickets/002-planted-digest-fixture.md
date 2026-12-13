---
status: done
paths:
  - tests/planted_digest.py
  - tests/test_planted_digest.py
---

# A digest built from corpus/planted.json, with no model

There is no spec yet; these criteria come from the slicing brief ("checked against corpus/planted.json").

- [x] `tests/planted_digest.py` has `prepared(slug)`, which loads `corpus/<slug>.en.vtt` with its SponsorBlock sidecar if one exists, and `planted_digest(slug, verdict="watch_parts")`, which returns a digest dict built only from `corpus/planted.json`: one claim per planted claim (same `t`, `label`, and its text as `claim`), one exact string per planted exact string whose `t` is outside every SponsorBlock segment (text = `heard` if present, else `text`), one `screen_only` entry per planted stretch, and fixed `one_line`, `verdict_reason`, `watch_parts` and `takeaways`.
- [x] `planted_digest` accepts each of `watch`, `watch_parts` and `skip`; for `skip` and `watch` it returns an empty `watch_parts`.
- [x] A small stdlib-only checker in the same module, `schema_errors(digest_dict)`, returns the list of ways a dict breaks `digest.SCHEMA` (missing or extra keys, wrong types, values outside an `enum`), checking nested array items too.
- [x] For every slug in `planted.json` and every verdict, `schema_errors(planted_digest(slug, verdict))` is empty.
- [x] `schema_errors` is not a rubber stamp: a test shows it reports a missing `claims` key, an extra top-level key, a claim with label `"Fact"`, and a verdict of `"maybe"`.
- [x] Each planted digest's claims and exact strings match `planted.json` one for one (counts and texts), so a later test that passes on it really covered the corpus.
