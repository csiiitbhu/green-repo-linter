from pathlib import Path

from greenlint.models import Finding
from greenlint.rules.w1_unoptimised_images import (
    MAX_IMAGE_SIZE_BYTES,
    UnoptimisedImagesRule,
)


def _write_bytes(path: Path, size_bytes: int) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"\x00" * size_bytes)
    return path


def test_w1_applies_only_to_web_repos(tmp_path: Path) -> None:
    rule = UnoptimisedImagesRule()
    assert rule.id == "W1"
    assert rule.applies(tmp_path / "missing") is False

    # Pure Python repo with no package.json or .html file -> does not apply
    py_repo = tmp_path / "py_repo"
    (py_repo / "main.py").parent.mkdir(parents=True)
    (py_repo / "main.py").write_text("print('hello')\n", encoding="utf-8")
    assert rule.applies(py_repo) is False

    # Repo with index.html -> applies
    html_repo = tmp_path / "html_repo"
    (html_repo / "index.html").parent.mkdir(parents=True)
    (html_repo / "index.html").write_text("<h1>Hi</h1>", encoding="utf-8")
    assert rule.applies(html_repo) is True


def test_w1_flags_oversized_images_in_web_repo(tmp_path: Path) -> None:
    (tmp_path / "package.json").write_text('{"name": "site"}', encoding="utf-8")
    heavy_png = _write_bytes(
        tmp_path / "assets" / "hero.png", MAX_IMAGE_SIZE_BYTES + 1024
    )
    heavy_jpg = _write_bytes(
        tmp_path / "assets" / "banner.JPG", MAX_IMAGE_SIZE_BYTES + 1
    )

    rule = UnoptimisedImagesRule()
    findings = rule.check(tmp_path)

    flagged_files = [f.file for f in findings]
    assert flagged_files == [
        heavy_jpg.relative_to(tmp_path).as_posix(),
        heavy_png.relative_to(tmp_path).as_posix(),
    ]
    assert all(isinstance(f, Finding) and f.line == 0 for f in findings)


def test_w1_allows_images_at_or_below_200kb(tmp_path: Path) -> None:
    (tmp_path / "index.html").write_text("<p>ok</p>", encoding="utf-8")
    _write_bytes(tmp_path / "exact_200kb.png", MAX_IMAGE_SIZE_BYTES)
    _write_bytes(tmp_path / "icon.gif", 4096)

    rule = UnoptimisedImagesRule()
    assert rule.check(tmp_path) == []


def test_w1_ignores_heavy_images_in_non_web_repo(tmp_path: Path) -> None:
    _write_bytes(tmp_path / "large.png", MAX_IMAGE_SIZE_BYTES + 5000)

    rule = UnoptimisedImagesRule()
    assert rule.check(tmp_path) == []


def test_w1_skips_ignored_directories_in_web_repo(tmp_path: Path) -> None:
    (tmp_path / "index.html").write_text("<p>web</p>", encoding="utf-8")
    _write_bytes(
        tmp_path / "node_modules" / "dep" / "huge.png", MAX_IMAGE_SIZE_BYTES + 5000
    )

    rule = UnoptimisedImagesRule()
    assert rule.check(tmp_path) == []