from watchworthy.captions import Cue
from watchworthy.digest import build_digest, reason_line
from watchworthy.locate import Claim

CUES = [
    Cue(0, 5, "welcome to the show"),
    Cue(65, 70, "this tool is great"),
    Cue(130, 135, "buy my course now"),
]


def resp(**kw):
    base = {"tldr": "A review.", "exact_strings": [], "claims": [], "verdict": "Watch", "jump_to": []}
    base.update(kw)
    return base


def test_tldr_kept():
    d = build_digest("v", resp(), CUES, 10)
    assert d.tldr == "A review."
    assert d.chaff_ratio == 10


def test_tldr_dropped_when_it_contains_claim_quote():
    r = resp(tldr="He says this tool is great.", claims=[{"label": "Opinion", "quote": "this tool is great"}])
    d = build_digest("v", r, CUES, 10)
    assert d.tldr is None
    assert len(d.claims) == 1 and d.verdict == "Watch"


def test_tldr_kept_when_claim_not_accepted():
    r = resp(tldr="He says nonsense.", claims=[{"label": "Opinion", "quote": "nonsense"}])
    assert build_digest("v", r, CUES, None).tldr == "He says nonsense."


def test_verdicts():
    assert build_digest("v", resp(verdict="Skip"), CUES, 1).verdict == "Skip"
    assert build_digest("v", resp(verdict="bogus"), CUES, 1).verdict == "Watch"


def test_jump_to():
    r = resp(verdict="Jump to", jump_to=["buy my course", "missing quote", "this tool"])
    d = build_digest("v", r, CUES, 1)
    assert d.verdict == "Jump to"
    assert d.jump_to == [130, 65] or d.jump_to == [65, 130]


def test_jump_to_none_found_becomes_watch():
    d = build_digest("v", resp(verdict="Jump to", jump_to=["nope"]), CUES, 1)
    assert d.verdict == "Watch"
    assert d.jump_to == []


def test_reason_line():
    d = build_digest("v", resp(exact_strings=["x"]), CUES, 14)
    d.exact_strings = [("a", 0.0)] * 11
    d.claims = (
        [Claim("Opinion", "q", 0)] * 8
        + [Claim("Anecdote", "q", 0)] * 4
        + [Claim("Promotional", "q", 0)]
        + [Claim("Unverified", "q", 0)] * 8
    )
    assert reason_line(d) == (
        "Reason: 11 exact strings; claims: 8 Opinion, 4 Anecdote, 1 Promotional, 8 Unverified; chaff ratio 14%"
    )
    d.chaff_ratio = None
    assert reason_line(d).endswith("; chaff ratio unknown")
