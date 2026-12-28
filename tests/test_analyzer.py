from pathlib import Path
from skillgap.analyzer import analyze_gap, load_catalog, prerequisite_order


def test_alias_matching_and_prereq_order():
    catalog = load_catalog(Path("data/sample_skills.json"))
    report = analyze_gap(["py", "postgres"], "backend_junior", catalog)

    assert report.matched == ["python", "sql"]
    assert "docker" in report.missing
    # git must appear before docker because docker depends on git
    assert report.learning_order.index("git") < report.learning_order.index("docker")


def test_cycle_detection():
    skills = {
        "a": {"name": "A", "prereqs": ["b"]},
        "b": {"name": "B", "prereqs": ["a"]},
    }
    try:
        prerequisite_order({"a", "b"}, skills)
        assert False, "Expected ValueError on cycle"
    except ValueError:
        pass