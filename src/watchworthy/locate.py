"""Locating things the digest mentions in the captions."""

from bisect import bisect_right
from dataclasses import dataclass

from watchworthy.captions import Cue


def _word(ch: str) -> bool:
    return ch.isalnum() or ch in "_-"


def _occurs(cand: str, text: str) -> bool:
    """Verbatim, and not just the front or back of a longer token (`--lock-test` in `--lock-tests`)."""
    start = text.find(cand)
    while start != -1:
        end = start + len(cand)
        before_ok = start == 0 or not (_word(cand[0]) and _word(text[start - 1]))
        after_ok = end == len(text) or not (_word(cand[-1]) and _word(text[end]))
        if before_ok and after_ok:
            return True
        start = text.find(cand, start + 1)
    return False


def find_exact_strings(candidates: list[str], cues: list[Cue]) -> list[tuple[str, float]]:
    """Candidates found verbatim in a single cue, with that cue's start, in timestamp order."""
    found = []
    for cand in dict.fromkeys(candidates):
        if not cand:
            continue
        for cue in cues:
            if _occurs(cand, cue.text):
                found.append((cand, cue.start))
                break
    return sorted(found, key=lambda f: f[1])


LABELS = ("Opinion", "Anecdote", "Promotional", "Unverified")


@dataclass(frozen=True)
class Claim:
    label: str
    quote: str
    start: float


def find_quote(quote: str, cues: list[Cue]) -> float | None:
    """Start of the cue where the quote begins, searching the cue texts joined with one space."""
    if not quote:
        return None
    starts, pos = [], 0
    for cue in cues:
        starts.append(pos)
        pos += len(cue.text) + 1
    at = " ".join(cue.text for cue in cues).find(quote)
    if at == -1:
        return None
    return cues[bisect_right(starts, at) - 1].start


def find_claims(claims: list[dict], cues: list[Cue]) -> list[Claim]:
    """Claims with a known label and a verbatim quote, in timestamp order."""
    kept = []
    for c in claims:
        label, quote = c.get("label"), c.get("quote")
        if label not in LABELS or not isinstance(quote, str):
            continue
        start = find_quote(quote, cues)
        if start is not None:
            kept.append(Claim(label, quote, start))
    return sorted(kept, key=lambda k: k.start)
