import re
from greenlint.models import Rule, Finding

ON_LINE = re.compile(r'^["\']?on["\']?\s*:')
TRIGGER = re.compile(
    r'(?m)(?:^[ \t]*(?:push|pull_request)[ \t]*:'
    r'|^[ \t]*-[ \t]*(?:push|pull_request)[ \t]*$'
    r'|^["\']?on["\']?[ \t]*:.*\b(?:push|pull_request)\b)'
)
CANCEL = re.compile(r"cancel-in-progress\s*:\s*(?:true|\$\{\{)", re.IGNORECASE)


def on_block(lines):
    """Return (line number, lines) of the top-level 'on:' section."""
    for i, line in enumerate(lines):
        if ON_LINE.match(line):
            block = [line]
            for nxt in lines[i + 1:]:
                if nxt.strip() and not nxt.startswith((" ", "\t", "#")):
                    break
                block.append(nxt)
            return i + 1, block
    return None, []


class OutdatedRunsNotCancelled(Rule):
    id = "C2"
    name = "Outdated runs not cancelled"
    category = "CI"
    severity = "medium"
    why = "After a new push, the older run keeps using energy for a result nobody needs."
    fix = "Add a concurrency group with cancel-in-progress: true."
    source = "https://docs.github.com/en/actions/using-jobs/using-concurrency"

    def applies(self, repo):
        return any(repo.glob(".github/workflows/*.y*ml"))

    def check(self, repo):
        findings = []
        for path in sorted(repo.glob(".github/workflows/*.y*ml")):
            text = path.read_text(errors="ignore")
            if CANCEL.search(text):
                continue  # already cancels old runs (or uses an expression)
            number, block = on_block(text.splitlines())
            if number is None or not TRIGGER.search("\n".join(block)):
                continue  # only push / pull_request workflows pile up runs
            rel = path.relative_to(repo).as_posix()
            findings.append(Finding(rel, number, block[0].strip()))
        return findings