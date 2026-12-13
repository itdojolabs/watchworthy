"""Gate: rendering a planted digest gives the same page every time.

To rewrite the golden files on purpose, run: UPDATE_GOLDEN=1 uv run pytest tests/test_gate_render.py
"""

import difflib
import os
import re
from pathlib import Path

import pytest

from planted_digest import _planted, planted_digest, prepared
from watchworthy import digest, render

PLANTED = _planted()
SLUGS = sorted(PLANTED)
AUTO = [s for s in SLUGS if PLANTED[s]["style"] == "auto"]
GOLDEN = Path(__file__).parent / "golden"
PREFIX = {"watch": "WATCH IT:", "watch_parts": "WATCH PARTS:", "skip": "SKIP IT:"}
MISSING = "NOT in the captions word for word"
CASE = "capitals differ"


def page(slug, verdict="watch_parts", d=None):
    p = prepared(slug)
    d = digest.check(d or planted_digest(slug, verdict), p)
    return render.render(d, p, PLANTED[slug]["title"]), d, p


def one_string(slug, text):
    d = planted_digest(slug)
    d["exact_strings"] = [{"t": 0, "text": text, "context": "c"}]
    return page(slug, d=d)


@pytest.mark.parametrize("slug", SLUGS)
def test_golden(slug):
    got = page(slug)[0]
    path = GOLDEN / f"{slug}.txt"
    if os.environ.get("UPDATE_GOLDEN"):
        path.write_text(got, newline="")
    want = path.read_bytes().decode()
    if got != want:
        diff = "".join(difflib.unified_diff(
            want.splitlines(True), got.splitlines(True), "golden", "rendered"))
        pytest.fail(f"render differs from {path.name}:\n{diff}")
    assert got.encode() == path.read_bytes()


@pytest.mark.parametrize("verdict", list(PREFIX))
@pytest.mark.parametrize("slug", SLUGS)
def test_verdict_and_worth(slug, verdict):
    text, d, p = page(slug, verdict)
    lines = text.splitlines()
    assert lines[0] == f"# {PLANTED[slug]['title']}"
    assert lines[2].startswith(PREFIX[verdict])
    if verdict == "skip":
        want = 0
    elif verdict == "watch":
        want = round((p.duration - p.skipped_seconds) / 60)
    else:
        want = round(sum(x["end"] - x["start"] for x in d["watch_parts"]) / 60)
    assert f"Worth your time: about {want} min." in text


def test_missing_and_case_and_exact_warnings():
    slug = AUTO[0]
    d = planted_digest(slug)
    good = d["exact_strings"][0]["text"]
    text, _, _ = one_string(slug, good)
    assert MISSING not in text and CASE not in text

    flipped = good.swapcase()
    text, d2, _ = one_string(slug, flipped)
    assert d2["exact_strings"][0]["verbatim"] == "case"
    line = next(l for l in text.splitlines() if flipped in l)
    assert CASE in line and MISSING not in line

    bad = good + "zzqx"
    text, d3, _ = one_string(slug, bad)
    assert d3["exact_strings"][0]["verbatim"] == "missing"
    line = next(l for l in text.splitlines() if bad in l)
    assert MISSING in line and CASE not in line


@pytest.mark.parametrize("slug", SLUGS)
def test_sponsorblock_and_auto_note(slug):
    text, _, p = page(slug)
    if p.segments:
        assert "(SponsorBlock)" in text
        assert "no SponsorBlock data" not in text
    else:
        assert "no SponsorBlock data" in text
    assert ("auto-captions" in text) == (slug in AUTO)


def test_exactly_one_video_lacks_sponsorblock():
    assert sum(not prepared(s).segments for s in SLUGS) == 1


def test_sections_only_when_non_empty():
    slug = SLUGS[0]
    d = planted_digest(slug)
    for k in ("watch_parts", "takeaways", "exact_strings", "claims", "screen_only"):
        d[k] = []
    text, _, _ = page(slug, d=d)
    assert "## " not in text
    keys = {"watch_parts": "## Watch these parts", "takeaways": "## What it says",
            "exact_strings": "## Exact strings", "claims": "## Claims",
            "screen_only": "## Only on screen"}
    for k, heading in keys.items():
        d = planted_digest(slug)
        if not d[k]:
            continue
        d[k] = []
        t = page(slug, d=d)[0]
        assert heading not in t
        others = sum(bool(planted_digest(slug)[o]) for o in keys if o != k)
        assert len(re.findall(r"^## ", t, re.M)) == others


@pytest.mark.parametrize("slug", SLUGS)
def test_exact_strings_in_backticks(slug):
    text, d, _ = page(slug)
    assert d["exact_strings"]
    for e in d["exact_strings"]:
        assert f"`{e['text']}`" in text
