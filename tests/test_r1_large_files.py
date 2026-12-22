from pathlib import Path

from greenlint.models import Finding
from greenlint.rules.r1_large_files import MAX_FILE_SIZE_BYTES, LargeFilesRule


def _write_bytes(path: Path, size_bytes: int) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"a" * size_bytes)
    return path


def test_r1_metadata_and_applies(tmp_path: Path) -> None:
    rule = LargeFilesRule()
    assert rule.id == "R1"
    assert rule.applies(tmp_path) is True
    assert rule.applies(tmp_path / "does_not_exist") is False


def test_r1_flags_file_strictly_over_5mb(tmp_path: Path) -> None:
    oversized = _write_bytes(tmp_path / "assets" / "bundle.bin", MAX_FILE_SIZE_BYTES + 1)

    rule = LargeFilesRule()
    findings = rule.check(tmp_path)

    assert len(findings) == 1
    assert isinstance(findings[0], Finding)
    assert findings[0].file == oversized.relative_to(tmp_path).as_posix()
    assert findings[0].line == 0
    assert "bundle.bin" in findings[0].text


def test_r1_allows_file_at_or_below_5mb(tmp_path: Path) -> None:
    _write_bytes(tmp_path / "exact_5mb.dat", MAX_FILE_SIZE_BYTES)
    _write_bytes(tmp_path / "small.txt", 1024)

    rule = LargeFilesRule()
    assert rule.check(tmp_path) == []


def test_r1_skips_ignored_directories(tmp_path: Path) -> None:
    _write_bytes(tmp_path / ".git" / "objects" / "pack" / "huge.pack", MAX_FILE_SIZE_BYTES + 10)
    _write_bytes(tmp_path / "node_modules" / "pkg" / "huge.js", MAX_FILE_SIZE_BYTES + 10)
    _write_bytes(tmp_path / ".venv" / "Lib" / "huge.pyd", MAX_FILE_SIZE_BYTES + 10)

    rule = LargeFilesRule()
    assert rule.check(tmp_path) == []