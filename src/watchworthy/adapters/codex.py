from .prompt import run_cli


class CodexAdapter:
    def run(self, name: str, cut_captions: str) -> dict:
        return run_cli(["codex", "exec", "-"], cut_captions)
