"""Rendering the digest as Markdown."""

from watchworthy.captions import format_timestamp
from watchworthy.digest import Digest, reason_line
from watchworthy.locate import LABELS

UNVERIFIED_NOTE = "Unverified means nobody checked it. It does not mean it is probably fine."


def render(d: Digest) -> str:
    chaff = (
        "unknown (no SponsorBlock segments)" if d.chaff_ratio is None else f"{d.chaff_ratio}%"
    )
    verdict = d.verdict
    if verdict == "Jump to":
        verdict += " " + ", ".join(format_timestamp(t) for t in d.jump_to)
    lines = [
        f"# {d.name}",
        "",
        f"TL;DR: {d.tldr if d.tldr is not None else 'unavailable'}",
        "",
        f"Chaff ratio: {chaff}",
        f"Verdict: {verdict}",
        reason_line(d),
        "",
        "## Exact strings",
    ]
    exact = sorted(d.exact_strings, key=lambda e: e[1])
    lines += [f"- `{s}` {format_timestamp(t)}" for s, t in exact] or ["- none"]
    lines += ["", "## Claims"]
    for label in LABELS:
        lines.append(f"### {label}")
        if label == "Unverified":
            lines.append(UNVERIFIED_NOTE)
        mine = sorted((c for c in d.claims if c.label == label), key=lambda c: c.start)
        lines += [f'- {format_timestamp(c.start)} "{c.quote}"' for c in mine] or ["- none"]
    return "\n".join(lines) + "\n"
