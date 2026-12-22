from pathlib import Path

from greenlint.models import Finding, Rule

GENERATED_DIRS = {
    "node_modules",
    "venv",
    ".venv",
    "__pycache__",
    ".pytest_cache",
    "build",
    "dist",
    ".next",
    "target",
}

SKIP_TRAVERSAL_DIRS = {
    ".git",
}


class GeneratedFilesRule(Rule):
    id = "R2"
    name = "Generated files"
    category = "Repo"
    severity = "medium"
    why = (
        "Committing generated artifacts or dependency folders inflates repository size, "
        "slows clones and CI builds, and wastes storage and transfer energy."
    )
    fix = (
        "Add a root .gitignore and remove generated or dependency directories such as "
        "node_modules, venv, __pycache__, build, or dist from the repository."
    )
    source = "https://patterns.greensoftware.foundation/"

    def applies(self, repo: Path) -> bool:
        repo_path = Path(repo)
        return repo_path.exists() and repo_path.is_dir()

    def check(self, repo: Path) -> list[Finding]:
        repo_path = Path(repo)
        findings: list[Finding] = []

        if not self.applies(repo_path):
            return findings

        if not (repo_path / ".gitignore").is_file():
            findings.append(
                Finding(
                    file=".gitignore",
                    line=0,
                    text="Missing .gitignore file in repository root",
                )
            )

        for root, dirnames, _filenames in repo_path.walk(top_down=True):
            # Do not descend into .git
            dirnames[:] = [d for d in dirnames if d not in SKIP_TRAVERSAL_DIRS]

            matched_dirs = sorted(d for d in dirnames if d in GENERATED_DIRS)
            for dirname in matched_dirs:
                gen_dir_path = root / dirname
                rel_path = gen_dir_path.relative_to(repo_path).as_posix()
                findings.append(
                    Finding(
                        file=rel_path,
                        line=0,
                        text=f"Generated or dependency directory present: {rel_path}",
                    )
                )

            # Prune matched generated directories so we report the top-level
            # offending directory rather than nested subdirectories inside it
            dirnames[:] = [d for d in dirnames if d not in GENERATED_DIRS]

        return findings