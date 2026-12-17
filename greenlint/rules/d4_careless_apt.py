import re
from greenlint.models import Rule, Finding


def parse_instructions(lines):
    """Join multi-line Dockerfile commands ending with '\\' into single strings."""
    instructions = []
    buffer = []
    start_line = None

    for line_num, raw_line in enumerate(lines, start=1):
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue

        if not buffer:
            start_line = line_num

        if line.endswith("\\"):
            buffer.append(line[:-1].strip())
        else:
            buffer.append(line)
            instructions.append((start_line, " ".join(buffer)))
            buffer = []
            start_line = None

    if buffer:
        instructions.append((start_line, " ".join(buffer)))

    return instructions


class CarelessAptGet(Rule):
    id = "D4"
    name = "Careless apt-get"
    category = "Docker"
    severity = "low"
    why = "Extra recommended packages and leftover /var/lib/apt/lists caches stay saved inside the image layer, increasing its size."
    fix = "Add --no-install-recommends to apt-get install and delete /var/lib/apt/lists/* in the same RUN command."
    source = "https://docs.docker.com/build/building/best-practices/"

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

            for line_num, cmd in parse_instructions(lines):
                if not re.match(r"^RUN\s+", cmd, re.IGNORECASE):
                    continue

                # Match "apt-get install" (with optional flags like -y or -qq),
                # without falsely matching "apt-get update && pip install"
                if not re.search(r"\bapt-get\s+(?:-\S+\s+)*install\b", cmd, re.IGNORECASE):
                    continue

                has_no_recommends = "--no-install-recommends" in cmd.lower()
                has_list_cleanup = bool(
                    re.search(r"\brm\b[^&;|]*/var/lib/apt/lists", cmd, re.IGNORECASE)
                )

                if not has_no_recommends or not has_list_cleanup:
                    findings.append(Finding(rel, line_num, cmd))

        return findings