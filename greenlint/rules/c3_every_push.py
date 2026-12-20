import re
from greenlint.models import Rule, Finding

ON_LINE = re.compile(r'^["\']?on["\']?\s*:')
PUSH = re.compile(
    r'(?m)(?:^[ \t]*push[ \t]*:'
    r'|^[ \t]*-[ \t]*push[ \t]*$'
    r'|^["\']?on["\']?[ \t]*:.*\bpush\b)'
)
PATHS = re.compile(r"(?m)^[ \t]*paths(?:-ignore)?[ \t]*:")
TAGS = re.compile(r"(?m)^[ \t]*tags(?:-ignore)?[ \t]*:")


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


class RunsOnEveryPush(Rule):
    id = "C3"
    name = "Runs on every push"
    category = "CI"
    severity = "medium"
    why = "Even a README typo starts a full build and test run."
    fix = "Add paths filters so CI runs only when relevant files change."
    source = "https://docs.github.com/en/actions/writing-workflows/choosing-when-your-workflow-runs/events-that-trigger-workflows#running-your-workflow-only-when-a-push-affects-specific-files"

    def applies(self, repo):
        return any(repo.glob(".github/workflows/*.y*ml"))

    def check(self, repo):
        findings = []
        for path in sorted(repo.glob(".github/workflows/*.y*ml")):
            number, block = on_block(path.read_text(errors="ignore").splitlines())
            if number is None:
                continue
            joined = "\n".join(block)
            # when unsure, do not flag: filters or tag-only pushes are fine
            if not PUSH.search(joined) or PATHS.search(joined) or TAGS.search(joined):
                continue
            for offset, line in enumerate(block):
                if PUSH.search(line):
                    rel = path.relative_to(repo).as_posix()
                    findings.append(Finding(rel, number + offset, line.strip()))
                    break
        return findings