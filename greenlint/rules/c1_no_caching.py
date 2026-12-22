import re
from greenlint.models import Rule, Finding

# Commands that download and install dependencies
INSTALL = re.compile(
    r"(npm\s+(ci|install)\b|yarn\s+install\b|pip3?\s+install\b"
    r"|\bmvn\s|\bgradle\s|\./gradlew\b)"
)

# Signs that caching is already on
CACHE = re.compile(
    r"actions/cache|^\s*-?\s*cache\s*:\s*(?!false\b)\S|setup-gradle",
    re.IGNORECASE | re.MULTILINE,
)


class NoDependencyCaching(Rule):
    id = "C1"
    name = "No dependency caching"
    category = "CI"
    severity = "high"
    why = "Without caching, every run downloads and installs all dependencies again."
    fix = "Turn on caching, e.g. add cache: pip to actions/setup-python."
    source = "https://docs.github.com/en/actions/using-workflows/caching-dependencies-to-speed-up-workflows"

    def applies(self, repo):
        return any(repo.glob(".github/workflows/*.y*ml"))

    def check(self, repo):
        findings = []
        for path in sorted(repo.glob(".github/workflows/*.y*ml")):
            text = path.read_text(errors="ignore")
            if self._has_cache(text):
                continue  # caching found, so do not flag
            for number, line in enumerate(text.splitlines(), start=1):
                if line.strip().startswith("#"):
                    continue
                if INSTALL.search(line):
                    rel = path.relative_to(repo).as_posix()
                    findings.append(Finding(rel, number, line.strip()))
                    break  # one finding per file is enough
        return findings

    def _has_cache(self, text):
        return bool(CACHE.search(text))