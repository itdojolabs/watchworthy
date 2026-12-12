"""Locating things the digest mentions in the captions."""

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
