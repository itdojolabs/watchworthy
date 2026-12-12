"""SponsorBlock segments, the chaff ratio and the cut captions."""

import json
from dataclasses import dataclass
from pathlib import Path

from watchworthy.captions import Cue, video_name


class SponsorBlockError(Exception):
    """The SponsorBlock file could not be read; the message names the file."""


@dataclass
class SponsorBlock:
    segments: list[tuple[float, float]]
    video_duration: float | None


def sponsorblock_path(captions_path) -> Path:
    path = Path(captions_path)
    return path.parent / f"{video_name(path)}.sponsorblock.json"


def load_sponsorblock(captions_path) -> SponsorBlock | None:
    """The SponsorBlock file beside the captions, or None if there is none."""
    path = sponsorblock_path(captions_path)
    if not path.exists():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        segments = [(float(s["segment"][0]), float(s["segment"][1])) for s in data]
        duration = float(data[0]["videoDuration"]) if data else None
    except (ValueError, TypeError, KeyError, IndexError) as exc:
        raise SponsorBlockError(f"{path}: not a valid SponsorBlock file ({exc})") from exc
    return SponsorBlock(segments, duration)


def chaff_seconds(sb: SponsorBlock) -> float:
    """Time covered by the segments, overlaps counted once."""
    total, end = 0.0, None
    for a, b in sorted(sb.segments):
        if end is None or a > end:
            total += b - a
            end = b
        elif b > end:
            total += b - end
            end = b
    return total


def chaff_ratio(sb: SponsorBlock | None) -> int | None:
    """Whole percent of the runtime that is chaff; None means unknown."""
    if sb is None or not sb.segments or not sb.video_duration:
        return None
    return int(100 * chaff_seconds(sb) / sb.video_duration + 0.5)


def cut(cues: list[Cue], sb: SponsorBlock | None) -> list[Cue]:
    """The captions without every cue whose start falls inside a segment."""
    if sb is None:
        return list(cues)
    return [c for c in cues if not any(a <= c.start < b for a, b in sb.segments)]
