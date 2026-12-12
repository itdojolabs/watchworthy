import subprocess
from pathlib import Path

import pytest

from watchworthy import captions

ROOT = Path(__file__).resolve().parent.parent
I_TESTED = ROOT / "corpus" / "i-tested-every-ai-coding-agent.en.vtt"


@pytest.mark.parametrize(
    "seconds, expected",
    [(1861.624, "31:02"), (962.114, "16:02"), (5.0, "0:05"), (3600.0, "1:00:00")],
)
def test_format_timestamp(seconds, expected):
    assert captions.format_timestamp(seconds) == expected


def test_parse_vtt_reads_every_cue():
    cues = captions.parse_vtt(I_TESTED)
    assert len(cues) == 767
    assert cues[0].start == 1.0
    assert cues[0].text.startswith("Ship it fast, ship it right")


def test_cue_lines_are_joined_with_one_space(tmp_path):
    vtt = tmp_path / "two.en.vtt"
    vtt.write_text(
        "WEBVTT\nKind: captions\nLanguage: en\n\n"
        "00:00:01.000 --> 00:00:02.500\nfirst line\nsecond line\n\n"
        "01:00:00.250 --> 01:00:03.000 align:start position:0%\nlater\n"
    )
    cues = captions.parse_vtt(vtt)
    assert cues == [
        captions.Cue(1.0, 2.5, "first line second line"),
        captions.Cue(3600.25, 3603.0, "later"),
    ]
    assert captions.captions_text(cues) == "first line second line later"


def test_video_name():
    assert captions.video_name("corpus/i-tested-every-ai-coding-agent.en.vtt") == (
        "i-tested-every-ai-coding-agent"
    )


def test_gitignore_covers_tool_folders():
    lines = (ROOT / ".gitignore").read_text().split()
    for entry in (".venv/", ".pytest_cache/", "data/", "__pycache__/"):
        assert entry in lines
    status = subprocess.run(
        ["git", "status", "--porcelain", "--untracked-files=all"],
        cwd=ROOT, capture_output=True, text=True, check=True,
    ).stdout
    assert ".venv/" not in status
    assert ".pytest_cache/" not in status
