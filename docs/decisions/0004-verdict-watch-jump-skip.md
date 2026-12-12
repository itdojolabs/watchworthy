# 0004: The verdict is Watch, Jump to or Skip, and depends only on the video

## Choice

- The verdict is exactly one of **Watch**, **Jump to** (with timestamps) or **Skip**.
- Under it is a reason line built from the digest's own parts, for example "1 exact string, 0 sourced claims, 21% chaff". It is not free prose (see 0001).
- The verdict depends only on the video. It does not read anything about the user or what they have already read.
- When personalisation comes later, what it reads is called the **interest profile**.

## Rejected

- **A numeric score (for example, 7/10).** It looks precise but says nothing about what to do. "Jump to 31:00" answers the pain point directly.
- **A free-prose verdict.** It would bring back a summary through the side door.
- **Personalisation now** ("It doesn't know what I care about" in the backlog). It needs an interest profile, plus somewhere to keep it.
- **Taking what the user has already read into account now** ("The same news, five times"). It needs a history of past digests, and the verdict would change from run to run.

## Why it is hard to undo

The verdict values are part of the digest's format, so tests and readers depend on them. Keeping the verdict a property of the video alone means the same video always gets the same verdict, which keeps tests reproducible. Adding the user later changes that contract.
