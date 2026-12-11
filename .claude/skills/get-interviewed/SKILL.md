---
name: get-interviewed
description: Interview me about the idea until its terms and hard choices are written down. Use after docs/pain-point.md exists.
---

Read `docs/pain-point.md`. Then interview me about how to fix it, one question at a time. Write only the two files below; code comes later.

For each question, give your recommended answer and wait for mine. Look for:

- A word I use for two things, or two words for one thing. Settle on one word per thing.
- A choice that would be expensive to undo later: a data format, a library, what the tool will not do.

Keep two files up to date as we go:

- `docs/glossary.md`: one line per term, in the words we settled on.
- `docs/decisions/NNNN-<slug>.md` (`0001-`, `0002-`, ..., continuing from the highest number already there): one file per hard-to-undo choice, with the choice, the options we rejected and why.

Stop when every term in `docs/pain-point.md` is in the glossary and I confirm no hard-to-undo choice is left unwritten. Tell me which files you wrote.
