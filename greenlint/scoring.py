SEVERITY_POINTS = {
    "high": 12,
    "medium": 7,
    "low": 5,
}

DEFAULT_CATEGORIES = ["Docker", "CI", "Repo", "Web", "Code"]


def get_grade(score: int) -> str:
    """Convert a 0-100 score into a letter grade (A to F)."""
    if score >= 90:
        return "A"
    if score >= 75:
        return "B"
    if score >= 60:
        return "C"
    if score >= 40:
        return "D"
    return "F"


def calculate_score(results: list) -> dict:
    """
    Calculate the final Green Score, grade, and per-category breakdown.

    Expects `results` in the exact format returned by runner.run_rules(repo):
        [(rule, findings), ...]
    where every rule in `results` already applied to the repo.
    """
    points_kept = 0
    points_applied = 0

    categories = {cat: {"kept": 0, "applied": 0} for cat in DEFAULT_CATEGORIES}

    for rule, findings in results:
        pts = SEVERITY_POINTS.get(rule.severity.lower(), 0)
        cat = rule.category

        if cat not in categories:
            categories[cat] = {"kept": 0, "applied": 0}

        points_applied += pts
        categories[cat]["applied"] += pts

        # All-or-nothing: 0 findings keeps the points; 1+ findings loses all of them
        if len(findings) == 0:
            points_kept += pts
            categories[cat]["kept"] += pts

    # Avoid division by zero if no rules applied to the repo
    if points_applied == 0:
        score = 100
    else:
        # Round first so the printed score and letter grade always agree
        score = round(100 * points_kept / points_applied)

    return {
        "score": score,
        "grade": get_grade(score),
        "points_kept": points_kept,
        "points_applied": points_applied,
        "categories": categories,
    }