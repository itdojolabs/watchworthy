import subprocess
from types import SimpleNamespace

import pytest

from watchworthy import digest


class ModelCallInTest(RuntimeError):
    pass


def _refuse(*args, **kwargs):
    raise ModelCallInTest("a test tried to call a model; patch digest.request instead")


@pytest.fixture(autouse=True)
def no_model_calls(monkeypatch):
    monkeypatch.setattr(digest.anthropic, "Anthropic", _refuse)
    # Replace digest's view of subprocess, so the real subprocess.run stays usable elsewhere.
    monkeypatch.setattr(digest, "subprocess",
                        SimpleNamespace(run=_refuse, TimeoutExpired=subprocess.TimeoutExpired))
