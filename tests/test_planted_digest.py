import json
from pathlib import Path

import pytest

from planted_digest import planted_digest, prepared, schema_errors

CORPUS = Path(__file__).resolve().parents[1] / "corpus"
PLANTED = json.loads((CORPUS / "planted.json").read_text())
VERDICTS = ["watch", "watch_parts", "skip"]


def segments(slug):
    sb = CORPUS / f"{slug}.sponsorblock.json"
    return [s["segment"] for s in json.loads(sb.read_text())] if sb.exists() else []


@pytest.mark.parametrize("verdict", VERDICTS)
@pytest.mark.parametrize("slug", PLANTED)
def test_planted_digest_fits_schema(slug, verdict):
    assert schema_errors(planted_digest(slug, verdict)) == []


@pytest.mark.parametrize("slug", PLANTED)
def test_watch_parts_by_verdict(slug):
    assert planted_digest(slug, "watch_parts")["watch_parts"]
    for v in ("watch", "skip"):
        d = planted_digest(slug, v)
        assert d["watch_parts"] == [] and d["verdict"] == v


@pytest.mark.parametrize("slug", PLANTED)
def test_matches_planted_one_for_one(slug):
    p, d = PLANTED[slug], planted_digest(slug)
    assert [(c["t"], c["label"], c["claim"]) for c in d["claims"]] == [
        (c["t"], c["label"], c["text"]) for c in p["claims"]]
    segs = segments(slug)
    want = [(e["t"], e.get("heard", e["text"])) for e in p["exact_strings"]
            if not any(a <= e["t"] <= b for a, b in segs)]
    assert [(e["t"], e["text"]) for e in d["exact_strings"]] == want
    assert [s["t"] for s in d["screen_only"]] == [s["t"] for s in p["screen_only"]]


def test_prepared_loads_corpus():
    assert prepared("atlas-5-changes-everything").skipped_seconds > 0
    assert prepared("agents-in-production-ep-112").skipped_seconds == 0


def test_schema_errors_is_not_a_rubber_stamp():
    good = planted_digest("atlas-5-changes-everything")
    assert schema_errors(good) == []
    d = dict(good); del d["claims"]
    assert any("claims" in e for e in schema_errors(d))
    assert any("extra" in e for e in schema_errors({**good, "bonus": 1}))
    bad = {**good, "claims": [{**good["claims"][0], "label": "Fact"}]}
    assert any("Fact" in e or "label" in e for e in schema_errors(bad))
    assert schema_errors({**good, "verdict": "maybe"})
    assert schema_errors({**good, "takeaways": [{"t": "1", "point": "x"}]})
