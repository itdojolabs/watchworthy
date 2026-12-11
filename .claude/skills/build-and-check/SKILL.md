---
name: build-and-check
description: Build one ticket test-first, then have it checked cold. Use on the next ticket in tickets/ that is not done.
---

Take the lowest-numbered ticket in `tickets/` that is not `done`, or the one I name. If it is `blocked`, stop and tell me its question from `.orchestra/questions.md`. Otherwise set its status to `doing` (a ticket already `doing` was interrupted: pick it up where it stands).

1. Write one failing test for each acceptance criterion. Run `uv run pytest` and watch each one fail.
2. Write the least code that makes them pass. Edit only the files in the ticket's `paths`.
3. Run `uv run pytest` until it is green.
4. Check the work cold: start the `reviewer` subagent on the ticket. It reads the ticket and the code and says whether every criterion is met.
5. If the check passes, tick the ticket's criteria and set its status to `done`. If it fails, fix what it named and check again, at most three times. If it still fails, or you cannot build the ticket as written, set `status: blocked` and write the question for me under the ticket's heading in `.orchestra/questions.md`.

Say which ticket you built and what the check said.
