"""Check the deterministic half of watchworthy against the answers planted in the corpus."""

import json
from pathlib import Path

import pytest

from watchworthy import captions, digest, render

CORPUS = Path(__file__).resolve().parents[1] / "corpus"
PLANTED = json.loads((CORPUS / "planted.json").read_text())


def load(slug):
    vtt = CORPUS / f"{slug}.en.vtt"
    sb = captions.sidecar(vtt)
    return captions.load(vtt, sb if sb.exists() else None)


def in_sponsorblock(slug, t):
    sb = CORPUS / f"{slug}.sponsorblock.json"
    if not sb.exists():
        return False
    return any(s["segment"][0] <= t <= s["segment"][1] for s in json.loads(sb.read_text()))


@pytest.mark.parametrize("slug", PLANTED)
def test_sponsor_time_matches_sponsorblock(slug):
    assert load(slug).skipped_seconds == pytest.approx(PLANTED[slug]["sponsorblock_seconds"], abs=0.01)


@pytest.mark.parametrize("slug", PLANTED)
def test_every_screen_only_stretch_is_found_and_nothing_else(slug):
    gaps = load(slug).gaps
    planted = PLANTED[slug]["screen_only"]
    assert len(gaps) == len(planted)
    for gap, want in zip(gaps, planted):
        assert abs(gap.start - want["t"]) <= 2
        assert gap.seconds == pytest.approx(want["seconds"], abs=1)


@pytest.mark.parametrize("slug", PLANTED)
def test_exact_strings_survive_outside_sponsor_reads(slug):
    prepared = load(slug)
    for s in PLANTED[slug]["exact_strings"]:
        heard = s.get("heard", s["text"])
        if in_sponsorblock(slug, s["t"]):
            continue
        assert heard.lower() in prepared.kept_text.lower(), s


def test_sponsor_words_never_reach_claude():
    prepared = load("i-tested-every-ai-coding-agent")
    assert "burrow.example.com/shipfast" not in prepared.transcript
    assert "(skipped: sponsor" in prepared.transcript


def test_auto_captions_are_recognised():
    assert load("why-benchmark-scores-lie").auto_captions
    assert not load("i-tested-every-ai-coding-agent").auto_captions


def test_rolling_auto_captions_are_deduplicated():
    vtt = """WEBVTT

00:00:01.000 --> 00:00:03.000
hello there

00:00:03.000 --> 00:00:05.000
hello there general kenobi
"""
    cues = captions.parse_vtt(vtt)
    assert [c.text for c in cues] == ["hello there", "general kenobi"]


def test_speaker_tags_are_kept():
    vtt = "WEBVTT\n\n00:00:01.000 --> 00:00:03.000\n<v Priya>we shipped it\n"
    prepared = captions.prepare(captions.parse_vtt(vtt), [])
    assert prepared.transcript == "[0:01] Priya: we shipped it"


def test_sidecar_name():
    assert captions.sidecar(Path("corpus/foo.en.vtt")) == Path("corpus/foo.sponsorblock.json")


def fake_digest():
    return {
        "one_line": "A tour of three agents.",
        "verdict": "watch_parts",
        "verdict_reason": "One flag is worth seeing.",
        "watch_parts": [{"start": 1840, "end": 1900, "why": "the config file"}],
        "takeaways": [{"t": 1862, "point": "Run quill with --lock-tests."}],
        "exact_strings": [
            {"t": 1862, "text": "quill run --lock-tests", "context": "stops test edits"},
            {"t": 1862, "text": "quill run --lock-test", "context": "one character off"},
            {"t": 1083, "text": "CORVID INIT", "context": "capitals differ"},
        ],
        "claims": [{"t": 948, "label": "Unverified", "claim": "Quill scores 20 points higher", "note": "no source"}],
        "screen_only": [{"t": 948, "probably_shows": "a bar chart"}],
    }


def test_check_flags_strings_not_in_the_captions():
    prepared = load("i-tested-every-ai-coding-agent")
    result = digest.check(fake_digest(), prepared)
    assert [s["verbatim"] for s in result["exact_strings"]] == ["exact", "missing", "case"]


def test_a_string_one_character_short_is_not_verbatim():
    assert digest._found("quill run --lock-tests", "type quill run --lock-tests.")
    assert not digest._found("quill run --lock-test", "type quill run --lock-tests now")
    assert not digest._found("lock-tests", "type --lock-tests now")


def test_check_adds_screen_stretches_the_model_left_out():
    prepared = load("i-tested-every-ai-coding-agent")
    result = digest.check(fake_digest(), prepared)
    found = [s["t"] for s in result["screen_only"]]
    assert len(found) == 3
    assert all(abs(t - want) <= 2 for t, want in zip(found, [948, 1402, 1840]))


def test_render_shows_verdict_and_warnings():
    prepared = load("i-tested-every-ai-coding-agent")
    text = render.render(digest.check(fake_digest(), prepared), prepared, "I tested every AI coding agent")
    assert "WATCH PARTS" in text
    assert "NOT in the captions word for word" in text
    assert "Worth your time: about 1 min" in text


def test_digest_schema_requires_every_field():
    for node in [digest.SCHEMA] + [p["items"] for p in digest.SCHEMA["properties"].values() if "items" in p]:
        assert set(node["required"]) == set(node["properties"])
        assert node["additionalProperties"] is False


def test_missing_credentials_print_how_to_sign_in(monkeypatch, capsys):
    from watchworthy import cli

    def no_credentials(*args, **kwargs):
        raise TypeError('"Could not resolve authentication method. Expected one of api_key, auth_token, or credentials to be set."')

    monkeypatch.setattr(digest, "request", no_credentials)
    assert cli.main([str(CORPUS / "atlas-5-changes-everything.en.vtt"), "--backend", "api"]) == 2
    assert "No Claude API credentials found" in capsys.readouterr().err


def test_auto_backend_prefers_an_api_key(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "x")
    assert digest.backend() == "api"
    monkeypatch.delenv("ANTHROPIC_API_KEY")
    monkeypatch.delenv("ANTHROPIC_AUTH_TOKEN", raising=False)
    monkeypatch.setattr(digest.shutil, "which", lambda name: "/usr/bin/claude")
    assert digest.backend() == "claude-code"
