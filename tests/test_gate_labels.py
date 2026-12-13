"""Gate: the claim labels stay the five the reader trusts."""

import pytest

from planted_digest import _planted, planted_digest, prepared, schema_errors
from watchworthy import digest, render
from watchworthy.captions import clock

PLANTED = _planted()
SLUGS = sorted(PLANTED)
FIVE = {"Demonstrated", "Unverified", "Opinion", "Anecdote", "Promotional"}
ORDER = ["Demonstrated", "Unverified", "Opinion", "Anecdote", "Promotional"]


def checked(slug):
    return digest.check(planted_digest(slug), prepared(slug))


def claim_lines(text):
    lines = text.splitlines()
    start = next(i for i, l in enumerate(lines) if l.startswith("## Claims"))
    out = []
    for l in lines[start + 1:]:
        if l.startswith("## ") or not l.strip():
            break
        out.append(l)
    return out


def test_labels_are_the_five():
    assert set(digest.LABELS) == FIVE
    assert len(digest.LABELS) == 5
    enum = digest.SCHEMA["properties"]["claims"]["items"]["properties"]["label"]["enum"]
    assert enum == digest.LABELS


def test_planted_labels_are_known():
    used = {c["label"] for p in PLANTED.values() for c in p["claims"]}
    assert used <= set(digest.LABELS), used - set(digest.LABELS)


@pytest.mark.parametrize("label", sorted(FIVE))
def test_system_prompt_defines_each_label(label):
    assert f"   - {label}:" in digest.SYSTEM


@pytest.mark.parametrize("slug", SLUGS)
def test_render_prints_each_claim_under_its_own_label(slug):
    d = checked(slug)
    lines = claim_lines(render.render(d, prepared(slug), "T"))
    assert len(lines) == len(d["claims"])
    for c in d["claims"]:
        where = f"[{clock(c['t'])}] {c['claim']}"
        matches = [l for l in lines if where in l]
        assert len(matches) == 1, where
        assert matches[0].startswith(f"- {c['label']} "), matches[0]


@pytest.mark.parametrize("slug", SLUGS)
def test_render_prints_claims_in_trust_order(slug):
    d = checked(slug)
    d["claims"].append({"t": 5, "label": "Demonstrated", "claim": "Added demo claim.", "note": "n"})
    d["claims"].append({"t": 900000, "label": "Demonstrated", "claim": "Added late demo claim.", "note": "n"})
    lines = claim_lines(render.render(d, prepared(slug), "T"))
    got = []
    for l in lines:
        label = next(x for x in ORDER if l.startswith(f"- {x} "))
        t = next(c["t"] for c in d["claims"] if f"[{clock(c['t'])}] {c['claim']}" in l)
        got.append((ORDER.index(label), t))
    assert got == sorted(got)
    assert got[0][0] == 0 and sum(1 for g in got if g[0] == 0) == 2


def test_unknown_label_fails_schema_and_renders_last():
    slug = SLUGS[0]
    d = planted_digest(slug)
    assert schema_errors(d) == []
    d["claims"].append({"t": 0, "label": "Rumour", "claim": "Odd claim.", "note": ""})
    errors = schema_errors(d)
    assert errors and any("Rumour" in e for e in errors)
    # Today render does not reject it: it prints the claim last, under its own label.
    lines = claim_lines(render.render(d, prepared(slug), "T"))
    assert lines[-1].startswith("- Rumour")
    assert "[0:00] Odd claim." in lines[-1]
