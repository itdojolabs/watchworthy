"""Build the sample corpus from the scripts in corpus/scripts/.

Every video in corpus/ is made up. Each script is the words of one invented
video; this file turns it into what a real download looks like: an English
WebVTT captions file and the SponsorBlock segments for the video, in the
shape SponsorBlock's API returns them. It also writes corpus/planted.json,
the answers planted on purpose: every claim with its label, every exact
string, every stretch where something is only on screen, and the seconds
SponsorBlock marks. A fixed seed means every run writes the same files.

Run it from the repository root with any Python 3.9 or later:

    python3 corpus/generate.py           (every script)
    python3 corpus/generate.py <slug>    (one script; prints its answers instead of writing planted.json)

Script format, one file per video:

    title: <video title>
    channel: <channel name>
    video_id: <11 characters>
    style: clean | auto      (auto: lowercase, no punctuation, like auto-captions)
    wpm: <speaking pace>
    ---
    ## talk
    Paragraphs of speech. A paragraph that starts "Name: " is that speaker's.
    ## intro | sponsor | selfpromo | interaction | outro   [mute] [pre=S] [post=S]
    Speech SponsorBlock marks with that category. pre/post widen the segment.
    ## screen <seconds> | <what only the screen shows>

Inside speech, [[opinion|...]], [[anecdote|...]], [[promotional|...]] and
[[unverified|...]] mark a claim, and [[string|exact]] or
[[string|exact|heard]] marks an exact string; with a heard form, the
captions carry the heard form, as auto-captions mishear.
"""

import json
import random
import re
import sys
from pathlib import Path

SEED = 42
CORPUS = Path(__file__).resolve().parent
LABELS = {"opinion", "anecdote", "promotional", "unverified"}
CATEGORIES = {"intro", "sponsor", "selfpromo", "interaction", "outro"}
MARK = re.compile(r"\[\[([a-z]+)\|([^\]|]+)(?:\|([^\]]+))?\]\]")


def parse(path):
    head, body = path.read_text().split("\n---\n", 1)
    meta = dict(line.split(": ", 1) for line in head.strip().splitlines())
    blocks = []
    for chunk in re.split(r"^## ", body, flags=re.M)[1:]:
        header, _, text = chunk.partition("\n")
        words = header.split("|", 1)[0].split()
        block = {"kind": words[0], "text": text.strip(), "mute": "mute" in words}
        for word in words[1:]:
            if "=" in word:
                key, value = word.split("=")
                block[key] = float(value)
        if block["kind"] == "screen":
            block["seconds"] = float(words[1])
            block["shows"] = header.split("|", 1)[1].strip()
        elif block["kind"] != "talk" and block["kind"] not in CATEGORIES:
            sys.exit(f"{path.name}: unknown block '## {header}'")
        blocks.append(block)
    return meta, blocks


def caption_text(text, auto):
    if auto:
        text = re.sub(r"[^\w\s'.%$-]|(?<!\d)\.|\.(?!\d)", " ", text.lower())
    return re.sub(r"\s+", " ", text).strip()


def stamp(seconds):
    ms = round(seconds * 1000)
    return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02}.{ms % 1000:03}"


def build(path):
    rng = random.Random(f"{SEED}:{path.stem}")  # per video, so adding a script leaves the others unchanged
    meta, blocks = parse(path)
    auto = meta.get("style") == "auto"
    seconds_per_word = 60 / float(meta["wpm"])
    clock, cues, segments = 1.0, [], []
    planted = {"title": meta["title"], "channel": meta["channel"], "video_id": meta["video_id"],
               "style": meta.get("style", "clean"), "claims": [], "exact_strings": [], "screen_only": []}
    for block in blocks:
        start = clock
        if block["kind"] == "screen":
            planted["screen_only"].append({"t": round(clock), "seconds": block["seconds"], "shows": block["shows"]})
            clock += block["seconds"]
            continue
        for paragraph in block["text"].split("\n\n"):
            paragraph = " ".join(paragraph.split())
            voice, _, speech = paragraph.partition(": ") if re.match(r"^[A-Z][a-z]+: ", paragraph) else ("", "", paragraph)
            # Plain words with the markers kept as single tokens, so each marker's time is its first word's.
            tokens = re.findall(r"\[\[.*?\]\]\S*|\S+", speech)
            i = 0
            while i < len(tokens):
                size = rng.randint(7, 12)
                chunk, words = [], 0
                for token in tokens[i:i + size]:
                    found = MARK.match(token)
                    tail = token[found.end():] if found else ""
                    if found:
                        label, exact, heard = found.groups()
                        if label == "string":
                            entry = {"text": exact, "t": round(clock)}
                            if heard:
                                entry["heard"] = heard
                            planted["exact_strings"].append(entry)
                            chunk.append((heard or exact) + tail)
                        elif label in LABELS:
                            planted["claims"].append({"label": label.capitalize(), "text": exact, "t": round(clock)})
                            chunk.append(exact + tail)
                        else:
                            sys.exit(f"{path.name}: unknown marker [[{label}|...]]")
                    else:
                        chunk.append(token)
                    words += len(chunk[-1].split())
                duration = words * seconds_per_word * rng.uniform(0.9, 1.1)
                text = caption_text(" ".join(chunk), auto)
                cues.append((clock, clock + duration, f"<v {voice}>{text}" if voice else text))
                clock += duration + rng.uniform(0.05, 0.4)
                i += size
        if block["kind"] in CATEGORIES:
            segments.append({
                "category": block["kind"],
                "actionType": "mute" if block["mute"] else "skip",
                "segment": [round(max(0.0, start - block.get("pre", 0)), 3), round(clock + block.get("post", 0), 3)],
                "UUID": "%064x" % rng.getrandbits(256) + "7",
                "locked": 0,
                "votes": rng.randint(0, 40),
                "description": "",
            })
    duration = round(clock + 2.0, 3)
    for segment in segments:
        segment["videoDuration"] = duration
    slug = path.stem
    lines = ["WEBVTT", "Kind: captions", "Language: en", ""]
    for begin, end, text in cues:
        lines += [f"{stamp(begin)} --> {stamp(end)}", text, ""]
    (CORPUS / f"{slug}.en.vtt").write_text("\n".join(lines))
    sponsorblock = CORPUS / f"{slug}.sponsorblock.json"
    if segments:
        sponsorblock.write_text(json.dumps(segments, indent=2) + "\n")
    elif sponsorblock.exists():
        sponsorblock.unlink()  # SponsorBlock answers 404 for a video nobody has marked, so there is no file.
    marked = sorted(s["segment"] for s in segments)
    merged = []
    for begin, end in marked:
        if merged and begin <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], end)
        else:
            merged.append([begin, end])
    planted["duration"] = duration
    planted["sponsorblock_seconds"] = round(sum(end - begin for begin, end in merged), 3)
    return slug, planted


def main():
    only = sys.argv[1:]  # name scripts to build just those, leaving planted.json alone
    paths = [CORPUS / "scripts" / f"{slug}.md" for slug in only] or sorted((CORPUS / "scripts").glob("*.md"))
    planted = dict(build(path) for path in paths)
    if only:
        print(json.dumps(planted, indent=2))
    else:
        (CORPUS / "planted.json").write_text(json.dumps(planted, indent=2) + "\n")
    for slug, entry in planted.items():
        labels = {}
        for claim in entry["claims"]:
            labels[claim["label"]] = labels.get(claim["label"], 0) + 1
        print(f"{slug}: {entry['duration'] / 60:.1f} min, {entry['sponsorblock_seconds']:.0f} s marked by SponsorBlock, "
              f"{len(entry['claims'])} claims {labels}, {len(entry['exact_strings'])} exact strings, "
              f"{len(entry['screen_only'])} on-screen only")


if __name__ == "__main__":
    main()
