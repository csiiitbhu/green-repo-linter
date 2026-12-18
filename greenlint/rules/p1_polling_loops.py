import re
from pathlib import Path

from greenlint.models import Rule, Finding

WHILE_LOOP = re.compile(r"^(\s*)while\s+True\s*:")
SLEEP_CALL = re.compile(r"(?:time\.)?sleep\(\s*(\d+(?:\.\d+)?)\s*\)")


class PollingLoops(Rule):
    id = "P1"
    name = "Polling loops"
    category = "Code"
    severity = "medium"
    why = ("A loop that wakes every few seconds keeps the CPU busy and burns "
           "electricity checking for something that rarely changes.")
    fix = ("Use events or webhooks, or poll with an interval of 5 seconds or "
           "more and add backoff.")
    source = "https://patterns.greensoftware.foundation/"

    def applies(self, repo):
        return any(repo.rglob("*.py"))

    def check(self, repo):
        findings = []
        for path in sorted(repo.rglob("*.py")):
            if ".git" in path.parts:
                continue
            relative = str(path.relative_to(repo))
            lines = path.read_text(errors="ignore").splitlines()
            for number, line in enumerate(lines, start=1):
                match = WHILE_LOOP.match(line)
                if not match:
                    continue
                base = len(match.group(1))
                for offset, body in enumerate(lines[number:], start=number + 1):
                    if not body.strip():
                        continue
                    if len(body) - len(body.lstrip()) <= base:
                        break
                    if body.lstrip().startswith("#"):
                        continue
                    sleep = SLEEP_CALL.search(body)
                    if sleep is None:
                        continue
                    if float(sleep.group(1)) < 5:
                        findings.append(Finding(relative, offset, body.strip()))
                    break
        return findings
