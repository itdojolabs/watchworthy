import copy
import json
import socket
import subprocess

import pytest

from watchworthy.adapters import AdapterError, validate
from watchworthy.adapters.fake import FakeAdapter

NAME = "i-tested-every-ai-coding-agent"

GOOD = {
    "tldr": "Two sentences. Here.",
    "exact_strings": ["a"],
    "claims": [{"label": "Opinion", "quote": "q"}],
    "verdict": "Watch",
    "jump_to": [],
}


def test_validate_accepts_good():
    assert validate(GOOD) is GOOD


@pytest.mark.parametrize("key", list(GOOD))
def test_validate_rejects_missing_key(key):
    obj = copy.deepcopy(GOOD)
    del obj[key]
    with pytest.raises(AdapterError):
        validate(obj)


def test_validate_rejects_extra_key():
    with pytest.raises(AdapterError):
        validate({**GOOD, "extra": 1})


@pytest.mark.parametrize(
    "key,value",
    [
        ("tldr", 3),
        ("exact_strings", "a"),
        ("exact_strings", [1]),
        ("claims", {}),
        ("claims", ["x"]),
        ("claims", [{"label": "Opinion"}]),
        ("claims", [{"label": "Opinion", "quote": 1}]),
        ("claims", [{"label": "Opinion", "quote": "q", "x": 1}]),
        ("claims", [{"label": 1, "quote": "q"}]),
        ("verdict", 1),
        ("jump_to", "x"),
        ("jump_to", [1]),
    ],
)
def test_validate_rejects_wrong_type(key, value):
    with pytest.raises(AdapterError):
        validate({**GOOD, key: value})


@pytest.mark.parametrize("verdict", ["watch", "Maybe", "", "Jump To"])
def test_validate_rejects_bad_verdict(verdict):
    with pytest.raises(AdapterError):
        validate({**GOOD, "verdict": verdict})


@pytest.mark.parametrize("verdict", ["Watch", "Jump to", "Skip"])
def test_validate_accepts_verdicts(verdict):
    validate({**GOOD, "verdict": verdict})


@pytest.mark.parametrize("obj", [None, [], "text", 3, []])
def test_validate_rejects_non_objects(obj):
    with pytest.raises(AdapterError):
        validate(obj)


def test_fake_replays_recording_and_validates():
    adapter = FakeAdapter()
    out = adapter.run(NAME, "some captions")
    with open(f"tests/recorded/{NAME}.json") as f:
        assert out == json.load(f)
    validate(out)
    assert adapter.received == "some captions"


def test_fake_missing_recording(tmp_path):
    with pytest.raises(AdapterError):
        FakeAdapter(str(tmp_path)).run("nope", "x")


def test_fake_from_response():
    adapter = FakeAdapter.from_response(GOOD)
    assert adapter.run("anything", "cap") == GOOD
    assert adapter.received == "cap"


def test_fake_rejects_invalid_recording(tmp_path):
    (tmp_path / "bad.json").write_text('{"tldr": "x"}')
    with pytest.raises(AdapterError):
        FakeAdapter(str(tmp_path)).run("bad", "x")


def test_fake_from_response_invalid():
    with pytest.raises(AdapterError):
        FakeAdapter.from_response({"tldr": "x"}).run("n", "c")


def test_fake_starts_no_process_or_socket(monkeypatch):
    def boom(*a, **k):
        raise AssertionError("forbidden")

    monkeypatch.setattr(subprocess, "Popen", boom)
    monkeypatch.setattr(socket, "socket", boom)
    FakeAdapter().run(NAME, "x")


def test_recording_content():
    with open(f"tests/recorded/{NAME}.json") as f:
        rec = json.load(f)
    with open("corpus/planted.json") as f:
        planted = json.load(f)[NAME]
    assert set(rec["exact_strings"]) == {
        e["text"] for e in planted["exact_strings"]
    } | {"quill run --lock-test"}
    assert rec["claims"] == [
        {"label": c["label"], "quote": c["text"]} for c in planted["claims"]
    ]
    assert rec["verdict"] == "Jump to"
    assert len(rec["jump_to"]) == 1
    assert "quill run --lock-tests" in rec["jump_to"][0]
    with open(f"corpus/{NAME}.en.vtt") as f:
        assert rec["jump_to"][0] in " ".join(f.read().split("\n"))
    for c in rec["claims"]:
        assert c["quote"] not in rec["tldr"]
