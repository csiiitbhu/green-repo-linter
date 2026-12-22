from pathlib import Path

from greenlint.models import Finding, Rule

MAX_IMAGE_SIZE_BYTES = 200 * 1024  # 200 KB

IMAGE_EXTENSIONS = {
    ".png",
    ".jpg",
    ".jpeg",
    ".gif",
}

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


def _is_web_project(repo_path: Path) -> bool:
    if (repo_path / "package.json").is_file():
        return True

    for root, dirnames, filenames in repo_path.walk(top_down=True):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        if any(filename.lower().endswith(".html") for filename in filenames):
            return True

    return False


class UnoptimisedImagesRule(Rule):
    id = "W1"
    name = "Unoptimised images"
    category = "Web"
    severity = "medium"
    why = (
        "Oversized raster images increase page weight, network data transfer, and client "
        "decoding energy across web visits."
    )
    fix = (
        "Compress images, resize them to display dimensions, or convert them to modern "
        "formats like WebP or AVIF, keeping assets under 200 KB when practical."
    )
    source = "https://patterns.greensoftware.foundation/ and https://www.w3.org/TR/web-sustainability-guidelines/"

    def applies(self, repo: Path) -> bool:
        repo_path = Path(repo)
        if not repo_path.exists() or not repo_path.is_dir():
            return False
        return _is_web_project(repo_path)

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

                if file_path.suffix.lower() not in IMAGE_EXTENSIONS:
                    continue

                try:
                    size_bytes = file_path.stat(follow_symlinks=False).st_size
                except OSError:
                    continue

                if size_bytes > MAX_IMAGE_SIZE_BYTES:
                    rel_path = file_path.relative_to(repo_path).as_posix()
                    size_kb = size_bytes / 1024
                    findings.append(
                        Finding(
                            file=rel_path,
                            line=0,
                            text=f"{rel_path} ({size_kb:.1f} KB > 200 KB limit)",
                        )
                    )

        return findings