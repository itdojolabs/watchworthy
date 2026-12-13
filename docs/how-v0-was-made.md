 ▐▛███▛█   Claude Code v2.1.346
▝▜██████▀  Opus 5.5 · Claude Ultra
 ▝▝   ▝▝   ~/watchworthy

▎ [✻] [✻] [✻] · Share Claude Code and earn $20 in usage credits · /passes

❯ make an app that summarizes youtube videos so i can tell if theyre worth      
  watching                                                                      

  Ran 3 shell commands (ctrl+o to expand)

● Skill(claude-api)
  ⎿  Loaded skill · 1 tool allowed

  Ran 2 shell commands · 1 failed (ctrl+o to expand)

● I'm reading the SDK docs to wire up Claude; next I'll write the app.

  Ran 2 shell commands (ctrl+o to expand)

● I'm writing the app now: a Python CLI that strips sponsor segments from the
  captions, flags on-screen-only stretches, has Claude draft the digest, and
  checks it against the captions. · summary

  Ran 1 shell command (ctrl+o to expand)

● Bash(mkdir -p ~/watchworthy/src/watchworthy
      ~/watchworthy/tests && cd ~/watchworthy &&
      cat > pyproject.toml <<'EOF'
      […)
  ⎿  Created pyproject.toml +17
       1 +[project]                                                      
       2 +name = "watchworthy"                                           
       3 +version = "0.1.0"                                              
       4 +description = "Tells you whether a video is worth watching, fro
         +m its captions"                                                
       5 +readme = "README.md"                                           
       6 +requires-python = ">=3.10"                                     
       7 +dependencies = ["anthropic>=0.80"]                             
       8 +                                                               
       9 +[project.scripts]                                              
      10 +watchworthy = "watchworthy.cli:main"                           
      11 +                                                               
      12 +[dependency-groups]                                            
      13 +dev = ["pytest>=8"]                                            
      14 +                                                               
      15 +[build-system]                                                 
      16 +requires = ["uv_build>=0.8.0,<0.10"]                           
      17 +build-backend = "uv_build"                                     
  ⎿  Created src/watchworthy/__init__.py +1
      1 +"""watchworthy: is this video worth your time?"""               

● Write(src/watchworthy/captions.py)
  ⎿  Wrote 199 lines to src/watchworthy/captions.py
       1 """Turn a captions file and its SponsorBlock segments into the t
         ranscript Claude reads.
       2 
       3 Everything here is deterministic: no model is involved, so the s
         ponsor time,
       4 the stretches shown only on screen and the text of the transcrip
         t are facts
       5 the digest can be checked against.
       6 """
       7 
     … +192 lines (ctrl+o to expand)

● Write(src/watchworthy/digest.py)
  ⎿  Wrote 166 lines to src/watchworthy/digest.py
       1 """Ask Claude for the digest, then check what it says against th
         e captions."""
       2 
       3 from __future__ import annotations
       4 
       5 import json
       6 import re
       7 
       8 import anthropic
       9 
     … +157 lines (ctrl+o to expand)

● Bash(python3 - <<'EOF'
      p='src/watchworthy/digest.py'; s=open(p).read()…)
  ⎿          return (prepared.duration - prepared.skipped_seconds) / 60
         return sum(max(0, p["end"] - p["start"]) for p in digest["watch_pa
     rts"]) / 60
  ⎿  Updated src/watchworthy/digest.py -4
      3  from __future__ import annotations
      4 
      5  import json
      6 -import re                                                       
      6 
      7  import anthropic
      8 
     ...
      160          return (prepared.duration - prepared.skipped_seconds)
           / 60
      161      return sum(max(0, p["end"] - p["start"]) for p in digest["
           watch_parts"]) / 60
      162 
      164 -                                                              
      165 -def strip_markers(text: str) -> str:                          
      166 -    return re.sub(r"\s+", " ", text).strip()                  
  ⎿  Updated src/watchworthy/captions.py +1 -2
      143          middle = (cue.start + cue.end) / 2
      144          return next(((a, b) for a, b in skipped if a <= middle
            < b), None)
      145 
      146 -    names = {s.start: s.category for s in segments}           
      146      gaps = [Gap(a.end, b.start) for a, b in zip(cues, cues[1:]
           ) if b.start - a.end >= SCREEN_GAP_SECONDS]
      147      gap_at = {round(g.start, 3): g for g in gaps}
      148 
     ...
      165              if span not in marked:
      166                  flush()
      167                  cats = sorted({s.category for s in segments if
            s.start < span[1] and s.end > span[0]})
      169 -                lines.append(f"[{clock(span[0])}-{clock(span[1
          -])}] (skipped: {', '.join(cats) or names.get(span[0], 'segment
          -')}"                                                          
      168 +                lines.append(f"[{clock(span[0])}-{clock(span[1
          +])}] (skipped: {', '.join(cats)}"                             
      169                               f" marked by SponsorBlock, {round
           (span[1] - span[0])} s)")
      170                  marked.add(span)
      171              continue

● Write(src/watchworthy/render.py)
  ⎿  Wrote 71 lines to src/watchworthy/render.py
      1 """Print a digest for a terminal."""
      2 
      3 from __future__ import annotations
      4 
      5 from .captions import Prepared, clock
      6 from .digest import worth_minutes
      7 
      8 VERDICTS = {"watch": "WATCH IT", "watch_parts": "WATCH PARTS", "s
        kip": "SKIP IT"}
      9 
     … +62 lines (ctrl+o to expand)

● Write(src/watchworthy/cli.py)
  ⎿  Wrote 71 lines to src/watchworthy/cli.py
       1 """watchworthy CAPTIONS.vtt: should you watch this video?"""
       2 
       3 from __future__ import annotations
       4 
       5 import argparse
       6 import json
       7 import sys
       8 from pathlib import Path
       9 
      10 import anthropic
     … +61 lines (ctrl+o to expand)

● Bash(uv sync -q 2>&1 | tail -5; uv run watchworthy
      corpus/test-runner-your-agent-cannot-argue-with.en.vtt --transcript | head
      -40; echo ...; uv run watchworthy corpu…)
  ⎿  [0:01] Okay so. Here's the whole video in one sentence: your coding ag
     ent is not allowed to tell you it's done. A test runner tells you it's
      done. That's it. Everything else in the next eighteen minutes is me w
     … +247 lines (ctrl+o to expand)
  ⎿  1 file changed (binary, mode only, too large, or hidden by a rule or 
     hook)
     uv.lock

● The cleaned transcript looks right: sponsor reads are cut and the silent
  on-screen stretches are marked. Now tests that check this against the planted
  answers in corpus/planted.json.

● Write(tests/test_captions.py)
  ⎿  Wrote 126 lines to tests/test_captions.py
       1 """Check the deterministic half of watchworthy against the answe
         rs planted in the corpus."""
       2 
       3 import json
       4 from pathlib import Path
       5 
       6 import pytest
       7 
       8 from watchworthy import captions, digest, render
       9 
     … +117 lines (ctrl+o to expand)

  Ran 1 shell command (ctrl+o to expand)

● A test caught a real bug: --lock-test passed the check only because it sits
  inside --lock-tests, so I'm fixing the match to require a word boundary. 
  · summary

● Bash(python3 - <<'EOF'
      p='src/watchworthy/digest.py'; s=open(p).read()…)
  ⎿  _____________ test_check_adds_screen_stretches_the_model_left_out ____
     __________
     … +16 lines (ctrl+o to expand)
  ⎿  Updated src/watchworthy/digest.py +9 -6
      3  from __future__ import annotations
      4 
      5  import json
      6 +import re                                                       
      7 
      8  import anthropic
      9 
     ...
      122          raise DigestError(f"Claude's answer was not valid JSON
           : {e}") from e
      123 
      124 
      124 -def _norm(s: str) -> str:                                     
      125 -    return " ".join(s.split()).casefold()                     
      125 +def _found(text: str, haystack: str, flags: int = 0) -> bool: 
      126 +    """True if text appears in haystack as a whole token run, 
          +so "--lock-test" does not match "--lock-tests"."""            
      127 +    edge = r"[\w$/@.-]"                                       
      128 +    pattern = rf"(?<!{edge}){re.escape(text)}(?!{edge[:-1]}])"
          +  # a trailing full stop or comma is allowed after            
      129 +    return bool(text) and re.search(pattern, haystack, flags) 
          +is not None                                                   
      130 
      131 
      132  def check(digest: dict, prepared: Prepared) -> dict:
     ...
      136      the model; either way the reader must not copy it without
           looking at the video.
      137      """
      138      kept = " ".join(prepared.kept_text.split())
      135 -    kept_folded = kept.casefold()                             
      139      for item in digest.get("exact_strings", []):
      140          text = " ".join(item["text"].split())
      138 -        if text and text in kept:                             
      141 +        if _found(text, kept):                                
      142              item["verbatim"] = "exact"
      140 -        elif text and _norm(text) in kept_folded:             
      143 +        elif _found(text, kept, re.IGNORECASE):               
      144              item["verbatim"] = "case"  # the letters match but
            capitals differ: likely auto-captions
      145          else:
      146              item["verbatim"] = "missing"
     ...
      151      for gap in prepared.gaps:
      152          if not any(abs(t - gap.start) <= 15 for t in listed):
      153              digest.setdefault("screen_only", []).append(
      151 -                {"t": int(gap.start), "probably_shows": f"{rou
          -nd(gap.seconds)} s with no speech; the captions do not say."})
      154 +                {"t": round(gap.start), "probably_shows": f"{r
          +ound(gap.seconds)} s with no speech; the captions do not say."
          +})                                                            
      155      digest.get("screen_only", []).sort(key=lambda s: s["t"])
     … +2 lines (ctrl+o to expand)

● That remaining failure is in the test: a gap starts when the last caption
  ends, which can be up to 0.4 s before the planted time. Loosening the test to
  ±2 s:

● Bash(python3 - <<'EOF'
      p='tests/test_captions.py'; s=open(p).read()…)
  ⎿  =========================== short test summary info ==================
     ==========
     FAILED tests/test_captions.py::test_a_string_one_character_short_is_no
     … +2 lines (ctrl+o to expand)
  ⎿  Updated tests/test_captions.py +9 -1
      106      assert [s["verbatim"] for s in result["exact_strings"]] ==
            ["exact", "missing", "case"]
      107 
      108 
      109 +def test_a_string_one_character_short_is_not_verbatim():      
      110 +    assert digest._found("quill run --lock-tests", "type quill
          + run --lock-tests.")                                          
      111 +    assert not digest._found("quill run --lock-test", "type qu
          +ill run --lock-tests now")                                    
      112 +    assert not digest._found("lock-tests", "type --lock-tests 
          +now")                                                         
      113 +                                                              
      114 +                                                              
      115  def test_check_adds_screen_stretches_the_model_left_out():
      116      prepared = load("i-tested-every-ai-coding-agent")
      117      result = digest.check(fake_digest(), prepared)
      112 -    assert [s["t"] for s in result["screen_only"]] == [948, 14
          -02, 1840]                                                     
      118 +    found = [s["t"] for s in result["screen_only"]]           
      119 +    assert len(found) == 3                                    
      120 +    assert all(abs(t - want) <= 2 for t, want in zip(found, [9
          +48, 1402, 1840]))                                             
      121 
      122 
      123  def test_render_shows_verdict_and_warnings():

● Bash(python3 - <<'EOF'
      p='src/watchworthy/digest.py'; s=open(p).read()…)
  ⎿  125:def _found(text: str, haystack: str, flags: int = 0) -> bool:
     126-    """True if text appears in haystack as a whole token run, so "
     --lock-test" does not match "--lock-tests"."""
     … +10 lines (ctrl+o to expand)
  ⎿  Updated src/watchworthy/digest.py +3 -2
      124 
      125  def _found(text: str, haystack: str, flags: int = 0) -> bool:
      126      """True if text appears in haystack as a whole token run, 
           so "--lock-test" does not match "--lock-tests"."""
      127 -    edge = r"[\w$/@.-]"                                       
      128 -    pattern = rf"(?<!{edge}){re.escape(text)}(?!{edge[:-1]}])"
          -  # a trailing full stop or comma is allowed after            
      127 +    before = r"[\w$/@.-]"                                     
      128 +    after = r"[\w$/@-]|\.\w"  # a sentence's full stop may fol
          +low; ".com" may not                                           
      129 +    pattern = rf"(?<!{before}){re.escape(text)}(?!{after})"   
      130      return bool(text) and re.search(pattern, haystack, flags)
           is not None
      131 
      132 

● All 25 tests pass. Checking whether there's a Claude API credential for a live
  run:

  Ran 1 shell command (ctrl+o to expand)
● No credential here, so I can't run it live. Instead I'll check that the
  installed SDK accepts the request I build, and that a missing key gives a
  clear message:

  Ran 1 shell command (ctrl+o to expand)

● The SDK accepts every parameter, and the request reached the API and got a
  clean 401. Last, a usage section in the README:

● Bash(cat >> README.md <<'EOF'…)
  ⎿   M README.md
     ?? pyproject.toml
     ?? src/
     … +2 lines (ctrl+o to expand)
  ⎿  Updated README.md +17
      17  ## This repository
      18 
      19  watchworthy is the course project for the Agentic Engineering W
          orkshop. Every lesson starts from a git tag. `git switch -c myw
          ork greenfield` puts you here, with this story, made-up sample
          videos in `corpus/` (see `corpus/SOURCES.md`) and the feature r
          equests in `BACKLOG.md`. Running the same command again resets
          you.
      20 +                                                               
      21 +## Using it                                                    
      22 +                                                               
      23 +```                                                            
      24 +uv sync                                                        
      25 +ant auth login            # or set ANTHROPIC_API_KEY           
      26 +uv run watchworthy corpus/i-tested-every-ai-coding-agent.en.vtt
      27 +```                                                            
      28 +                                                               
      29 +Give it a WebVTT captions file. If `NAME.sponsorblock.json` sit
         +s next to `NAME.en.vtt`, the segments it marks are cut before C
         +laude reads anything, so sponsor reads never make it into the d
         +igest. The digest has:                                         
      30 +                                                               
      31 +- **a verdict**: watch it, watch these parts (with timestamps),
         + or skip it, plus how many minutes are actually worth your time
      32 +- **exact strings**: commands, flags, URLs and numbers copied c
         +haracter for character. watchworthy then checks each one agains
         +t the captions itself and warns you about any that aren't there
         + word for word, so a flag one character off gets flagged instea
         +d of copied                                                    
      33 +- **claims with labels**: Demonstrated, Unverified, Opinion, An
         +ecdote or Promotional, so the creator's opinion never reads lik
         +e a result                                                     
      34 +- **what was only on screen**: stretches with no speech, found 
         +from the captions' timing, so you know where to look           
      35 +                                                               
      36 +Options: `--interests "Python backend; not mobile"` judges the 
         +verdict for you, `--title` sets the title, `--json` prints the 
         +raw digest, and `--transcript` prints the cleaned transcript Cl
         +aude would read without calling the API. Run the tests with `uv
         + run pytest`.                                                  

● I've built watchworthy, a command-line app that reads a video's captions and
  tells you whether it's worth watching. All 25 tests pass, but I haven't seen
  it write a real digest yet: there's no Claude API key on this machine.

  ant auth login            # or set ANTHROPIC_API_KEY
  uv run watchworthy corpus/i-tested-every-ai-coding-agent.en.vtt

  I based it on the story in your README:

  - Verdict: watch it, watch only certain parts (with timestamps), or skip it.
    It also gives the actual numbers: "47 min long, 6 min of it sponsor reads,
    worth your time: about 4 min."
  - Sponsor reads removed first: if a SponsorBlock file (the community-marked
    sponsor and intro times) sits next to the captions, the app cuts those parts
    before Claude reads anything. Claude can't summarize the VPN ad because it
    never sees it.
  - Exact strings: commands, flags, URLs and numbers are copied character for
    character. The app then checks each one against the captions itself and
    warns you about any that don't match. While testing, this check caught a bug
    in my first version: quill run --lock-test, one character short, was
    passing because it sits inside --lock-tests. That's exactly the mistake that
    cost you a morning, and it's fixed and tested now.
  - Claims labelled: each claim is marked Demonstrated, Unverified, Opinion,
    Anecdote or Promotional, so "scores 20 points higher" shows up as
    Unverified, not as a fact.
  - Only on screen: the app finds stretches with no speech from the caption
    timing and tells you where to look, like the config file at 30:40. It
    doesn't guess what's shown.

  What's tested: the tests check the caption-cleaning against the answers in
  corpus/planted.json:
  - Sponsor time matches SponsorBlock to the second in all 5 sample videos.
  - Every on-screen-only stretch is found, and nothing extra.
  - Exact strings outside sponsor reads all survive the cleaning.
  - Auto-captions are recognised.

  --transcript prints exactly what Claude would read, without calling the API,
  so you can inspect the cleaned text for free. I also checked that the
  installed library accepts the request: it reached the API and got a clean "not
  signed in" error.

  Choices I made for you:
  - Model: it uses Claude Opus 5.5 at high effort, which should cost a few cents
    per video. --effort low is cheaper.
  - Fallback model: if Claude declines a request, the API retries on a fallback
    model automatically. I turned that on by default; say if you'd rather it
    just fail.
  - Interests: --interests "Python backend; not mobile" makes the verdict about
    you. That covers the backlog item "It doesn't know what I care about."
  - Files only: it reads caption files you've already downloaded. Fetching from
    a YouTube link is the backlog item "Fetching the captions myself", and I
    left it for later.

  Nothing is committed yet. The changes are on brownfield: new pyproject.toml,
  uv.lock, src/watchworthy/ and tests/, plus a "Using it" section added to
  README.md.

  Once you've signed in, I'd run it on all five sample videos and score the
  claim labels against planted.json. That test would show whether the digests
  are actually trustworthy.

✻ Baked for 3m 53s · done 5:40 PM

❯ it says Could not resolve authentication method when i run it                 

  Ran 1 shell command (ctrl+o to expand)
  ⎿  1 agent type available

● My error handling missed the no-credentials case, so you got a raw traceback,
  and the ant CLI I suggested isn't installed here. I'm checking the sign-in
  guide for that next. · summary

  Ran 1 shell command (ctrl+o to expand)

● The app found no credentials, since neither ANTHROPIC_API_KEY nor an ant
  sign-in is set, and the SDK's plain TypeError slipped past my error handling.
  I'm catching that error and printing setup instructions for this machine next.
  · summary

● Bash(python3 - <<'EOF'
      p='src/watchworthy/cli.py'; s=open(p).read()…)
  ⎿  Reading 9:21 of captions...
     No Claude API credentials found. Either:
       - sign in with the Anthropic CLI: ant auth login
     … +10 lines (ctrl+o to expand)
  ⎿  Updated src/watchworthy/cli.py +14 -1
      11 
      12  from . import captions, digest, render
      13 
      14 +SIGN_IN = """No Claude API credentials found. Either:          
      15 +  - sign in with the Anthropic CLI: ant auth login             
      16 +    (install it first: https://platform.claude.com/docs/en/cli-
         +sdks-libraries/cli/quickstart)                                 
      17 +  - or create a key at https://platform.claude.com/keys/api-key
         +s and run: export ANTHROPIC_API_KEY=...                        
      18 +The API is billed through a Claude Console account, separate fr
         +om a claude.ai plan."""                                        
      19 
      20 +                                                               
      21  def title_from(path: Path) -> str:
      22      stem = path.name
      23      for suffix in (".vtt", ".en", ".en-orig"):
     ...
      56      print(f"Reading {captions.clock(prepared.duration)} of capt
          ions...", file=sys.stderr)
      57      try:
      58          result = digest.check(digest.request(prepared, title, a
          rgs.interests, args.effort), prepared)
      59 +    except TypeError as e:                                     
      60 +        # The SDK raises a bare TypeError, not an API error, wh
         +en it finds no credential at all.                              
      61 +        if "Could not resolve authentication method" not in str
         +(e):                                                           
      62 +            raise                                              
      63 +        print(SIGN_IN, file=sys.stderr)                        
      64 +        return 2                                               
      65      except anthropic.AuthenticationError:
      54 -        print("Not signed in to the Claude API. Run `ant auth l
         -ogin`, or set ANTHROPIC_API_KEY.", file=sys.stderr)            
      66 +        print("The Claude API refused your credentials (401). I
         +f ANTHROPIC_API_KEY is set, check it or unset it;"             
      67 +              " if you used `ant auth login`, the sign-in may h
         +ave run out: run it again.", file=sys.stderr)                  
      68          return 2
      69      except anthropic.APIConnectionError:
      70          print("Could not reach the Claude API. Check your conne
          ction.", file=sys.stderr)
  ⎿  Updated README.md +1 -1
      22 
      23  ```
      24  uv sync
      25 -ant auth login            # or set ANTHROPIC_API_KEY           
      25 +ant auth login            # or: export ANTHROPIC_API_KEY=... (k
         +ey from platform.claude.com/keys/api-keys)                     
      26  uv run watchworthy corpus/i-tested-every-ai-coding-agent.en.vtt
      27  ```
      28 
  ⎿  Updated tests/test_captions.py +11
      132      for node in [digest.SCHEMA] + [p["items"] for p in digest.
           SCHEMA["properties"].values() if "items" in p]:
      133          assert set(node["required"]) == set(node["properties"]
           )
      134          assert node["additionalProperties"] is False
      135 +                                                              
      136 +                                                              
      137 +def test_missing_credentials_print_how_to_sign_in(monkeypatch,
          + capsys):                                                     
      138 +    from watchworthy import cli                               
      139 +                                                              
      140 +    def no_credentials(*args, **kwargs):                      
      141 +        raise TypeError('"Could not resolve authentication met
          +hod. Expected one of api_key, auth_token, or credentials to be
          + set."')                                                      
      142 +                                                              
      143 +    monkeypatch.setattr(digest, "request", no_credentials)    
      144 +    assert cli.main([str(CORPUS / "atlas-5-changes-everything.
          +en.vtt")]) == 2                                               
      145 +    assert "No Claude API credentials found" in capsys.readout
          +err().err                                                     

● That error means the app couldn't find any Claude API credentials. Neither
  ANTHROPIC_API_KEY nor an ant auth login sign-in exists on this machine, and
  the ant command I suggested last time isn't installed here either, so that
  instruction couldn't have worked.

  I fixed the error message. The app now tells you how to sign in instead of
  crashing with a traceback. I added a test for this case, and all 26 tests
  pass. It also gives a clearer message if a key is set but the API refuses it.

  You still need to add a credential yourself. Either way, usage is billed to a
  Claude Console account (platform.claude.com), which is separate from a
  claude.ai subscription.

  1. API key (quickest here, since ant isn't installed). Create a key at
     https://platform.claude.com/keys/api-keys, then in your terminal:
  export ANTHROPIC_API_KEY=sk-ant-...
  uv run watchworthy corpus/i-tested-every-ai-coding-agent.en.vtt
     Add the export line to ~/.bashrc so it lasts beyond this shell. Don't paste
     the key into this chat.
  2. Browser sign-in, no key to manage. Install the Anthropic CLI using the
     Linux command on
     https://platform.claude.com/docs/en/cli-sdks-libraries/cli/quickstart. It
     needs sudo, so run it in your own terminal. Then run ant auth login. If
     you're connected to this machine over SSH, use ant auth login --no-browser
     and open the link it prints on your own computer.

     If you choose the sign-in, watch for one thing: if Claude Code ever warns
     that its own login is expiring, run /login straight away. Otherwise Claude
     Code can quietly switch to this sign-in and bill the conversation to your
     Console account.

  Once you have a credential, run the command again. If you get "credit balance
  is too low", the sign-in worked: the Console account just needs credits, which
  you add under Billing.

✻ Baked for 37s · done 7:05 PM

❯ i dont have an api key, i just use claude code                                

● Then the simplest fix is to have watchworthy run through Claude Code instead
  of calling the API directly. Claude Code has a non-interactive mode (claude 
  -p) that uses your existing login. Checking what this version supports:

  Ran 1 shell command (ctrl+o to expand)

● --json-schema and --tools "" are both there. Trying a tiny request to see the
  shape of the output:

  Ran 2 shell commands (ctrl+o to expand)

● Your Claude Code login works for this: it ran Opus 5.5 and returned
  schema-checked JSON in structured_output. I'll add that as a second way to
  run, used automatically when no API key is set:

● Bash(python3 - <<'EOF'
      p='src/watchworthy/digest.py'; s=open(p).read()…)
  ⎿  ...........................
        [100%]
     27 passed in 0.57s
  ⎿  Updated src/watchworthy/digest.py +44
       3  from __future__ import annotations
       4 
       5  import json
       6 +import os                                                      
       7  import re
       8 +import shutil                                                  
       9 +import subprocess                                              
      10 +import tempfile                                                
      11 
      12  import anthropic
      13 
     ...
      126          raise DigestError(f"Claude's answer was not valid JSON
           : {e}") from e
      127 
      128 
      129 +def backend() -> str:                                         
      130 +    """Use the API when credentials for it are set; otherwise 
          +borrow the user's Claude Code login."""                       
      131 +    if os.environ.get("ANTHROPIC_API_KEY") or os.environ.get("
          +ANTHROPIC_AUTH_TOKEN"):                                       
      132 +        return "api"                                          
      133 +    return "claude-code" if shutil.which("claude") else "api" 
      134 +                                                              
      135 +                                                              
      136 +def request_via_claude_code(prepared: Prepared, title: str, in
          +terests: str | None = None,                                   
      137 +                            effort: str = "high") -> dict:    
      138 +    """Run the same request through `claude -p`, which uses th
          +e Claude Code login instead of an API key."""                 
      139 +    claude = shutil.which("claude")                           
      140 +    if not claude:                                            
      141 +        raise DigestError("Claude Code (`claude`) is not on yo
          +ur PATH, and no ANTHROPIC_API_KEY is set.")                   
      142 +    command = [                                               
      143 +        claude, "-p",                                         
      144 +        "--model", MODEL,                                     
      145 +        "--effort", effort,                                   
      146 +        "--system-prompt", SYSTEM,                            
      147 +        "--json-schema", json.dumps(SCHEMA),                  
      148 +        "--output-format", "json",                            
      149 +        "--tools", "",  # no tools: it only reads the transcri
          +pt                                                            
      150 +        "--setting-sources", "",  # ignore CLAUDE.md files and
          + settings wherever this runs                                  
      151 +        "--no-session-persistence",                           
      152 +    ]                                                         
      153 +    with tempfile.TemporaryDirectory() as empty:  # an empty w
          +orking folder, so no project files leak in                    
      154 +        try:                                                  
     … +17 lines (ctrl+o to expand)
  ⎿  Updated src/watchworthy/cli.py +8 -2
      36      parser.add_argument("--interests", help='what you care abou
          t, e.g. "Python backend, coding agents; not mobile"')
      37      parser.add_argument("--effort", default="high", choices=["l
          ow", "medium", "high", "xhigh", "max"],
      38                          help="how hard Claude thinks (default: 
          high)")
      39 +    parser.add_argument("--backend", default="auto", choices=["
         +auto", "api", "claude-code"],                                  
      40 +                        help="api: the Claude API (needs a key 
         +or `ant auth login`); claude-code: your Claude Code"           
      41 +                             " login via `claude -p`; auto (def
         +ault): the API if ANTHROPIC_API_KEY is set,"                   
      42 +                             " otherwise Claude Code")         
      43      parser.add_argument("--json", action="store_true", help="pr
          int the digest as JSON")
      44      parser.add_argument("--transcript", action="store_true",
      45                          help="print the cleaned transcript Clau
          de would read, and stop (no API call)")
     ...
      57          print(prepared.transcript)
      58          return 0
      59 
      56 -    print(f"Reading {captions.clock(prepared.duration)} of capt
         -ions...", file=sys.stderr)                                     
      60 +    use = digest.backend() if args.backend == "auto" else args.
         +backend                                                        
      61 +    ask = digest.request_via_claude_code if use == "claude-code
         +" else digest.request                                          
      62 +    print(f"Reading {captions.clock(prepared.duration)} of capt
         +ions with {use}...", file=sys.stderr)                          
      63      try:
      58 -        result = digest.check(digest.request(prepared, title, a
         -rgs.interests, args.effort), prepared)                         
      64 +        result = digest.check(ask(prepared, title, args.interes
         +ts, args.effort), prepared)                                    
      65      except TypeError as e:
      66          # The SDK raises a bare TypeError, not an API error, wh
          en it finds no credential at all.
      67          if "Could not resolve authentication method" not in str
          (e):
  ⎿  Updated tests/test_captions.py +10 -1
      141          raise TypeError('"Could not resolve authentication met
           hod. Expected one of api_key, auth_token, or credentials to be
            set."')
      142 
      143      monkeypatch.setattr(digest, "request", no_credentials)
      144 -    assert cli.main([str(CORPUS / "atlas-5-changes-everything.
          -en.vtt")]) == 2                                               
      144 +    assert cli.main([str(CORPUS / "atlas-5-changes-everything.
          +en.vtt"), "--backend", "api"]) == 2                           
      145      assert "No Claude API credentials found" in capsys.readout
           err().err
      146 +                                                              
      147 +                                                              
      148 +def test_auto_backend_prefers_an_api_key(monkeypatch):        
      149 +    monkeypatch.setenv("ANTHROPIC_API_KEY", "x")              
      150 +    assert digest.backend() == "api"                          
      151 +    monkeypatch.delenv("ANTHROPIC_API_KEY")                   
      152 +    monkeypatch.delenv("ANTHROPIC_AUTH_TOKEN", raising=False) 
      153 +    monkeypatch.setattr(digest.shutil, "which", lambda name: "
          +/usr/bin/claude")                                             
      154 +    assert digest.backend() == "claude-code"                  
  ⎿  Updated README.md +2 -1
      22 
      23  ```
      24  uv sync
      25 -ant auth login            # or: export ANTHROPIC_API_KEY=... (k
         -ey from platform.claude.com/keys/api-keys)                     
      25  uv run watchworthy corpus/i-tested-every-ai-coding-agent.en.vtt
      26  ```
      27 
      28 +It runs through your Claude Code login (`claude -p`), so there'
         +s no key to set up. If `ANTHROPIC_API_KEY` is set, it calls the
         + Claude API instead; `--backend api` or `--backend claude-code`
         + picks one explicitly.                                         
      29 +                                                               
      30  Give it a WebVTT captions file. If `NAME.sponsorblock.json` sit
          s next to `NAME.en.vtt`, the segments it marks are cut before C
          laude reads anything, so sponsor reads never make it into the d
          igest. The digest has:
      31 
      32  - **a verdict**: watch it, watch these parts (with timestamps),
           or skip it, plus how many minutes are actually worth your time

● Tests pass. Now a real run on the 47-minute video from your story:

  Ran 1 shell command (ctrl+o to expand)

● It ran in 58 seconds. Here's the digest as you'd see it, then a score against
  the planted answers:

  Ran 1 shell command (ctrl+o to expand)

● watchworthy now runs through your Claude Code login, with no API key needed. I
  just ran it that way on the 47-minute video from your README, and it took 58
  seconds:

  uv run watchworthy corpus/i-tested-every-ai-coding-agent.en.vtt

  If no ANTHROPIC_API_KEY is set, it hands the request to claude -p, Claude
  Code's non-interactive mode, which uses your existing login. Claude gets no
  tools and no project files, only the transcript. Each digest counts toward
  your Claude Code usage limits, not a separate bill. If you ever get an API
  key, it switches to the API automatically; --backend api or --backend 
  claude-code forces one. All 27 tests pass.

  How the digest did against the story in your README:
  - Verdict: "Watch parts: about 3 minutes" of a 47-minute video, namely
    29:21–32:00.
  - The flag: it gave quill run --lock-tests exactly, and it matches the
    captions character for character.
  - The config file: it said the config file at 30:39 is only on screen, and
    that the setting's name is never spoken, so you need to look.
  - The benchmark claim: "20 points higher on every benchmark" is labelled
    Unverified, noting that he can't name the benchmark and only has a chart.
  - The affiliate link: it's labelled Promotional, with a warning to weigh it
    against his final pick of Quill.

  Scored against corpus/planted.json:
  - Exact strings: 11 of 13. The two missing ones are in the VPN sponsor read,
    which is cut on purpose.
  - Claims with the planted label within 20 seconds: 15 of 25. Four of the
    misses are also in the sponsor read. Of the other six:
    - Timestamps too far off (2): the label was right but the time was more than
      20 seconds out. The transcript Claude reads is grouped into 30-second
      paragraphs, so its timestamps are coarse.
    - Merged into another claim (1): "Lumen has the nicest interface" was folded
      into a combined claim about three minutes early.
    - Label disagreements (2): the corpus calls the "20 points" line Opinion
      where the digest says Unverified, and "Lumen is free for open source
      maintainers" Unverified where the digest says Anecdote. Either label would
      still stop you repeating them.
    - Missed (1): "Benchmarks tell you how good an agent is at benchmarks"
      didn't appear at all.
  - On-screen-only stretches: 3 of 3, each with a sensible guess at what's
    shown.

  One weakness: it also listed whole sentences, like the context-window figures,
  under "exact strings", which clutters that section.

  Next I can make timestamps more precise by using shorter paragraphs, and limit
  "exact strings" to things you'd actually type. Then I'd rerun the score on
  all five sample videos, about a minute each. Nothing is committed yet.

✻ Crunched for 2m 9s · done 7:12 PM