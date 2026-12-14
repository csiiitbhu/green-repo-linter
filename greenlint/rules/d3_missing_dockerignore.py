from greenlint.models import Rule, Finding


class MissingDockerignore(Rule):
    id = "D3"
    name = "Missing .dockerignore"
    category = "Docker"
    severity = "medium"
    why = "Without .dockerignore, folders like .git and node_modules are sent to the Docker builder and can bloat the image."
    fix = "Add a .dockerignore file next to the Dockerfile listing .git, node_modules, venv, and similar folders."
    source = "https://docs.docker.com/build/building/best-practices/"

    def applies(self, repo):
        return any(
            p.is_file() and ".git" not in p.parts
            for p in repo.rglob("Dockerfile*")
        )

    def check(self, repo):
        findings = []
        checked_folders = set()

        for dockerfile in sorted(repo.rglob("Dockerfile*")):
            if not dockerfile.is_file() or ".git" in dockerfile.parts:
                continue

            folder = dockerfile.parent
            if folder in checked_folders:
                continue
            checked_folders.add(folder)

            if not (folder / ".dockerignore").exists():
                rel = dockerfile.relative_to(repo).as_posix()
                findings.append(
                    Finding(rel, 0, "No .dockerignore found next to Dockerfile")
                )

        return findings