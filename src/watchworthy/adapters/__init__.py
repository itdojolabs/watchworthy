"""The model adapter interface.

A model adapter is any object with ``run(self, name, cut_captions) -> dict``.
It returns validated structured output and raises ``AdapterError`` on failure.
"""

VERDICTS = ("Watch", "Jump to", "Skip")
KEYS = {"tldr", "exact_strings", "claims", "verdict", "jump_to"}


class AdapterError(Exception):
    pass


def _str_list(value):
    return isinstance(value, list) and all(isinstance(v, str) for v in value)


def validate(obj) -> dict:
    if not isinstance(obj, dict):
        raise AdapterError("output is not a JSON object")
    if set(obj) != KEYS:
        raise AdapterError(f"keys must be exactly {sorted(KEYS)}")
    if not isinstance(obj["tldr"], str):
        raise AdapterError("tldr must be a string")
    if not _str_list(obj["exact_strings"]):
        raise AdapterError("exact_strings must be a list of strings")
    if not _str_list(obj["jump_to"]):
        raise AdapterError("jump_to must be a list of strings")
    claims = obj["claims"]
    if not isinstance(claims, list):
        raise AdapterError("claims must be a list")
    for c in claims:
        if (
            not isinstance(c, dict)
            or set(c) != {"label", "quote"}
            or not isinstance(c["label"], str)
            or not isinstance(c["quote"], str)
        ):
            raise AdapterError("each claim needs a string label and quote")
    if not isinstance(obj["verdict"], str) or obj["verdict"] not in VERDICTS:
        raise AdapterError(f"verdict must be one of {VERDICTS}")
    return obj
