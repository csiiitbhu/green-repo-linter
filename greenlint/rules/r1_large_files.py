from pathlib import Path

from greenlint.models import Finding, Rule

MAX_FILE_SIZE_BYTES = 5 * 1024 * 1024  # 5 MB

SKIP_DIRS = {
    ".git",
    "node_modules",
    "venv",
    ".venv",
    "__pycache__",
    ".pytest_cache",
    "build",
    "dist",
}


class LargeFilesRule(Rule):
    id = "R1"
    name = "Large files"
    category = "Repo"
    severity = "medium"
    why = (
        "Large files bloat Git history, slowing clones and CI runs while increasing "
        "storage and data transfer energy."
    )
    fix = (
        "Remove large binary or data files from Git or track them with Git LFS and "
        "exclude unneeded paths in .gitignore."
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

        for root, dirnames, filenames in repo_path.walk(top_down=True):
            dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]

            for filename in sorted(filenames):
                file_path = root / filename
                rel_parts = file_path.relative_to(repo_path).parts
                if any(part in SKIP_DIRS for part in rel_parts):
                    continue

                if not file_path.is_file(follow_symlinks=False):
                    continue

                try:
                    size_bytes = file_path.stat(follow_symlinks=False).st_size
                except OSError:
                    continue

                if size_bytes > MAX_FILE_SIZE_BYTES:
                    rel_path = file_path.relative_to(repo_path).as_posix()
                    size_mb = size_bytes / (1024 * 1024)
                    findings.append(
                        Finding(
                            file=rel_path,
                            line=0,
                            text=f"{rel_path} ({size_mb:.2f} MB > 5 MB limit)",
                        )
                    )

        return findings