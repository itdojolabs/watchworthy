import json
from pathlib import Path

import pytest

from watchworthy.adapters.fake import FakeAdapter
from watchworthy.captions import format_timestamp, parse_vtt
from watchworthy.pipeline import make_digest
from watchworthy.render import render
from watchworthy.sponsorblock import load_sponsorblock

ROOT = Path(__file__).resolve().parent.parent
CORPUS = ROOT / "corpus"
PLANTED = json.loads((CORPUS / "planted.json").read_text(encoding="utf-8"))
MAIN = "i-tested-every-ai-coding-agent"
CLEAN = [n for n, v in PLANTED.items() if v["style"] == "clean"]


def vtt(name):
    return CORPUS / f"{name}.en.vtt"


def outside(name, t):
    sb = load_sponsorblock(vtt(name))
    return sb is None or not any(a <= t < b for a, b in sb.segments)


def recorded_adapter():
    return FakeAdapter(recorded_dir=str(ROOT / "tests" / "recorded"))


def main_digest():
    return make_digest(vtt(MAIN), recorded_adapter())


def response(**kw):
    base = {"tldr": "x", "exact_strings": [], "claims": [], "verdict": "Watch", "jump_to": []}
    base.update(kw)
    return base


def test_adapter_gets_only_cut_captions():
    adapter = recorded_adapter()
    make_digest(vtt(MAIN), adapter)
    sb = load_sponsorblock(vtt(MAIN))
    for cue in parse_vtt(vtt(MAIN)):
        if any(a <= cue.start < b for a, b in sb.segments) and cue.text:
            assert cue.text not in adapter.received
    assert "burrow.example.com/shipfast" not in adapter.received


def test_one_character_off_string_dropped():
    out = render(main_digest())
    assert "- `quill run --lock-tests` 31:02" in out.splitlines()
    for line in out.splitlines():
        assert "--lock-test " not in line and "--lock-test`" not in line


def test_exact_strings_against_planted():
    for name in PLANTED:
        planted = PLANTED[name]["exact_strings"]
        adapter = FakeAdapter.from_response(
            response(exact_strings=[e["text"] for e in planted])
        )
        d = make_digest(vtt(name), adapter)
        raw = " ".join(c.text for c in parse_vtt(vtt(name)))
        wanted = {}
        for e in planted:
            if outside(name, e["t"]) and e["text"] in raw:
                wanted.setdefault(e["text"], []).append(e["t"])
        if PLANTED[name]["style"] == "clean":
            assert {e["text"] for e in planted if outside(name, e["t"])} == set(wanted)
        got = dict(d.exact_strings)
        assert len(got) == len(d.exact_strings)
        assert set(got) == set(wanted), name
        for text, ts in wanted.items():
            cues_with = [c for c in parse_vtt(vtt(name)) if text in c.text]
            if len(ts) == 1 and len(cues_with) == 1:
                assert abs(got[text] - ts[0]) < 2, (name, text)
            else:
                assert got[text] <= min(ts) + 2, (name, text)


def test_opinion_at_1602_and_no_sponsor_claim():
    out = render(main_digest())
    lines = out.splitlines()
    i = lines.index("### Opinion")
    assert any(
        l == '- 16:02 "Quill scores 20 points higher on every benchmark"' for l in lines[i:]
    )
    sb = load_sponsorblock(vtt(MAIN))
    for c in main_digest().claims:
        assert not any(a <= c.start < b for a, b in sb.segments)
    assert "Burrow connects in under a second" not in out


@pytest.mark.parametrize("name", CLEAN)
def test_claims_against_planted(name):
    planted = PLANTED[name]["claims"]
    adapter = FakeAdapter.from_response(
        response(claims=[{"label": c["label"], "quote": c["text"]} for c in planted])
    )
    d = make_digest(vtt(name), adapter)
    wanted = sorted(
        (c["t"], c["label"], c["text"]) for c in planted if outside(name, c["t"])
    )
    got = sorted((c.start, c.label, c.quote) for c in d.claims)
    assert [(l, q) for _, l, q in got] == [(l, q) for _, l, q in wanted]
    for (s, _, _), (t, _, _) in zip(got, wanted):
        assert abs(s - t) < 2


def test_no_sponsorblock_tollgate_promotional():
    name = "agents-in-production-ep-112"
    assert load_sponsorblock(vtt(name)) is None
    planted = PLANTED[name]["claims"]
    adapter = FakeAdapter.from_response(
        response(claims=[{"label": c["label"], "quote": c["text"]} for c in planted])
    )
    out = render(make_digest(vtt(name), adapter))
    lines = out.splitlines()
    i = lines.index("### Promotional")
    section = lines[i : lines.index("### Unverified")]
    assert any("Tollgate sits between your coding agent" in l for l in section)


def test_reason_line():
    out = render(main_digest())
    assert (
        "Reason: 11 exact strings; claims: 8 Opinion, 4 Anecdote, 1 Promotional, "
        "8 Unverified; chaff ratio 14%"
    ) in out.splitlines()


def test_full_digest_matches_expected():
    expected = (ROOT / "tests" / "expected" / f"{MAIN}.md").read_text(encoding="utf-8")
    assert render(main_digest()).splitlines() == expected.splitlines(), render(main_digest())
