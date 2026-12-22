from pathlib import Path

from greenlint.models import Finding
from greenlint.rules.r2_generated_files import GeneratedFilesRule


def test_r2_metadata_and_applies(tmp_path: Path) -> None:
    rule = GeneratedFilesRule()
    assert rule.id == "R2"
    assert rule.applies(tmp_path) is True
    assert rule.applies(tmp_path / "missing_dir") is False


def test_r2_flags_missing_gitignore(tmp_path: Path) -> None:
    (tmp_path / "README.md").write_text("# Repo\n", encoding="utf-8")

    rule = GeneratedFilesRule()
    findings = rule.check(tmp_path)

    assert len(findings) == 1
    assert isinstance(findings[0], Finding)
    assert findings[0].file == ".gitignore"
    assert findings[0].line == 0


def test_r2_flags_generated_dirs_without_descending_inside(tmp_path: Path) -> None:
    (tmp_path / ".gitignore").write_text("venv/\n", encoding="utf-8")
    (tmp_path / "node_modules" / "pkg" / "subpkg").mkdir(parents=True)
    (tmp_path / "app" / "__pycache__").mkdir(parents=True)

    rule = GeneratedFilesRule()
    findings = rule.check(tmp_path)

    flagged_files = [f.file for f in findings]
    assert flagged_files == ["node_modules", "app/__pycache__"]
    assert all(f.line == 0 for f in findings)


def test_r2_clean_repo_passes(tmp_path: Path) -> None:
    (tmp_path / ".gitignore").write_text("venv/\n__pycache__/\n", encoding="utf-8")
    (tmp_path / ".git" / "objects").mkdir(parents=True)
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "app.py").write_text("print('hi')\n", encoding="utf-8")

    rule = GeneratedFilesRule()
    assert rule.check(tmp_path) == []