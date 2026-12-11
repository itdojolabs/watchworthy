---
name: slice
description: Cut the spec into small tickets, one file each, in the order they should be built. Use after docs/spec.md is agreed.
---

Read `docs/spec.md`. Cut it into tickets, each small enough that one fresh session can build it test-first and check it alone.

Write one file per ticket in `tickets/`, named `tickets/001-<slug>.md`, `tickets/002-<slug>.md` and so on. The numbers are the run order: tickets are built one at a time in that order, and a ticket may rely on any ticket with a lower number. Every ticket starts with this frontmatter:

```
---
status: todo
paths:
  - src/example.py
  - tests/test_example.py
---
```

`status` is always `todo` when you write it; building moves it to `doing`, then `done` or `blocked`. `paths` lists every file or glob the ticket may touch: tests, new files and shared files such as `pyproject.toml` included, and nothing else.

Below the frontmatter, write a title, then the acceptance criteria copied from the spec that this ticket covers, each one a checkbox.

Tell me the ticket list in order and stop; building is the next move.
