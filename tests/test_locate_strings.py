from pathlib import Path

from watchworthy.captions import Cue, format_timestamp, parse_vtt
from watchworthy.locate import find_exact_strings
from watchworthy.sponsorblock import cut, load_sponsorblock

VTT = Path(__file__).resolve().parent.parent / "corpus" / "i-tested-every-ai-coding-agent.en.vtt"


def cut_cues():
    return cut(parse_vtt(VTT), load_sponsorblock(VTT))


def test_verbatim_only_and_first_cue_once():
    cues = [Cue(1.5, 2, "run a b"), Cue(3, 4, "x a b"), Cue(5, 6, "a B")]
    assert find_exact_strings(["a b", "a  b", "zzz", "B"], cues) == [("a b", 1.5), ("B", 5)]


def test_no_match_across_cues():
    assert find_exact_strings(["a b"], [Cue(0, 1, "a"), Cue(1, 2, "b")]) == []


def test_lock_tests():
    r = find_exact_strings(["quill run --lock-tests", "quill run --lock-test"], cut_cues())
    assert [s for s, _ in r] == ["quill run --lock-tests"]
    assert format_timestamp(r[0][1]) == "31:02"


def test_sponsor_only_dropped():
    assert find_exact_strings(["burrow.example.com/shipfast"], cut_cues()) == []
