---
name: define-done
description: Write the spec as acceptance criteria that a test can fail. Use after the interview, before slicing.
---

Read `docs/pain-point.md`, `docs/glossary.md` and `docs/decisions/`. Write `docs/spec.md` for the smallest version of this that would fix the pain point.

The spec starts with a "Done when" section. Each item in it is an acceptance criterion written so that a test could fail it. State the input and the exact result. "Works well" and "is fast" are not criteria; "given this file, prints exactly these three lines" is.

Use the words from `docs/glossary.md`. End with a short "Not now" list of anything we chose not to build.

Show me the file and ask me to strike anything that is not true or bigger than needed. Stop there; slicing is the next move.
