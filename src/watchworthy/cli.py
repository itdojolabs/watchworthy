"""watchworthy CAPTIONS.vtt: should you watch this video?"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import anthropic

from . import captions, digest, render

SIGN_IN = """No Claude API credentials found. Either:
  - sign in with the Anthropic CLI: ant auth login
    (install it first: https://platform.claude.com/docs/en/cli-sdks-libraries/cli/quickstart)
  - or create a key at https://platform.claude.com/keys/api-keys and run: export ANTHROPIC_API_KEY=...
The API is billed through a Claude Console account, separate from a claude.ai plan."""


def title_from(path: Path) -> str:
    stem = path.name
    for suffix in (".vtt", ".en", ".en-orig"):
        stem = stem.removesuffix(suffix)
    return stem.replace("-", " ").replace("_", " ").capitalize()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="watchworthy",
        description="Read a video's captions and tell you whether it's worth watching.")
    parser.add_argument("captions", type=Path, help="WebVTT captions file, e.g. as yt-dlp saves it")
    parser.add_argument("--sponsorblock", type=Path,
                        help="SponsorBlock segments JSON (default: NAME.sponsorblock.json next to the captions)")
    parser.add_argument("--title", help="video title (default: made from the file name)")
    parser.add_argument("--interests", help='what you care about, e.g. "Python backend, coding agents; not mobile"')
    parser.add_argument("--effort", default="high", choices=["low", "medium", "high", "xhigh", "max"],
                        help="how hard Claude thinks (default: high)")
    parser.add_argument("--backend", default="auto", choices=["auto", "api", "claude-code"],
                        help="api: the Claude API (needs a key or `ant auth login`); claude-code: your Claude Code"
                             " login via `claude -p`; auto (default): the API if ANTHROPIC_API_KEY is set,"
                             " otherwise Claude Code")
    parser.add_argument("--json", action="store_true", help="print the digest as JSON")
    parser.add_argument("--transcript", action="store_true",
                        help="print the cleaned transcript Claude would read, and stop (no API call)")
    args = parser.parse_args(argv)

    if not args.captions.exists():
        parser.error(f"no such file: {args.captions}")
    sb = args.sponsorblock or captions.sidecar(args.captions)
    if args.sponsorblock and not sb.exists():
        parser.error(f"no such file: {sb}")
    prepared = captions.load(args.captions, sb if sb.exists() else None)
    title = args.title or title_from(args.captions)

    if args.transcript:
        print(prepared.transcript)
        return 0

    use = digest.backend() if args.backend == "auto" else args.backend
    ask = digest.request_via_claude_code if use == "claude-code" else digest.request
    print(f"Reading {captions.clock(prepared.duration)} of captions with {use}...", file=sys.stderr)
    try:
        result = digest.check(ask(prepared, title, args.interests, args.effort), prepared)
    except TypeError as e:
        # The SDK raises a bare TypeError, not an API error, when it finds no credential at all.
        if "Could not resolve authentication method" not in str(e):
            raise
        print(SIGN_IN, file=sys.stderr)
        return 2
    except anthropic.AuthenticationError:
        print("The Claude API refused your credentials (401). If ANTHROPIC_API_KEY is set, check it or unset it;"
              " if you used `ant auth login`, the sign-in may have run out: run it again.", file=sys.stderr)
        return 2
    except anthropic.APIConnectionError:
        print("Could not reach the Claude API. Check your connection.", file=sys.stderr)
        return 2
    except anthropic.APIStatusError as e:
        print(f"The Claude API returned an error ({e.status_code}): {e.message}", file=sys.stderr)
        return 2
    except digest.DigestError as e:
        print(str(e), file=sys.stderr)
        return 1

    print(json.dumps(result, indent=2) if args.json else render.render(result, prepared, title))
    return 0


if __name__ == "__main__":
    sys.exit(main())
