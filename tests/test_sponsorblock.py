import json
from pathlib import Path

import pytest

from watchworthy import captions, sponsorblock

ROOT = Path(__file__).resolve().parent.parent
CORPUS = ROOT / "corpus"
PLANTED = json.loads((CORPUS / "planted.json").read_text())


def vtt(name):
    return CORPUS / f"{name}.en.vtt"


@pytest.mark.parametrize(
    "name, ratio",
    [
        ("i-tested-every-ai-coding-agent", 14),
        ("atlas-5-changes-everything", 18),
        ("test-runner-your-agent-cannot-argue-with", 9),
        ("why-benchmark-scores-lie", 14),
        ("agents-in-production-ep-112", None),
    ],
)
def test_chaff_ratio_for_the_corpus(name, ratio):
    sb = sponsorblock.load_sponsorblock(vtt(name))
    assert sponsorblock.chaff_ratio(sb) == ratio
    if sb is not None:
        assert sponsorblock.chaff_seconds(sb) == pytest.approx(
            PLANTED[name]["sponsorblock_seconds"], abs=0.01
        )


def test_overlapping_segments_count_once_and_every_category_counts(tmp_path):
    (tmp_path / "v.sponsorblock.json").write_text(json.dumps([
        {"category": "sponsor", "actionType": "skip", "segment": [10.0, 30.0], "videoDuration": 200.0},
        {"category": "filler", "actionType": "mute", "segment": [20.0, 40.0], "videoDuration": 200.0},
        {"category": "outro", "actionType": "full", "segment": [150.0, 160.0], "videoDuration": 200.0},
    ]))
    sb = sponsorblock.load_sponsorblock(tmp_path / "v.en.vtt")
    assert sponsorblock.chaff_seconds(sb) == pytest.approx(40.0)
    assert sponsorblock.chaff_ratio(sb) == 20


def test_no_file_or_empty_list_is_unknown_never_zero(tmp_path):
    assert sponsorblock.load_sponsorblock(tmp_path / "missing.en.vtt") is None
    assert sponsorblock.chaff_ratio(None) is None
    (tmp_path / "empty.sponsorblock.json").write_text("[]")
    sb = sponsorblock.load_sponsorblock(tmp_path / "empty.en.vtt")
    assert sponsorblock.chaff_ratio(sb) is None


def test_cut_removes_cues_starting_inside_a_segment():
    cues = [
        captions.Cue(5.0, 10.0, "before"),
        captions.Cue(10.0, 12.0, "at start"),
        captions.Cue(19.9, 21.0, "inside"),
        captions.Cue(20.0, 22.0, "at end"),
    ]
    sb = sponsorblock.SponsorBlock([(10.0, 20.0)], 100.0)
    assert [c.text for c in sponsorblock.cut(cues, sb)] == ["before", "at end"]
    assert sponsorblock.cut(cues, None) == cues


def test_cut_captions_of_i_tested_drop_the_sponsor_read():
    path = vtt("i-tested-every-ai-coding-agent")
    cues = captions.parse_vtt(path)
    assert any("burrow.example.com/shipfast" in c.text for c in cues)
    cut = sponsorblock.cut(cues, sponsorblock.load_sponsorblock(path))
    assert not any("burrow.example.com/shipfast" in c.text for c in cut)


def test_invalid_json_raises_an_error_naming_the_file(tmp_path):
    bad = tmp_path / "bad.sponsorblock.json"
    bad.write_text("{not json")
    with pytest.raises(sponsorblock.SponsorBlockError) as err:
        sponsorblock.load_sponsorblock(tmp_path / "bad.en.vtt")
    assert str(bad) in str(err.value)
