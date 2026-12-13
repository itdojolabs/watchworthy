---
status: done
paths:
  - tests/test_gate_render.py
  - tests/golden/*.txt
---

# Gate: rendering a planted digest gives the same page every time

Relies on 002. There is no spec yet; these criteria come from the slicing brief ("tests that would catch the rendering breaking").

- [ ] `tests/golden/<slug>.txt` holds the rendered page for each slug in `planted.json` (checked planted digest, verdict `watch_parts`, title from `planted.json`), and a test asserts `render.render` output equals it byte for byte.
- [ ] When the output differs, the failure shows a unified diff, and the module says in one comment how to rewrite the golden files on purpose (for example an environment variable such as `UPDATE_GOLDEN=1`).
- [ ] For each verdict, the page's first line after the title starts with `WATCH IT:`, `WATCH PARTS:` or `SKIP IT:`, and the "Worth your time: about N min." line matches `digest.worth_minutes` rounded.
- [ ] An exact string marked `missing` prints the "NOT in the captions word for word" warning on its line, one marked `case` prints the "capitals differ" warning, and one marked `exact` prints neither.
- [ ] The SponsorBlock sentence appears for videos with segments, and "no SponsorBlock data" appears for the one without; the auto-captions note appears only for the auto-captioned video.
- [ ] Each section heading appears exactly when its list is non-empty: a digest with empty `watch_parts`, `takeaways`, `exact_strings`, `claims` and `screen_only` renders without any `## ` heading and without raising.
- [ ] Every exact string's text appears on the page inside backticks exactly as given, character for character.
