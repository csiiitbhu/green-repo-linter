from pathlib import Path
from greenlint.rules.c1_no_caching import NoDependencyCaching

SAMPLES = Path(__file__).parent / "sample_repos"


def make_repo(tmp_path, workflow_text):
    folder = tmp_path / ".github" / "workflows"
    folder.mkdir(parents=True)
    (folder / "ci.yml").write_text(workflow_text)
    return tmp_path


def test_flags_install_without_cache(tmp_path):
    repo = make_repo(tmp_path, "jobs:\n  t:\n    steps:\n      - run: npm ci\n")
    findings = NoDependencyCaching().check(repo)
    assert len(findings) == 1
    assert findings[0].file == ".github/workflows/ci.yml"
    assert findings[0].line == 4


def test_cache_option_is_fine(tmp_path):
    text = (
        "steps:\n"
        "  - uses: actions/setup-node@v4\n"
        "    with:\n"
        "      cache: npm\n"
        "  - run: npm ci\n"
    )
    assert NoDependencyCaching().check(make_repo(tmp_path, text)) == []


def test_actions_cache_is_fine(tmp_path):
    text = "steps:\n  - uses: actions/cache@v4\n  - run: pip install -r requirements.txt\n"
    assert NoDependencyCaching().check(make_repo(tmp_path, text)) == []


def test_no_install_is_fine(tmp_path):
    text = "steps:\n  - run: echo hello\n"
    assert NoDependencyCaching().check(make_repo(tmp_path, text)) == []


def test_does_not_apply_without_workflows(tmp_path):
    assert NoDependencyCaching().applies(tmp_path) is False


def test_bad_sample_triggers():
    assert len(NoDependencyCaching().check(SAMPLES / "bad")) >= 1


def test_good_sample_is_clean():
    assert NoDependencyCaching().check(SAMPLES / "good") == []