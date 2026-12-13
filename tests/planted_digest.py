"""A digest built from corpus/planted.json alone, and a stdlib-only checker for digest.SCHEMA."""

import json
from pathlib import Path

from watchworthy import captions, digest

CORPUS = Path(__file__).resolve().parents[1] / "corpus"


def prepared(slug):
    vtt = CORPUS / f"{slug}.en.vtt"
    sb = captions.sidecar(vtt)
    return captions.load(vtt, sb if sb.exists() else None)


def _planted():
    return json.loads((CORPUS / "planted.json").read_text())


def _segments(slug):
    sb = CORPUS / f"{slug}.sponsorblock.json"
    return [s["segment"] for s in json.loads(sb.read_text())] if sb.exists() else []


def planted_digest(slug, verdict="watch_parts"):
    p = _planted()[slug]
    segs = _segments(slug)
    parts = [{"start": 0, "end": 60, "why": "Planted fixture part."}] if verdict == "watch_parts" else []
    return {
        "one_line": "A planted fixture video.",
        "verdict": verdict,
        "verdict_reason": "Fixed reason for the planted fixture.",
        "watch_parts": parts,
        "takeaways": [{"t": 0, "point": "Fixed planted takeaway."}],
        "exact_strings": [
            {"t": e["t"], "text": e.get("heard", e["text"]), "context": "Planted exact string."}
            for e in p["exact_strings"] if not any(a <= e["t"] <= b for a, b in segs)],
        "claims": [{"t": c["t"], "label": c["label"], "claim": c["text"], "note": "Planted claim."}
                   for c in p["claims"]],
        "screen_only": [{"t": s["t"], "probably_shows": s["shows"]} for s in p["screen_only"]],
    }


_TYPES = {"object": dict, "array": list, "string": str, "integer": int, "number": (int, float), "boolean": bool}


def schema_errors(value, schema=None, path="digest"):
    schema = digest.SCHEMA if schema is None else schema
    kind = schema.get("type")
    if kind:
        ok = isinstance(value, _TYPES[kind])
        if kind in ("integer", "number") and isinstance(value, bool):
            ok = False
        if not ok:
            return [f"{path}: expected {kind}, got {type(value).__name__}"]
    errors = []
    if "enum" in schema and value not in schema["enum"]:
        errors.append(f"{path}: {value!r} not in {schema['enum']}")
    if kind == "object":
        props = schema.get("properties", {})
        for k in schema.get("required", []):
            if k not in value:
                errors.append(f"{path}: missing key {k!r}")
        if schema.get("additionalProperties") is False:
            for k in value:
                if k not in props:
                    errors.append(f"{path}: extra key {k!r}")
        for k, sub in props.items():
            if k in value:
                errors += schema_errors(value[k], sub, f"{path}.{k}")
    elif kind == "array" and "items" in schema:
        for i, item in enumerate(value):
            errors += schema_errors(item, schema["items"], f"{path}[{i}]")
    return errors
