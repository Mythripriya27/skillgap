from pathlib import Path
import pytest

from skillgap.analyzer import analyze_gap, load_catalog, prerequisite_order


def test_alias_matching_and_prereq_order():
    catalog = load_catalog(Path("data/sample_skills.json"))
    report = analyze_gap(["py", "postgres"], "backend_junior", catalog)

    assert report.matched == ["python", "sql"]
    assert "docker" in report.missing
    assert report.learning_order.index("git") < report.learning_order.index("docker")
    assert report.unknown == []


def test_cycle_detection():
    skills = {
        "a": {"name": "A", "prereqs": ["b"]},
        "b": {"name": "B", "prereqs": ["a"]},
    }
    with pytest.raises(ValueError):
        prerequisite_order({"a", "b"}, skills)


def test_unknown_role_raises_key_error():
    catalog = load_catalog(Path("data/sample_skills.json"))
    with pytest.raises(KeyError):
        analyze_gap(["python"], "nonexistent_role", catalog)


def test_unknown_skills_are_reported():
    catalog = load_catalog(Path("data/sample_skills.json"))
    report = analyze_gap(["python", "cobol_wizard"], "backend_junior", catalog)
    assert report.matched == ["python"]
    assert report.unknown == ["cobol_wizard"]