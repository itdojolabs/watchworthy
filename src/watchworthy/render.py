"""Print a digest for a terminal."""

from __future__ import annotations

from .captions import Prepared, clock
from .digest import worth_minutes

VERDICTS = {"watch": "WATCH IT", "watch_parts": "WATCH PARTS", "skip": "SKIP IT"}


def render(digest: dict, prepared: Prepared, title: str) -> str:
    out: list[str] = []
    add = out.append
    length = prepared.duration / 60
    skipped = prepared.skipped_seconds / 60
    add(f"# {title}")
    add("")
    add(f"{VERDICTS[digest['verdict']]}: {digest['verdict_reason']}")
    add("")
    add(digest["one_line"])
    add("")
    time = f"{length:.0f} min long"
    if prepared.segments:
        time += f", {skipped:.0f} min of it sponsor reads, intros and the like (SponsorBlock)"
    else:
        time += ", no SponsorBlock data (sponsor reads may be counted in)"
    time += f". Worth your time: about {worth_minutes(digest, prepared):.0f} min."
    add(time)

    if digest["watch_parts"]:
        add("")
        add("## Watch these parts")
        for p in digest["watch_parts"]:
            add(f"- {clock(p['start'])}-{clock(p['end'])}  {p['why']}")

    if digest["takeaways"]:
        add("")
        add("## What it says")
        for t in digest["takeaways"]:
            add(f"- [{clock(t['t'])}] {t['point']}")

    if digest["exact_strings"]:
        add("")
        add("## Exact strings (copy these, not your memory)")
        for s in digest["exact_strings"]:
            flag = {
                "exact": "",
                "case": "  ! capitals differ from the captions",
                "missing": "  ! NOT in the captions word for word: check the video before copying",
            }.get(s.get("verbatim", "exact"), "")
            add(f"- [{clock(s['t'])}] `{s['text']}`  {s['context']}{flag}")

    if digest["claims"]:
        add("")
        add("## Claims, and how much to trust them")
        width = max(len(c["label"]) for c in digest["claims"])
        order = {"Demonstrated": 0, "Unverified": 1, "Opinion": 2, "Anecdote": 3, "Promotional": 4}
        for c in sorted(digest["claims"], key=lambda c: (order.get(c["label"], 9), c["t"])):
            note = f" ({c['note']})" if c["note"] else ""
            add(f"- {c['label']:<{width}}  [{clock(c['t'])}] {c['claim']}{note}")

    if digest["screen_only"]:
        add("")
        add("## Only on screen (the captions cannot tell you)")
        for s in digest["screen_only"]:
            add(f"- [{clock(s['t'])}] {s['probably_shows']}")

    if prepared.auto_captions:
        add("")
        add("Note: these were auto-captions, so names and strings may be misheard.")
    return "\n".join(out) + "\n"
