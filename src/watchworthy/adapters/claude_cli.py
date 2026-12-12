from .prompt import run_cli


class ClaudeCliAdapter:
    def run(self, name: str, cut_captions: str) -> dict:
        return run_cli(["claude", "-p"], cut_captions)
