"""The `watchworthy` command line."""

import argparse
import importlib
import sys

from watchworthy import pipeline, render
from watchworthy.adapters import AdapterError
from watchworthy.sponsorblock import SponsorBlockError

ADAPTERS = {
    "claude-cli": ("watchworthy.adapters.claude_cli", "ClaudeCliAdapter"),
    "codex": ("watchworthy.adapters.codex", "CodexAdapter"),
    "fake": ("watchworthy.adapters.fake", "FakeAdapter"),
}


def load_adapter(name):
    module, cls = ADAPTERS[name]
    try:
        return getattr(importlib.import_module(module), cls)()
    except (ImportError, AttributeError) as e:
        raise AdapterError(f"adapter {name} is unavailable: {e}") from e


def _fail(msg):
    print(" ".join(str(msg).split()), file=sys.stderr)
    return 1


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="watchworthy")
    sub = parser.add_subparsers(dest="command", required=True)
    d = sub.add_parser("digest")
    d.add_argument("--adapter", default="claude-cli")
    d.add_argument("captions")
    try:
        args = parser.parse_args(argv)
    except SystemExit as e:
        return e.code if isinstance(e.code, int) and e.code else 2
    if args.adapter not in ADAPTERS:
        return _fail(f"unknown adapter {args.adapter!r}: choose one of {', '.join(ADAPTERS)}")
    try:
        adapter = load_adapter(args.adapter)
        text = render.render(pipeline.make_digest(args.captions, adapter))
    except FileNotFoundError:
        return _fail(f"captions file not found: {args.captions}")
    except SponsorBlockError as e:
        return _fail(e)
    except AdapterError as e:
        return _fail(f"adapter failed: {e}")
    except (OSError, UnicodeDecodeError) as e:
        return _fail(f"cannot read {args.captions}: {e}")
    sys.stdout.write(text)
    return 0
