from pathlib import Path
from greenlint.rules.c2_no_cancel import OutdatedRunsNotCancelled

SAMPLES = Path(__file__).parent / "sample_repos"


def make_repo(tmp_path, text):
    folder = tmp_path / ".github" / "workflows"
    folder.mkdir(parents=True)
    (folder / "ci.yml").write_text(text)
    return tmp_path


def test_flags_push_without_concurrency(tmp_path):
    text = "on:\n  push:\njobs:\n  t:\n    steps:\n      - run: echo hi\n"
    findings = OutdatedRunsNotCancelled().check(make_repo(tmp_path, text))
    assert len(findings) == 1
    assert findings[0].file == ".github/workflows/ci.yml"
    assert findings[0].line == 1


def test_cancel_in_progress_is_fine(tmp_path):
    text = "on:\n  push:\nconcurrency:\n  group: ci\n  cancel-in-progress: true\n"
    assert OutdatedRunsNotCancelled().check(make_repo(tmp_path, text)) == []


def test_manual_only_workflow_is_fine(tmp_path):
    text = "on:\n  workflow_dispatch:\njobs:\n  t:\n    steps:\n      - run: echo hi\n"
    assert OutdatedRunsNotCancelled().check(make_repo(tmp_path, text)) == []


def test_does_not_apply_without_workflows(tmp_path):
    assert OutdatedRunsNotCancelled().applies(tmp_path) is False


def test_bad_sample_triggers():
    assert len(OutdatedRunsNotCancelled().check(SAMPLES / "bad")) >= 1


def test_good_sample_is_clean():
    assert OutdatedRunsNotCancelled().check(SAMPLES / "good") == []