from greenlint.scoring import calculate_score, get_grade


class FakeRule:
    def __init__(self, rule_id, category, severity):
        self.id = rule_id
        self.category = category
        self.severity = severity


def test_guide_example_all_12_rules():
    # All 12 rules apply; D1 (12), D3 (7), C1 (12) fail -> 69/100 (C)
    results = [
        (FakeRule("D1", "Docker", "high"), ["bad FROM"]),
        (FakeRule("D2", "Docker", "medium"), []),
        (FakeRule("D3", "Docker", "medium"), ["no .dockerignore"]),
        (FakeRule("D4", "Docker", "low"), []),
        (FakeRule("C1", "CI", "high"), ["no cache"]),
        (FakeRule("C2", "CI", "medium"), []),
        (FakeRule("C3", "CI", "medium"), []),
        (FakeRule("R1", "Repo", "high"), []),
        (FakeRule("R2", "Repo", "high"), []),
        (FakeRule("W1", "Web", "medium"), []),
        (FakeRule("P1", "Code", "medium"), []),
        (FakeRule("P2", "Code", "low"), []),
    ]

    out = calculate_score(results)
    assert out["score"] == 69
    assert out["grade"] == "C"
    assert out["points_kept"] == 69
    assert out["points_applied"] == 100
    assert out["categories"]["Docker"] == {"kept": 12, "applied": 31}
    assert out["categories"]["CI"] == {"kept": 14, "applied": 26}
    assert out["categories"]["Repo"] == {"kept": 24, "applied": 24}
    assert out["categories"]["Web"] == {"kept": 7, "applied": 7}
    assert out["categories"]["Code"] == {"kept": 12, "applied": 12}


def test_skipped_rules_and_multiple_findings_in_one_rule():
    # Docker and CI did not apply (absent from results)
    # W1 has 4 findings, but still only loses 7 pts once -> 36/43 = 83.72 -> 84 (B)
    results = [
        (FakeRule("R1", "Repo", "high"), []),
        (FakeRule("R2", "Repo", "high"), []),
        (FakeRule("W1", "Web", "medium"), ["a.png", "b.png", "c.png", "d.png"]),
        (FakeRule("P1", "Code", "medium"), []),
        (FakeRule("P2", "Code", "low"), []),
    ]

    out = calculate_score(results)
    assert out["score"] == 84
    assert out["grade"] == "B"
    assert out["categories"]["Docker"] == {"kept": 0, "applied": 0}
    assert out["categories"]["CI"] == {"kept": 0, "applied": 0}


def test_perfect_score():
    results = [
        (FakeRule("D1", "Docker", "high"), []),
        (FakeRule("P2", "Code", "low"), []),
    ]
    out = calculate_score(results)
    assert out["score"] == 100
    assert out["grade"] == "A"


def test_all_rules_fail():
    results = [
        (FakeRule("D1", "Docker", "high"), ["fail"]),
        (FakeRule("D3", "Docker", "medium"), ["fail"]),
    ]
    out = calculate_score(results)
    assert out["score"] == 0
    assert out["grade"] == "F"


def test_empty_results_does_not_crash():
    out = calculate_score([])
    assert out["score"] == 100
    assert out["grade"] == "A"
    assert out["points_applied"] == 0


def test_rounds_before_picking_grade():
    # 43 / 48 = 89.58% -> rounds to 90 -> must get Grade A (not B)
    results = [
        (FakeRule("D1", "Docker", "high"), []),
        (FakeRule("C1", "CI", "high"), []),
        (FakeRule("R1", "Repo", "high"), []),
        (FakeRule("D3", "Docker", "medium"), []),
        (FakeRule("D4", "Docker", "low"), ["bad apt"]),
    ]
    out = calculate_score(results)
    assert out["score"] == 90
    assert out["grade"] == "A"


def test_case_insensitive_severity():
    results = [(FakeRule("D1", "Docker", "HIGH"), ["fail"])]
    out = calculate_score(results)
    assert out["points_applied"] == 12
    assert out["points_kept"] == 0


def test_grade_boundaries():
    assert get_grade(100) == "A"
    assert get_grade(90) == "A"
    assert get_grade(89) == "B"
    assert get_grade(75) == "B"
    assert get_grade(74) == "C"
    assert get_grade(60) == "C"
    assert get_grade(59) == "D"
    assert get_grade(40) == "D"
    assert get_grade(39) == "F"
    assert get_grade(0) == "F"