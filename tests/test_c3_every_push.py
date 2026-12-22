from pathlib import Path
from greenlint.rules.c3_every_push import RunsOnEveryPush

SAMPLES = Path(__file__).parent / "sample_repos"


def make_repo(tmp_path, text):
    folder = tmp_path / ".github" / "workflows"
    folder.mkdir(parents=True)
    (folder / "ci.yml").write_text(text)
    return tmp_path


def test_flags_push_without_paths(tmp_path):
    findings = RunsOnEveryPush().check(make_repo(tmp_path, "on:\n  push:\n"))
    assert len(findings) == 1
    assert findings[0].line == 2


def test_flags_inline_push(tmp_path):
    findings = RunsOnEveryPush().check(make_repo(tmp_path, "on: [push, pull_request]\n"))
    assert len(findings) == 1
    assert findings[0].line == 1


def test_paths_filter_is_fine(tmp_path):
    text = "on:\n  push:\n    paths:\n      - 'src/**'\n"
    assert RunsOnEveryPush().check(make_repo(tmp_path, text)) == []


def test_paths_ignore_is_fine(tmp_path):
    text = "on:\n  push:\n    paths-ignore:\n      - '**.md'\n"
    assert RunsOnEveryPush().check(make_repo(tmp_path, text)) == []


def test_pull_request_only_is_fine(tmp_path):
    assert RunsOnEveryPush().check(make_repo(tmp_path, "on:\n  pull_request:\n")) == []


def test_docker_push_option_is_not_a_trigger(tmp_path):
    text = (
        "on:\n  pull_request:\njobs:\n  b:\n    steps:\n"
        "      - uses: docker/build-push-action@v5\n"
        "        with:\n          push: true\n"
    )
    assert RunsOnEveryPush().check(make_repo(tmp_path, text)) == []


def test_does_not_apply_without_workflows(tmp_path):
    assert RunsOnEveryPush().applies(tmp_path) is False


def test_bad_sample_triggers():
    assert len(RunsOnEveryPush().check(SAMPLES / "bad")) >= 1


def test_good_sample_is_clean():
    assert RunsOnEveryPush().check(SAMPLES / "good") == []