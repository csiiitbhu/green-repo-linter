from rich.console import Console
from rich.panel import Panel
from rich.text import Text

POINTS = {"high": 12, "medium": 7, "low": 5}
SEVERITY_ORDER = {"high": 0, "medium": 1, "low": 2}
SEVERITY_COLOR = {"high": "bold red", "medium": "bold yellow", "low": "bold cyan"}
GRADE_COLOR = {"A": "bold green", "B": "green", "C": "yellow", "D": "red", "F": "bold red"}
CATEGORY_ORDER = ["Docker", "CI", "Repo", "Web", "Code"]
MAX_SHOWN = 3     # show at most 3 places per rule
BAR_WIDTH = 20


def category_points(results):
    """Fallback, same shape as scoring.py: {category: {"kept": n, "applied": n}}."""
    totals = {}
    for rule, findings in results:
        entry = totals.setdefault(rule.category, {"kept": 0, "applied": 0})
        points = POINTS.get(rule.severity, 0)
        entry["applied"] += points
        if not findings:
            entry["kept"] += points
    return totals


def _where(finding):
    return f"{finding.file}:{finding.line}" if finding.line else finding.file


def _print_categories(console, categories):
    console.print(Text("By category", style="bold"))
    extras = [c for c in categories if c not in CATEGORY_ORDER]
    for name in CATEGORY_ORDER + extras:
        info = categories.get(name, {"kept": 0, "applied": 0})
        kept, possible = info["kept"], info["applied"]        
        line = Text(f"  {name:<8}")
        if possible == 0:
            line.append("skipped (no rules applied)", style="dim")
        else:
            filled = round(BAR_WIDTH * kept / possible)
            if kept == possible:
                color = "green"
            elif kept * 2 >= possible:
                color = "yellow"
            else:
                color = "red"
            line.append("█" * filled, style=color)
            line.append("░" * (BAR_WIDTH - filled), style="dim")
            line.append(f"  {kept}/{possible} pts")
        console.print(line)
    console.print()


def _print_finding(console, rule, findings):
    head = Text()
    head.append(f"[{rule.severity.upper()}]", style=SEVERITY_COLOR.get(rule.severity, "bold"))
    head.append(f" {rule.id} {rule.name}", style="bold")
    console.print(head)
    for finding in findings[:MAX_SHOWN]:
        line = Text("   Found: ", style="bold")
        line.append(finding.text)
        line.append(f"   ({_where(finding)})", style="dim")
        console.print(line)
    if len(findings) > MAX_SHOWN:
        console.print(Text(f"   ... and {len(findings) - MAX_SHOWN} more", style="dim"))
    for label, value in (("Fix", rule.fix), ("Why", rule.why), ("Source", rule.source)):
        line = Text(f"   {label}: ", style="bold")
        line.append(value, style="underline blue" if label == "Source" else "")
        console.print(line)
    console.print()


def print_report(results, score, grade, categories=None, console=None):
    """results: list of (rule, findings) for rules that applied."""
    console = console or Console()
    categories = categories or category_points(results)

    fired = [(rule, findings) for rule, findings in results if findings]
    fired.sort(key=lambda item: (SEVERITY_ORDER.get(item[0].severity, 9), item[0].id))

    header = Text()
    header.append("GREEN SCORE: ", style="bold")
    header.append(f"{score}/100 ({grade})", style=GRADE_COLOR.get(grade, "bold"))
    header.append(f"   {len(fired)} issue{'s' if len(fired) != 1 else ''} found")
    console.print(Panel(header, expand=False))
    console.print()

    _print_categories(console, categories)

    if not fired:
        console.print(Text(
            "No issues found. This repo follows every green practice we check. Nice work!",
            style="bold green",
        ))
        return

    for rule, findings in fired:
        _print_finding(console, rule, findings)


# ---- demo with fake data: python -m greenlint.report [good] ----

def _demo(show_good=False):
    import sys
    from greenlint.models import Finding, Rule

    table = [
        ("D1", "Heavy base image", "Docker", "high"),
        ("D2", "No multi-stage build", "Docker", "medium"),
        ("D3", "Missing .dockerignore", "Docker", "medium"),
        ("D4", "Careless apt-get", "Docker", "low"),
        ("C1", "No dependency caching", "CI", "high"),
        ("C2", "Outdated runs not cancelled", "CI", "medium"),
        ("C3", "Runs on every push", "CI", "medium"),
        ("R1", "Large files committed", "Repo", "high"),
        ("R2", "Generated files committed", "Repo", "high"),
        ("W1", "Unoptimised images", "Web", "medium"),
        ("P1", "Polling loops", "Code", "medium"),
        ("P2", "SELECT *", "Code", "low"),
    ]
    fake_findings = {
        "D1": [Finding("Dockerfile", 1, "FROM ubuntu:24.04")],
        "D3": [Finding("Dockerfile", 0, "no .dockerignore next to the Dockerfile")],
        "C1": [Finding(".github/workflows/ci.yml", 12, "- run: npm ci")],
    }
    if show_good or "good" in sys.argv:
        fake_findings = {}

    results = []
    for rid, name, category, severity in table:
        rule = type("FakeRule", (Rule,), dict(
            id=rid, name=name, category=category, severity=severity,
            why="Placeholder reason for this rule.",
            fix="Placeholder fix for this rule.",
            source="https://example.com/source",
        ))()
        results.append((rule, fake_findings.get(rid, [])))

    total = sum(POINTS[r.severity] for r, _ in results)
    kept = sum(POINTS[r.severity] for r, f in results if not f)
    score = round(100 * kept / total)
    grade = "A" if score >= 90 else "B" if score >= 75 else "C" if score >= 60 else "D" if score >= 40 else "F"
    print_report(results, score, grade)


if __name__ == "__main__":
    _demo()