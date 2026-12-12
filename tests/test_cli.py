import shutil
import subprocess

from watchworthy import cli

CAP = "corpus/i-tested-every-ai-coding-agent.en.vtt"


def _status():
    return subprocess.run(["git", "status", "--porcelain"], capture_output=True, text=True).stdout


def test_fake_digest_prints_markdown_and_writes_nothing(capsys):
    before = _status()
    assert cli.main(["digest", "--adapter", "fake", CAP]) == 0
    out = capsys.readouterr().out
    assert out.startswith("# i-tested-every-ai-coding-agent")
    assert before == _status()


def test_missing_captions(capsys, tmp_path):
    p = str(tmp_path / "nope.en.vtt")
    assert cli.main(["digest", "--adapter", "fake", p]) != 0
    c = capsys.readouterr()
    assert c.out == ""
    assert len(c.err.strip().splitlines()) == 1 and p in c.err


def test_bad_sponsorblock(capsys, tmp_path):
    name = "i-tested-every-ai-coding-agent"
    shutil.copy(CAP, tmp_path / f"{name}.en.vtt")
    sb = tmp_path / f"{name}.sponsorblock.json"
    sb.write_text("{not json")
    assert cli.main(["digest", "--adapter", "fake", str(tmp_path / f"{name}.en.vtt")]) != 0
    c = capsys.readouterr()
    assert c.out == ""
    assert len(c.err.strip().splitlines()) == 1 and str(sb) in c.err


def test_unknown_adapter(capsys):
    assert cli.main(["digest", "--adapter", "gpt", CAP]) != 0
    c = capsys.readouterr()
    assert c.out == ""
    for n in ("claude-cli", "codex", "fake"):
        assert n in c.err


def test_default_adapter_is_claude_cli(capsys, monkeypatch):
    seen = []

    def fake_load(name):
        seen.append(name)
        raise cli.AdapterError("x")

    monkeypatch.setattr(cli, "load_adapter", fake_load)
    assert cli.main(["digest", CAP]) != 0
    assert seen == ["claude-cli"]
    assert capsys.readouterr().out == ""


def test_adapter_failure(capsys, tmp_path):
    shutil.copy(CAP, tmp_path / "other.en.vtt")  # no recording for "other"
    assert cli.main(["digest", "--adapter", "fake", str(tmp_path / "other.en.vtt")]) != 0
    c = capsys.readouterr()
    assert c.out == "" and c.err.strip()


def test_unavailable_adapter_module(capsys, monkeypatch, tmp_path):
    monkeypatch.setenv("PATH", str(tmp_path))  # no codex executable
    assert cli.main(["digest", "--adapter", "codex", CAP]) != 0
    assert capsys.readouterr().out == ""
