import json
import stat
import sys

import pytest

from watchworthy.adapters import AdapterError
from watchworthy.adapters.claude_cli import ClaudeCliAdapter
from watchworthy.adapters.codex import CodexAdapter
from watchworthy.adapters.prompt import PROMPT

GOOD = {
    "tldr": "One. Two.",
    "exact_strings": ["x"],
    "claims": [{"label": "Opinion", "quote": "q"}],
    "verdict": "Watch",
    "jump_to": [],
}


def stub(tmp_path, monkeypatch, exe, stdout="", code=0):
    d = tmp_path / "bin"
    d.mkdir()
    (tmp_path / "out.txt").write_text(stdout)
    p = d / exe
    p.write_text(
        f"#!{sys.executable}\n"
        "import sys, json\n"
        f"json.dump({{'args': sys.argv[1:], 'stdin': sys.stdin.read()}}, open({str(tmp_path / 'rec.json')!r}, 'w'))\n"
        f"sys.stdout.write(open({str(tmp_path / 'out.txt')!r}).read())\n"
        f"sys.exit({code})\n"
    )
    p.chmod(p.stat().st_mode | stat.S_IEXEC)
    monkeypatch.setenv("PATH", str(d))
    return lambda: json.loads((tmp_path / "rec.json").read_text())


CASES = [
    (ClaudeCliAdapter, "claude", ["-p"]),
    (CodexAdapter, "codex", ["exec", "-"]),
]


@pytest.mark.parametrize("cls,exe,args", CASES)
def test_command_and_parse(tmp_path, monkeypatch, cls, exe, args):
    rec = stub(tmp_path, monkeypatch, exe, json.dumps(GOOD))
    assert cls().run("n", "CAPTIONS HERE") == GOOD
    r = rec()
    assert r["args"] == args
    assert r["stdin"] == PROMPT + "CAPTIONS HERE"


@pytest.mark.parametrize("cls,exe,args", CASES)
def test_fenced_reply(tmp_path, monkeypatch, cls, exe, args):
    stub(tmp_path, monkeypatch, exe, "```json\n" + json.dumps(GOOD) + "\n```\n")
    assert cls().run("n", "c") == GOOD


@pytest.mark.parametrize("cls,exe,args", CASES)
@pytest.mark.parametrize(
    "out,code",
    [(json.dumps(GOOD), 1), ("not json", 0), ('{"tldr": "x"}', 0), ("[]", 0)],
)
def test_failures(tmp_path, monkeypatch, cls, exe, args, out, code):
    stub(tmp_path, monkeypatch, exe, out, code)
    with pytest.raises(AdapterError):
        cls().run("n", "c")


@pytest.mark.parametrize("cls,exe,args", CASES)
def test_missing_executable(tmp_path, monkeypatch, cls, exe, args):
    monkeypatch.setenv("PATH", str(tmp_path))
    with pytest.raises(AdapterError):
        cls().run("n", "c")


def test_prompt_content():
    for w in ("verbatim", "Verified", "Unverified", "Opinion", "Sponsored", "timestamp"):
        assert w in PROMPT


def test_no_network_imports():
    import watchworthy.adapters.prompt as p

    src = open(p.__file__).read()
    for w in ("socket", "urllib", "http", "requests"):
        assert f"import {w}" not in src
