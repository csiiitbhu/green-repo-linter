import re
from greenlint.models import Rule, Finding


class NoMultiStageBuild(Rule):
    id = "D2"
    name = "No multi-stage build"
    category = "Docker"
    severity = "medium"
    why = "Build tools and compilers stay inside a single-stage image and make the final image much larger than needed."
    fix = "Use a multi-stage build: build in stage 1 (FROM ... AS builder) and copy only the output into a small final stage."
    source = "https://docs.docker.com/build/building/multi-stage/"

    BUILD_PATTERNS = [
        r"\bgcc\b",
        r"\bbuild-essential\b",
        r"\bnpm\s+run\s+build\b",
        r"\bmvn\s+package\b",
    ]

    def applies(self, repo):
        return any(
            p.is_file() and ".git" not in p.parts
            for p in repo.rglob("Dockerfile*")
        )

    def check(self, repo):
        findings = []

        for dockerfile in sorted(repo.rglob("Dockerfile*")):
            if not dockerfile.is_file() or ".git" in dockerfile.parts:
                continue

            rel = dockerfile.relative_to(repo).as_posix()
            lines = dockerfile.read_text(encoding="utf-8", errors="ignore").splitlines()

            clean_lines = []
            for line_num, raw_line in enumerate(lines, start=1):
                line = raw_line.strip()
                if not line or line.startswith("#"):
                    continue
                clean_lines.append((line_num, line))

            from_count = sum(
                1 for _, line in clean_lines
                if re.match(r"^FROM\s+", line, re.IGNORECASE)
            )

            # Skip if already multi-stage (2+ FROM) or not a valid Dockerfile (0 FROM)
            if from_count != 1:
                continue

            for line_num, line in clean_lines:
                if any(re.search(pat, line, re.IGNORECASE) for pat in self.BUILD_PATTERNS):
                    findings.append(Finding(rel, line_num, line))
                    break

        return findings