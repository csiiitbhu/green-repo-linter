import subprocess
from pathlib import Path

import pytest

from greenlint.models import Finding, Rule
from greenlint.runner import CloneError, open_repo, run_rules


def git(*args, cwd):
    subprocess.run(
        ["git", *args],
        cwd=cwd,
        check=True,
        capture_output=True,
        text=True,
    )


def test_open_repo_uses_a_local_folder_as_is(tmp_path):
    marker = tmp_path / "file.txt"
    marker.write_text("hello")

    with open_repo(tmp_path) as repo:
        assert Path(repo) == tmp_path
        assert marker.exists()

    # A local folder must never be cleaned up.
    assert marker.exists()


def test_open_repo_clones_a_remote_into_a_temp_folder(tmp_path):
    source = tmp_path / "source"
    source.mkdir()
    (source / "file.txt").write_text("hello")
    git("init", cwd=source)
    git("add", "file.txt", cwd=source)
    git("-c", "user.name=test", "-c", "user.email=test@example.com",
        "commit", "-m", "init", cwd=source)

    with open_repo(source.as_uri()) as repo:
        assert Path(repo) != source
        assert (Path(repo) / "file.txt").read_text() == "hello"
        cloned = Path(repo)

    assert not cloned.exists()


def test_open_repo_raises_clone_error_for_a_bad_target(tmp_path):
    missing = tmp_path / "does-not-exist"

    with pytest.raises(CloneError):
        with open_repo(str(missing)):
            pass


def test_run_rules_only_returns_rules_that_apply(monkeypatch, tmp_path):
    class Applies(Rule):
        id = "T1"
        name = "Test rule"

        def applies(self, repo):
            return True

        def check(self, repo):
            return [Finding("file.txt", 1, "boom")]

    class Skips(Rule):
        id = "T2"
        name = "Skipped rule"

        def applies(self, repo):
            return False

        def check(self, repo):
            raise AssertionError("check() must not run when applies() is False")

    monkeypatch.setattr("greenlint.runner.load_rules", lambda: [Applies(), Skips()])

    results = run_rules(tmp_path)

    assert len(results) == 1
    rule, findings = results[0]
    assert isinstance(rule, Applies)
    assert findings == [Finding("file.txt", 1, "boom")]
