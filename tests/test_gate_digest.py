"""Gate: digest.check, user_message and worth_minutes hold on every planted video."""

import copy
import re

import pytest

from planted_digest import CORPUS, _planted, _segments, planted_digest, prepared
from watchworthy import digest

PLANTED = _planted()
SLUGS = sorted(PLANTED)
AUTO = [s for s in SLUGS if PLANTED[s]["style"] == "auto"]


def inside(slug, t):
    return any(a <= t <= b for a, b in _segments(slug))


def spoken(e):
    return e.get("heard", e["text"])


def bump(text):
    """Change the last letter or digit to the next one (9 to 0, z to a)."""
    i = max(i for i, c in enumerate(text) if c.isalnum())
    c = text[i]
    n = {"9": "0", "z": "a", "Z": "A"}.get(c, chr(ord(c) + 1))
    return text[:i] + n + text[i + 1:]


def item(text, t=0):
    return {"t": t, "text": text, "context": "c"}


def checked(slug, texts):
    d = planted_digest(slug)
    d["exact_strings"] = [item(x) for x in texts]
    return digest.check(d, prepared(slug))["exact_strings"]


@pytest.mark.parametrize("slug", SLUGS)
def test_planted_strings_are_exact(slug):
    d = digest.check(planted_digest(slug), prepared(slug))
    allowed = {"exact", "case"} if slug in AUTO else {"exact"}
    assert d["exact_strings"]
    for e in d["exact_strings"]:
        assert e["verbatim"] in allowed, e


@pytest.mark.parametrize("slug", SLUGS)
def test_altered_strings_are_missing(slug):
    texts = [spoken(e) for e in PLANTED[slug]["exact_strings"] if not inside(slug, e["t"])]
    assert texts
    for make in (bump, lambda s: s + "x"):
        for text, e in zip(texts, checked(slug, [make(t) for t in texts])):
            assert e["verbatim"] == "missing", (text, e)


@pytest.mark.parametrize("slug", AUTO)
def test_misheard_text_is_not_exact(slug):
    raw = (CORPUS / f"{slug}.en.vtt").read_text().lower()
    diff = [e for e in PLANTED[slug]["exact_strings"] if e["text"] != spoken(e)]
    assert diff
    result = {e["text"]: r["verbatim"] for e, r in zip(diff, checked(slug, [e["text"] for e in diff]))}
    for text, v in result.items():
        assert v != "exact", text
        if text.lower() not in raw:
            assert v == "missing", text
    assert result["pass@1"] == "missing"
    assert result["SWE-Lite"] == "case"


@pytest.mark.parametrize("slug", SLUGS)
def test_sponsor_strings_are_missing(slug):
    sponsored = [e for e in PLANTED[slug]["exact_strings"] if inside(slug, e["t"])]
    if not sponsored:
        pytest.skip("no planted string inside a SponsorBlock segment")
    d = planted_digest(slug)
    d["exact_strings"] = [item(spoken(e), e["t"]) for e in sponsored]
    for e in digest.check(d, prepared(slug))["exact_strings"]:
        assert e["verbatim"] == "missing", e


def test_some_video_plants_a_sponsor_string():
    assert any(inside(s, e["t"]) for s in SLUGS for e in PLANTED[s]["exact_strings"])


@pytest.mark.parametrize("slug", SLUGS)
def test_screen_only_is_filled_and_sorted(slug):
    d = planted_digest(slug)
    d["screen_only"] = []
    out = digest.check(d, prepared(slug))["screen_only"]
    ts = [s["t"] for s in out]
    assert ts == sorted(ts)
    for stretch in PLANTED[slug]["screen_only"]:
        assert any(abs(t - stretch["t"]) <= 15 for t in ts), stretch


@pytest.mark.parametrize("slug", SLUGS)
def test_times_are_clamped(slug):
    p = prepared(slug)
    for bad in (-5, int(p.duration) + 100):
        d = planted_digest(slug)
        for group in ("claims", "takeaways", "exact_strings"):
            assert d[group]
            for x in d[group]:
                x["t"] = bad
        d = digest.check(d, p)
        for group in ("claims", "takeaways", "exact_strings"):
            for x in d[group]:
                assert 0 <= x["t"] <= p.duration


@pytest.mark.parametrize("slug", SLUGS)
def test_user_message(slug):
    p = prepared(slug)
    msg = digest.user_message(p, "A title", None)
    assert p.transcript in msg
    words = {w.lower() for e in PLANTED[slug]["exact_strings"] if inside(slug, e["t"])
             for text in (e["text"], spoken(e)) for w in re.findall(r"\w+", text)}
    # Words the speaker also says outside the sponsor read ("com", "model", "20") may stay.
    words = {w for w in words if not w.isdigit()}  # digits collide with timestamps
    words -= set(re.findall(r"\w+", p.kept_text.lower()))
    present = set(re.findall(r"\w+", msg.lower()))
    assert not words & present, words & present
    if p.segments:
        assert f"SponsorBlock marked {round(p.skipped_seconds)} s" in msg
    else:
        assert "No SponsorBlock segments" in msg


@pytest.mark.parametrize("slug", SLUGS)
def test_worth_minutes(slug):
    p = prepared(slug)
    assert digest.worth_minutes(planted_digest(slug, "skip"), p) == 0
    assert digest.worth_minutes(planted_digest(slug, "watch"), p) == pytest.approx(
        (p.duration - p.skipped_seconds) / 60)
    d = planted_digest(slug, "watch_parts")
    d["watch_parts"] = [{"start": 10, "end": 70, "why": "a"}, {"start": 100, "end": 220, "why": "b"}]
    assert digest.worth_minutes(d, p) == pytest.approx(3.0)
