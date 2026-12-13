"""Turn a captions file and its SponsorBlock segments into the transcript Claude reads.

Everything here is deterministic: no model is involved, so the sponsor time,
the stretches shown only on screen and the text of the transcript are facts
the digest can be checked against.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path

# Speech in captions never pauses this long; a longer silence means the
# video is showing something without saying it.
SCREEN_GAP_SECONDS = 6.0
# Start a new transcript paragraph after this much speech.
PARAGRAPH_SECONDS = 30.0

TIMING = re.compile(r"(\d+):(\d\d):(\d\d)\.(\d{3})\s+-->\s+(\d+):(\d\d):(\d\d)\.(\d{3})")
VOICE = re.compile(r"<v\s+([^>]+)>")
TAG = re.compile(r"<[^>]+>")


@dataclass
class Cue:
    start: float
    end: float
    text: str
    speaker: str = ""


@dataclass
class Segment:
    category: str
    start: float
    end: float


@dataclass
class Gap:
    start: float
    end: float

    @property
    def seconds(self) -> float:
        return self.end - self.start


@dataclass
class Prepared:
    """What watchworthy knows about a video before asking Claude anything."""

    duration: float
    transcript: str  # timestamped text Claude reads, skipped segments replaced by markers
    kept_text: str  # the spoken words that were kept, for checking exact strings
    segments: list[Segment] = field(default_factory=list)
    gaps: list[Gap] = field(default_factory=list)
    auto_captions: bool = False

    @property
    def skipped_seconds(self) -> float:
        return sum(end - start for start, end in merge(self.segments))


def clock(seconds: float) -> str:
    s = int(seconds)
    return f"{s // 3600}:{s // 60 % 60:02}:{s % 60:02}" if s >= 3600 else f"{s // 60}:{s % 60:02}"


def parse_vtt(text: str) -> list[Cue]:
    cues: list[Cue] = []
    for block in re.split(r"\n\s*\n", text.replace("\r\n", "\n")):
        lines = block.strip().splitlines()
        for i, line in enumerate(lines):
            m = TIMING.search(line)
            if not m:
                continue
            g = [int(x) for x in m.groups()]
            start = g[0] * 3600 + g[1] * 60 + g[2] + g[3] / 1000
            end = g[4] * 3600 + g[5] * 60 + g[6] + g[7] / 1000
            raw = " ".join(lines[i + 1:])
            voice = VOICE.search(raw)
            words = " ".join(TAG.sub("", raw).split())
            if words:
                cues.append(Cue(start, end, words, voice.group(1).strip() if voice else ""))
            break
    return dedupe_rolling(cues)


def dedupe_rolling(cues: list[Cue]) -> list[Cue]:
    """YouTube auto-captions repeat the previous line at the start of each cue; drop the repeat."""
    out: list[Cue] = []
    for cue in cues:
        if out and cue.text == out[-1].text:
            out[-1].end = max(out[-1].end, cue.end)
            continue
        if out and cue.text.startswith(out[-1].text + " "):
            cue = Cue(cue.start, cue.end, cue.text[len(out[-1].text) + 1:], cue.speaker)
        out.append(cue)
    return out


def load_sponsorblock(path: Path | None) -> tuple[list[Segment], float | None]:
    """Segments as SponsorBlock's skipSegments API returns them, and the video duration it reports."""
    if path is None or not path.exists():
        return [], None
    data = json.loads(path.read_text())
    segments = [Segment(s["category"], float(s["segment"][0]), float(s["segment"][1])) for s in data]
    durations = [float(s["videoDuration"]) for s in data if s.get("videoDuration")]
    return sorted(segments, key=lambda s: s.start), (max(durations) if durations else None)


def merge(segments: list[Segment]) -> list[tuple[float, float]]:
    merged: list[list[float]] = []
    for seg in sorted(segments, key=lambda s: s.start):
        if merged and seg.start <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], seg.end)
        else:
            merged.append([seg.start, seg.end])
    return [(a, b) for a, b in merged]


def looks_auto(cues: list[Cue]) -> bool:
    """Auto-captions come all lowercase with almost no punctuation."""
    text = " ".join(c.text for c in cues[:200])
    letters = [ch for ch in text if ch.isalpha()]
    if not letters:
        return False
    upper = sum(ch.isupper() for ch in letters) / len(letters)
    punct = sum(text.count(p) for p in ",?!") / max(1, len(text.split()))
    return upper < 0.01 and punct < 0.01


def prepare(cues: list[Cue], segments: list[Segment], duration: float | None = None) -> Prepared:
    if not cues:
        raise ValueError("the captions file has no captions in it")
    duration = duration or cues[-1].end
    skipped = merge(segments)

    def skip_for(cue: Cue) -> tuple[float, float] | None:
        middle = (cue.start + cue.end) / 2
        return next(((a, b) for a, b in skipped if a <= middle < b), None)

    gaps = [Gap(a.end, b.start) for a, b in zip(cues, cues[1:]) if b.start - a.end >= SCREEN_GAP_SECONDS]
    gap_at = {round(g.start, 3): g for g in gaps}

    lines: list[str] = []
    kept: list[str] = []
    para: list[str] = []
    para_start = para_speaker = None
    marked: set[tuple[float, float]] = set()

    def flush():
        nonlocal para, para_start
        if para:
            who = f" {para_speaker}:" if para_speaker else ""
            lines.append(f"[{clock(para_start)}]{who} {' '.join(para)}")
        para, para_start = [], None

    for cue in cues:
        span = skip_for(cue)
        if span:
            if span not in marked:
                flush()
                cats = sorted({s.category for s in segments if s.start < span[1] and s.end > span[0]})
                lines.append(f"[{clock(span[0])}-{clock(span[1])}] (skipped: {', '.join(cats)}"
                             f" marked by SponsorBlock, {round(span[1] - span[0])} s)")
                marked.add(span)
            continue
        if para and (cue.speaker != para_speaker or cue.start - para_start >= PARAGRAPH_SECONDS):
            flush()
        if para_start is None:
            para_start, para_speaker = cue.start, cue.speaker
        para.append(cue.text)
        kept.append(cue.text)
        gap = gap_at.get(round(cue.end, 3))
        if gap:
            flush()
            lines.append(f"[{clock(gap.start)}-{clock(gap.end)}] (no speech for {round(gap.seconds)} s:"
                         " something is probably shown on screen only)")
    flush()
    return Prepared(duration, "\n".join(lines), " ".join(kept), segments, gaps, looks_auto(cues))


def load(captions: Path, sponsorblock: Path | None) -> Prepared:
    cues = parse_vtt(captions.read_text(encoding="utf-8"))
    segments, duration = load_sponsorblock(sponsorblock)
    return prepare(cues, segments, duration)


def sidecar(captions: Path) -> Path:
    """corpus/foo.en.vtt -> corpus/foo.sponsorblock.json"""
    stem = captions.name
    for suffix in (".vtt", ".en", ".en-orig"):
        stem = stem.removesuffix(suffix)
    return captions.with_name(f"{stem}.sponsorblock.json")
