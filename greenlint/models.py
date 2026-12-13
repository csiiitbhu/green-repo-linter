from dataclasses import dataclass
from pathlib import Path


@dataclass
class Finding:
    file: str   # path relative to the repo root, e.g. "Dockerfile"
    line: int   # line number (use 0 if the problem is not on one line)
    text: str   # the text that triggered the rule


class Rule:
    id = ""          # "D1"
    name = ""        # "Heavy base image"
    category = ""    # "Docker"
    severity = ""    # "high", "medium" or "low"
    why = ""         # one sentence: why this wastes energy
    fix = ""         # one sentence: what to do instead
    source = ""      # link that backs up the "why"

    def applies(self, repo: Path) -> bool:
        """Return False if this rule makes no sense for the repo."""
        return True

    def check(self, repo: Path) -> list:
        """Return a list of Finding objects (empty list = all good)."""
        raise NotImplementedError