from greenlint.models import Rule, Finding


class HeavyBaseImage(Rule):
    id = "D1"
    name = "Heavy base image"
    category = "Docker"
    severity = "high"
    why = "Bigger images cost more storage, bandwidth, and time on every build, pull, and deploy."
    fix = "Use a slim or alpine variant, e.g. python:3.12-slim or node:20-alpine."
    source = "https://docs.docker.com/build/building/best-practices/"

    SKIP_IMAGES = ("scratch", "distroless", "busybox")

    HEAVY_IMAGES = {
        "ubuntu", "debian", "centos", "fedora",
        "python", "node", "golang", "ruby", "php",
        "openjdk", "java", "rust", "maven", "gradle", "perl",
    }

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

            # Only the last FROM stage ships in the final image
            last_from = None
            for line_num, raw_line in enumerate(lines, start=1):
                line = raw_line.strip()
                if not line or line.startswith("#"):
                    continue

                parts = line.split()
                if parts[0].upper() == "FROM":
                    last_from = (line_num, line)

            if last_from is None:
                continue

            line_num, line = last_from
            parts = line.split()

            # Grab the image name, skipping flags like --platform=linux/amd64
            image = None
            for part in parts[1:]:
                if not part.startswith("--"):
                    image = part
                    break

            # Skip variables like $BASE_IMAGE (when unsure, do not flag)
            if not image or "$" in image:
                continue

            image_lower = image.lower()

            # Always skip ultra-small images
            if any(skip in image_lower for skip in self.SKIP_IMAGES):
                continue

            # Remove @sha256:... digest if present, then split name and tag
            image_no_digest = image_lower.split("@")[0]
            if ":" in image_no_digest:
                name_part, tag_part = image_no_digest.split(":", 1)
            else:
                name_part, tag_part = image_no_digest, ""

            # Already lightweight -> skip
            if "slim" in tag_part or "alpine" in tag_part:
                continue

            # Handle registry prefixes like docker.io/library/python
            base_name = name_part.split("/")[-1]

            if base_name in self.HEAVY_IMAGES:
                findings.append(Finding(rel, line_num, line))

        return findings