"""Assembling the digest from the model's response and the captions."""

from dataclasses import dataclass, field

from watchworthy.captions import Cue
from watchworthy.locate import LABELS, Claim, find_claims, find_exact_strings, find_quote


@dataclass
class Digest:
    name: str
    tldr: str | None
    chaff_ratio: int | None
    verdict: str
    jump_to: list[float] = field(default_factory=list)
    exact_strings: list[tuple[str, float]] = field(default_factory=list)
    claims: list[Claim] = field(default_factory=list)


def build_digest(name: str, response: dict, cut_cues: list[Cue], chaff_ratio: int | None) -> Digest:
    claims = find_claims(response.get("claims") or [], cut_cues)
    exact = find_exact_strings(response.get("exact_strings") or [], cut_cues)

    tldr = response.get("tldr")
    if not isinstance(tldr, str) or any(c.quote in tldr for c in claims):
        tldr = None

    verdict = response.get("verdict")
    jump_to: list[float] = []
    if verdict == "Jump to":
        for quote in response.get("jump_to") or []:
            start = find_quote(quote, cut_cues) if isinstance(quote, str) else None
            if start is not None and start not in jump_to:
                jump_to.append(start)
        jump_to.sort()
        if not jump_to:
            verdict = "Watch"
    elif verdict != "Skip":
        verdict = "Watch"

    return Digest(name, tldr, chaff_ratio, verdict, jump_to, exact, claims)


def reason_line(d: Digest) -> str:
    counts = ", ".join(f"{sum(c.label == l for c in d.claims)} {l}" for l in LABELS)
    chaff = "unknown" if d.chaff_ratio is None else f"{d.chaff_ratio}%"
    return f"Reason: {len(d.exact_strings)} exact strings; claims: {counts}; chaff ratio {chaff}"
