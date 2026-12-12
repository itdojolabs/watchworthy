import json
import os

from . import AdapterError, validate


class FakeAdapter:
    def __init__(self, recorded_dir="tests/recorded"):
        self.recorded_dir = recorded_dir
        self._response = None
        self.received = None

    @classmethod
    def from_response(cls, response: dict):
        adapter = cls()
        adapter._response = response
        return adapter

    def run(self, name: str, cut_captions: str) -> dict:
        self.received = cut_captions
        if self._response is not None:
            return validate(self._response)
        path = os.path.join(self.recorded_dir, f"{name}.json")
        try:
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
        except (OSError, ValueError) as e:
            raise AdapterError(f"no usable recording at {path}: {e}") from e
        return validate(data)
