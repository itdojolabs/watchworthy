"""The fixed prompt sent to the model CLIs, and the shared run helper."""

import json
import subprocess

from . import AdapterError, validate

PROMPT = """You read video captions and report on them. Reply with exactly one JSON object and nothing else: no prose, no Markdown.

The object has exactly these keys:
- "tldr": a string of two or three sentences summarising the video. It states no claim of its own.
- "exact_strings": a list of strings (commands, names, numbers, code) that appear in the captions. Copy each verbatim from the captions.
- "claims": a list of objects, each with "label" and "quote". "label" is exactly one of: "Verified", "Unverified", "Opinion", "Sponsored". "quote" is copied verbatim from the captions.
- "verdict": exactly one of "Watch", "Jump to", "Skip".
- "jump_to": a list of strings naming the parts worth jumping to. Use no timestamps.

Quotes and exact strings must be copied verbatim from the captions. Do not include timestamps anywhere.

The captions follow.

"""


def _strip_fence(text: str) -> str:
    t = text.strip()
    if t.startswith("```") and t.endswith("```") and len(t) >= 6:
        lines = t.split("\n")
        if len(lines) >= 2:
            t = "\n".join(lines[1:-1]) if lines[-1].strip() == "```" else t
    return t.strip()


def run_cli(command: list, cut_captions: str) -> dict:
    try:
        proc = subprocess.run(
            command,
            input=PROMPT + cut_captions,
            capture_output=True,
            text=True,
        )
    except OSError as e:
        raise AdapterError(f"cannot run {command[0]}: {e}") from e
    if proc.returncode != 0:
        raise AdapterError(f"{command[0]} exited {proc.returncode}: {proc.stderr.strip()}")
    try:
        data = json.loads(_strip_fence(proc.stdout))
    except ValueError as e:
        raise AdapterError(f"{command[0]} reply is not JSON: {e}") from e
    return validate(data)
