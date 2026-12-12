from pathlib import Path

from watchworthy.captions import Cue, format_timestamp, parse_vtt
from watchworthy.locate import LABELS, Claim, find_claims, find_quote
from watchworthy.sponsorblock import cut, load_sponsorblock

VTT = Path(__file__).resolve().parent.parent / "corpus" / "i-tested-every-ai-coding-agent.en.vtt"
QUOTE = "Quill scores 20 points higher on every benchmark"


def cut_cues():
    return cut(parse_vtt(VTT), load_sponsorblock(VTT))


def test_labels():
    assert LABELS == ("Opinion", "Anecdote", "Promotional", "Unverified")


def test_quote_across_cues_starts_at_first_cue():
    cues = [Cue(1, 2, "foo bar"), Cue(3, 4, "baz qux")]
    assert find_quote("bar baz", cues) == 1
    assert find_quote("baz qux", cues) == 3
    assert find_quote("bar  baz", cues) is None
    assert find_quote("nope", cues) is None


def test_keep_and_drop_and_order():
    cues = [Cue(1, 2, "foo bar"), Cue(3, 4, "baz qux")]
    got = find_claims(
        [
            {"label": "Anecdote", "quote": "baz"},
            {"label": "Verified", "quote": "foo"},
            {"label": "Opinion", "quote": "missing"},
            {"label": "Opinion", "quote": "foo"},
        ],
        cues,
    )
    assert got == [Claim("Opinion", "foo", 1), Claim("Anecdote", "baz", 3)]


def test_corpus_claim_kept_and_verified_dropped():
    got = find_claims([{"label": "Opinion", "quote": QUOTE}], cut_cues())
    assert len(got) == 1
    assert format_timestamp(got[0].start) == "16:02"
    assert find_claims([{"label": "Verified", "quote": QUOTE}], cut_cues()) == []


def test_sponsor_claim_dropped():
    q = "Burrow connects in under a second on basically every network I've tried it on"
    assert find_claims([{"label": "Promotional", "quote": q}], cut_cues()) == []
