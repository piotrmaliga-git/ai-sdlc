from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[2]
AGENTS = ROOT / ".github" / "agents"
TESTS = ROOT / "tests" / "agents"
AGENT_PATHS = sorted(AGENTS.glob("*.agent.md"))


def test_project_agents_exist():
    assert AGENT_PATHS


@pytest.mark.parametrize("agent", AGENT_PATHS, ids=lambda path: path.name)
def test_agent_has_matching_scenarios_and_tests(agent):
    directory = TESTS / agent.name.removesuffix(".agent.md")
    assert (directory / "scenario.yaml").is_file()
    assert (directory / "README.md").is_file()
    assert list(directory.glob("test_*.py"))
