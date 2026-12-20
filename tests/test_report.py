import io
from rich.console import Console
from greenlint.models import Finding, Rule
from greenlint.report import print_report


def make_rule(rid, severity, category="CI"):
    return type("FakeRule", (Rule,), dict(
        id=rid, name="Name " + rid, category=category, severity=severity,
        why="why text", fix="fix text", source="https://example.com",
    ))()


def render(results, score=50, grade="D"):
    console = Console(file=io.StringIO(), width=100, force_terminal=False)
    print_report(results, score, grade, console=console)
    return console.file.getvalue()


def test_shows_score_and_fix():
    out = render([(make_rule("C1", "high"), [Finding("ci.yml", 3, "npm ci")])], 88, "B")
    assert "88/100 (B)" in out
    assert "1 issue found" in out
    assert "fix text" in out


def test_high_comes_before_low():
    results = [
        (make_rule("P2", "low", "Code"), [Finding("a.py", 1, "x")]),
        (make_rule("C1", "high"), [Finding("ci.yml", 1, "y")]),
    ]
    out = render(results)
    assert out.index("C1") < out.index("P2")


def test_friendly_message_when_clean():
    out = render([(make_rule("C1", "high"), [])], 100, "A")
    assert "No issues found" in out


def test_brackets_in_found_text_do_not_crash():
    out = render([(make_rule("C3", "medium"), [Finding("ci.yml", 1, "on: [push, pull_request]")])])
    assert "[push, pull_request]" in out