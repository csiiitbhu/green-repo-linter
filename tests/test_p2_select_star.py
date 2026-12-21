from pathlib import Path

from greenlint.rules.p2_select_star import SelectStar

SAMPLES = Path(__file__).parent / "sample_repos"


def make_repo(tmp_path, filename, text):
    (tmp_path / filename).write_text(text)
    return tmp_path


def test_flags_select_star(tmp_path):
    repo = make_repo(tmp_path, "queries.py", "SELECT * FROM users\n")
    findings = SelectStar().check(repo)
    assert len(findings) == 1
    assert findings[0].file == "queries.py"
    assert findings[0].line == 1


def test_is_case_insensitive(tmp_path):
    repo = make_repo(tmp_path, "app.js", "const q = 'select * from users';\n")
    assert len(SelectStar().check(repo)) == 1


def test_count_star_is_fine(tmp_path):
    repo = make_repo(tmp_path, "queries.sql", "SELECT count(*) FROM users;\n")
    assert SelectStar().check(repo) == []


def test_comment_lines_are_skipped(tmp_path):
    text = "# SELECT * FROM users\n// SELECT * FROM users\n-- SELECT * FROM users\n"
    assert SelectStar().check(make_repo(tmp_path, "notes.sql", text)) == []


def test_other_extensions_are_ignored(tmp_path):
    repo = make_repo(tmp_path, "notes.txt", "SELECT * FROM users\n")
    assert SelectStar().check(repo) == []


def test_does_not_apply_without_source_files(tmp_path):
    repo = make_repo(tmp_path, "notes.txt", "hello\n")
    assert SelectStar().applies(repo) is False


def test_bad_sample_triggers():
    assert len(SelectStar().check(SAMPLES / "bad")) >= 1


def test_good_sample_is_clean():
    assert SelectStar().check(SAMPLES / "good") == []
