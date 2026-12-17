from greenlint.rules.d1_heavy_base import HeavyBaseImage


def make_dockerfile(tmp_path, content):
    (tmp_path / "Dockerfile").write_text(content, encoding="utf-8")
    return tmp_path


def test_flags_heavy_os_image(tmp_path):
    repo = make_dockerfile(tmp_path, "FROM ubuntu:24.04\nWORKDIR /app\n")
    findings = HeavyBaseImage().check(repo)
    assert len(findings) == 1
    assert findings[0].file == "Dockerfile"
    assert findings[0].line == 1


def test_flags_full_language_image(tmp_path):
    repo = make_dockerfile(tmp_path, "FROM python:3.12\n")
    findings = HeavyBaseImage().check(repo)
    assert len(findings) == 1
    assert findings[0].line == 1


def test_flags_image_with_platform_and_as_alias(tmp_path):
    repo = make_dockerfile(tmp_path, "FROM --platform=linux/amd64 node:20 AS builder\n")
    findings = HeavyBaseImage().check(repo)
    assert len(findings) == 1


def test_passes_slim_and_alpine_images(tmp_path):
    content = "FROM python:3.12-slim AS builder\nFROM node:20-alpine\n"
    assert HeavyBaseImage().check(make_dockerfile(tmp_path, content)) == []


def test_skips_scratch_distroless_and_busybox(tmp_path):
    content = (
        "FROM scratch\n"
        "FROM gcr.io/distroless/python3\n"
        "FROM busybox:latest\n"
    )
    assert HeavyBaseImage().check(make_dockerfile(tmp_path, content)) == []


def test_ignores_comments_and_variables(tmp_path):
    content = "# FROM ubuntu:24.04\nFROM $BASE_IMAGE\n"
    assert HeavyBaseImage().check(make_dockerfile(tmp_path, content)) == []


def test_does_not_apply_without_dockerfile(tmp_path):
    assert HeavyBaseImage().applies(tmp_path) is False