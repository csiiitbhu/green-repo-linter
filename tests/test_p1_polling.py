import tempfile
from pathlib import Path

from greenlint.rules.p1_polling_loops import PollingLoops

SAMPLES = Path(__file__).parent / "sample_repos"


def make_repo(tmp_path, text):
    (tmp_path / "worker.py").write_text(text)
    return tmp_path


def test_flags_short_sleep(tmp_path):
    repo = make_repo(tmp_path, "import time\nwhile True:\n    time.sleep(1)\n")
    findings = PollingLoops().check(repo)
    assert len(findings) == 1
    assert findings[0].file == "worker.py"
    assert findings[0].line == 3


def test_five_seconds_is_fine(tmp_path):
    repo = make_repo(tmp_path, "import time\nwhile True:\n    time.sleep(5)\n")
    assert PollingLoops().check(repo) == []


def test_sleep_outside_the_loop_is_fine(tmp_path):
    text = "import time\nwhile True:\n    work()\ntime.sleep(1)\n"
    assert PollingLoops().check(make_repo(tmp_path, text)) == []


def test_variable_sleep_is_skipped(tmp_path):
    text = "import time\nwhile True:\n    time.sleep(delay)\n"
    assert PollingLoops().check(make_repo(tmp_path, text)) == []


def test_does_not_apply_without_python():
    with tempfile.TemporaryDirectory() as empty:
        Path(empty, "notes.txt").write_text("hello")
        assert PollingLoops().applies(Path(empty)) is False


def test_bad_sample_triggers():
    assert len(PollingLoops().check(SAMPLES / "bad")) >= 1


def test_good_sample_is_clean():
    assert PollingLoops().check(SAMPLES / "good") == []
