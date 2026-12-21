import re
from pathlib import Path

from greenlint.models import Rule, Finding

SOURCE_SUFFIXES = {".py", ".js", ".ts", ".java", ".sql"}
SELECT_STAR = re.compile(r"\bselect\s+\*", re.IGNORECASE)
COMMENT_PREFIXES = ("#", "//", "--")


class SelectStar(Rule):
    id = "P2"
    name = "SELECT *"
    category = "Code"
    severity = "low"
    why = ("SELECT * fetches columns the code never reads, so more data moves "
           "across the network than the task needs.")
    fix = "Select only the columns you need, e.g. SELECT id, email FROM users."
    source = "https://patterns.greensoftware.foundation/"

    def applies(self, repo):
        return any(
            path.is_file() and path.suffix.lower() in SOURCE_SUFFIXES
            for path in repo.rglob("*")
            if ".git" not in path.parts
        )

    def check(self, repo):
        findings = []
        for path in sorted(repo.rglob("*")):
            if not path.is_file() or ".git" in path.parts:
                continue
            if path.suffix.lower() not in SOURCE_SUFFIXES:
                continue
            relative = str(path.relative_to(repo))
            lines = path.read_text(errors="ignore").splitlines()
            for number, line in enumerate(lines, start=1):
                stripped = line.strip()
                if not stripped or stripped.startswith(COMMENT_PREFIXES):
                    continue
                if SELECT_STAR.search(stripped):
                    findings.append(Finding(relative, number, stripped))
        return findings
