from watchworthy.digest import Digest
from watchworthy.locate import Claim
from watchworthy.render import render


def make(**kw):
    base = dict(name="Vid", tldr="Short.", chaff_ratio=14, verdict="Watch")
    base.update(kw)
    return Digest(**base)


def test_full_digest():
    d = make(
        verdict="Jump to",
        jump_to=[962, 1862],
        exact_strings=[("--a", 5), ("b", 70)],
        claims=[
            Claim("Opinion", "I like it", 10),
            Claim("Unverified", "it is fast", 20),
            Claim("Unverified", "it is slow", 3700),
        ],
    )
    assert render(d) == "\n".join([
        "# Vid",
        "",
        "TL;DR: Short.",
        "",
        "Chaff ratio: 14%",
        "Verdict: Jump to 16:02, 31:02",
        "Reason: 2 exact strings; claims: 1 Opinion, 0 Anecdote, 0 Promotional, 2 Unverified; chaff ratio 14%",
        "",
        "## Exact strings",
        "- `--a` 0:05",
        "- `b` 1:10",
        "",
        "## Claims",
        "### Opinion",
        '- 0:10 "I like it"',
        "### Anecdote",
        "- none",
        "### Promotional",
        "- none",
        "### Unverified",
        "Unverified means nobody checked it. It does not mean it is probably fine.",
        '- 0:20 "it is fast"',
        '- 1:01:40 "it is slow"',
        "",
    ])


def test_timestamp_order_from_unsorted_input():
    d = make(
        exact_strings=[("late", 70), ("early", 5)],
        claims=[
            Claim("Unverified", "second", 3700),
            Claim("Unverified", "first", 20),
        ],
    )
    out = render(d)
    assert out.index("`early`") < out.index("`late`")
    assert out.index('"first"') < out.index('"second"')


def test_unknown_chaff_unavailable_tldr_empty():
    out = render(make(tldr=None, chaff_ratio=None, verdict="Skip"))
    assert "Chaff ratio: unknown (no SponsorBlock segments)\n" in out
    assert "0%" not in out
    assert "TL;DR: unavailable\n" in out
    assert "Verdict: Skip\n" in out
    assert "## Exact strings\n- none\n" in out
    assert "Unverified means nobody checked it. It does not mean it is probably fine." in out
    assert out.count("- none") == 5
