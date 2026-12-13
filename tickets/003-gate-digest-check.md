---
status: doing
paths:
  - tests/test_gate_digest.py
---

# Gate: the digest's checks hold on every planted video

Relies on 001 and 002. There is no spec yet; these criteria come from the slicing brief ("tests that would catch the digest breaking").

- [ ] For every slug, `digest.check(planted_digest(slug), prepared(slug))` marks every exact string `verbatim: "exact"` for clean captions, and `"exact"` or `"case"` for the auto-captioned video.
- [ ] For every planted exact string outside a SponsorBlock segment, the same string with its last letter or digit changed to the next one (`9`→`0`, `z`→`a`), and with an `x` added to its end, is marked `"missing"`. (Do not drop the last character instead: `Atlas 5` would become `Atlas`, which really is in the captions.)
- [ ] For the auto-captioned video, each planted `text` that differs from its `heard` is marked `"missing"` when it does not appear in the captions file at all, ignoring case (for example `pass@1`, heard as something else), and never `"exact"` (`SWE-Lite`, which appears elsewhere only in lower case, is `"case"`).
- [ ] For every slug, a planted exact string that falls inside a SponsorBlock segment (such as `burrow.example.com/shipfast`) is marked `"missing"`: sponsor words are not kept text.
- [ ] For every slug, after `check` the `screen_only` list has one entry within 15 s of each planted stretch even when the input digest's `screen_only` is empty, and is sorted by `t`.
- [ ] For every slug, every `t` in claims, takeaways and exact strings is clamped to `0 <= t <= duration` (test with values of -5 and duration + 100).
- [ ] For every slug, `digest.user_message(prepared(slug), title, None)` contains the transcript, contains no word of any planted exact string whose `t` lies inside a SponsorBlock segment, and says how many seconds SponsorBlock marked (or that there were no segments, for the video with none).
- [ ] `digest.worth_minutes` is 0 for `skip`, equals (duration - skipped seconds) / 60 for `watch`, and equals the summed `watch_parts` minutes for `watch_parts`, on every slug.
