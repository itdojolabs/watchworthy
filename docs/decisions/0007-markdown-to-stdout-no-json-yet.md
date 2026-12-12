# 0007: The digest prints as Markdown to stdout; no JSON format yet

## Choice

- `watchworthy digest` prints the digest as Markdown to stdout, in this order: TL;DR, chaff ratio, verdict with its reason line, exact strings with timestamps, then claims grouped by label.
- watchworthy writes no files. To keep a digest, redirect stdout.
- Inside the code the digest is a data structure. Tests call the code that builds it and check that data directly against `corpus/planted.json`; they never parse the Markdown.
- There is no `--json` flag. A JSON format gets added when a second reader actually exists.

## Rejected

- **A `--json` flag now.** Its only reader would be the tests, and they can check the data structure without it. Adding it now would freeze field names before anything outside the code depends on them.
- **Writing digest files to disk.** This means choosing where they go and how they are named, and stdout redirection already covers it.
- **Tests that parse the Markdown.** They would break every time the layout changes.

## Why it is hard to undo

Once something other than the code reads the output, its format becomes a contract. Leaving JSON out keeps the only contract the Markdown a person reads, plus the internal structure, which can still change freely.
