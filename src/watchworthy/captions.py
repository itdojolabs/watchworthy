"""Reading WebVTT captions and formatting timestamps."""

import re
from dataclasses import dataclass
from pathlib import Path

_TIMING = re.compile(r"^(\d+):(\d{2}):(\d{2}(?:\.\d+)?) --> (\d+):(\d{2}):(\d{2}(?:\.\d+)?)")


@dataclass(frozen=True)
class Cue:
    start: float
    end: float
    text: str


def _seconds(h: str, m: str, s: str) -> float:
    return int(h) * 3600 + int(m) * 60 + float(s)


def parse_vtt(path) -> list[Cue]:
    """Read a WebVTT file as yt-dlp saves it; each cue's lines are joined with one space."""
    cues = []
    for block in Path(path).read_text(encoding="utf-8").replace("\r\n", "\n").split("\n\n"):
        lines = block.strip("\n").split("\n")
        for i, line in enumerate(lines):
            m = _TIMING.match(line)
            if m:
                text = " ".join(l.strip() for l in lines[i + 1:] if l.strip())
                cues.append(Cue(_seconds(*m.group(1, 2, 3)), _seconds(*m.group(4, 5, 6)), text))
                break
    return cues


def video_name(path) -> str:
    """`<dir>/<name>.en.vtt` gives `<name>`."""
    name = Path(path).name
    return name.removesuffix(".vtt").removesuffix(".en")


def captions_text(cues) -> str:
    return " ".join(cue.text for cue in cues)


def format_timestamp(seconds: float) -> str:
    """Round to the nearest second; `M:SS`, or `H:MM:SS` from one hour on."""
    total = int(seconds + 0.5)
    h, rest = divmod(total, 3600)
    m, s = divmod(rest, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"
