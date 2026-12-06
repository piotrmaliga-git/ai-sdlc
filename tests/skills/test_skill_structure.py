from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[2]
SKILLS = ROOT / ".github" / "skills"
TESTS = ROOT / "tests" / "skills"
SKILL_PATHS = sorted(SKILLS.glob("*/*/SKILL.md"))


def test_project_skills_exist():
    assert SKILL_PATHS


@pytest.mark.parametrize("skill", SKILL_PATHS, ids=lambda path: str(path.relative_to(SKILLS)))
def test_skill_has_a_matching_scenario_and_tests(skill):
    directory = TESTS / skill.parent.relative_to(SKILLS)
    assert (directory / "scenario.yaml").is_file()
    assert (directory / "README.md").is_file()
    assert list(directory.glob("test_*.py"))
