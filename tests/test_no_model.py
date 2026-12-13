"""The guard in conftest.py stops any test from reaching a model."""

from pathlib import Path

import pytest

from watchworthy import captions, cli, digest

from conftest import ModelCallInTest

CORPUS = Path(__file__).resolve().parents[1] / "corpus"
VTT = CORPUS / "atlas-5-changes-everything.en.vtt"


def prepared():
    sb = captions.sidecar(VTT)
    return captions.load(VTT, sb if sb.exists() else None)


def test_request_cannot_reach_the_api():
    with pytest.raises(ModelCallInTest, match="tried to call a model"):
        digest.request(prepared(), "Atlas 5")


def test_claude_code_backend_cannot_start_a_process(monkeypatch):
    monkeypatch.setattr(digest.shutil, "which", lambda name: "/fake/bin/claude")
    with pytest.raises(ModelCallInTest, match="tried to call a model"):
        digest.request_via_claude_code(prepared(), "Atlas 5")


@pytest.mark.parametrize("backend", ["api", "claude-code"])
def test_cli_never_reaches_a_model(monkeypatch, backend):
    monkeypatch.setattr(digest.shutil, "which", lambda name: "/fake/bin/claude")
    try:
        code = cli.main([str(VTT), "--backend", backend])
    except ModelCallInTest:
        return
    assert code != 0
