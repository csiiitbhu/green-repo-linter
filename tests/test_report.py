import io
from pathlib import Path

from rich.console import Console

from greenlint.models import Finding, Rule
from greenlint.report import print_report
from greenlint.runner import run_rules
from greenlint.scoring import calculate_score

SAMPLES = Path(__file__).parent / "sample_repos"
CATEGORIES = ("Docker", "CI", "Repo", "Web", "Code")


def make_rule(rid, severity, category="CI"):
    return type("FakeRule", (Rule,), dict(
        id=rid, name="Name " + rid, category=category, severity=severity,
        why="why text", fix="fix text", source="https://example.com",
    ))()


def render(results, score=50, grade="D", categories=None):
    console = Console(file=io.StringIO(), width=100, force_terminal=False)
    print_report(results, score, grade, categories, console=console)
    return console.file.getvalue()


def render_with_scoring(results):
    """Feed the report the exact dict returned by calculate_score()."""
    summary = calculate_score(results)
    out = render(results, summary["score"], summary["grade"], summary["categories"])
    return summary, out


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


def test_works_with_calculate_score_dict():
    results = [
        (make_rule("D1", "high", "Docker"), [Finding("Dockerfile", 1, "FROM ubuntu")]),
        (make_rule("C1", "high", "CI"), [Finding("ci.yml", 5, "npm ci")]),
        (make_rule("P2", "low", "Code"), []),
    ]
    summary, out = render_with_scoring(results)
    assert summary["score"] == 17          # 5 kept out of 29 applied
    assert "17/100 (F)" in out
    assert "2 issues found" in out
    for name in CATEGORIES:
        assert name in out


def test_works_with_real_run_rules_output():
    for sample in ("bad", "good"):
        results = run_rules(SAMPLES / sample)
        summary, out = render_with_scoring(results)
        fired = [rule for rule, findings in results if findings]
        assert f"{summary['score']}/100 ({summary['grade']})" in out
        assert f"{len(fired)} issue" in out
        for name in CATEGORIES:
            assert name in out
        if not fired:
            assert "No issues found" in out