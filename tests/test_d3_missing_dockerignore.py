from pathlib import Path
from greenlint.rules.d3_missing_dockerignore import MissingDockerignore

SAMPLES = Path(__file__).parent / "sample_repos"


def test_flags_missing_dockerignore(tmp_path):
    (tmp_path / "Dockerfile").write_text("FROM python:3.12-slim\n")
    findings = MissingDockerignore().check(tmp_path)
    assert len(findings) == 1
    assert findings[0].file == "Dockerfile"
    assert findings[0].line == 0


def test_passes_when_dockerignore_exists(tmp_path):
    (tmp_path / "Dockerfile").write_text("FROM python:3.12-slim\n")
    (tmp_path / ".dockerignore").write_text(".git\nnode_modules\n")
    assert MissingDockerignore().check(tmp_path) == []


def test_checks_subfolder_dockerfiles(tmp_path):
    sub = tmp_path / "backend"
    sub.mkdir()
    (sub / "Dockerfile").write_text("FROM node:20-slim\n")
    findings = MissingDockerignore().check(tmp_path)
    assert len(findings) == 1
    assert findings[0].file == "backend/Dockerfile"


def test_no_duplicate_warning_in_same_folder(tmp_path):
    (tmp_path / "Dockerfile").write_text("FROM python:3.12-slim\n")
    (tmp_path / "Dockerfile.dev").write_text("FROM python:3.12-slim\n")
    findings = MissingDockerignore().check(tmp_path)
    assert len(findings) == 1


def test_does_not_apply_without_dockerfile(tmp_path):
    assert MissingDockerignore().applies(tmp_path) is False


def test_bad_sample_triggers():
    assert len(MissingDockerignore().check(SAMPLES / "bad")) >= 1


def test_good_sample_is_clean():
    assert MissingDockerignore().check(SAMPLES / "good") == []