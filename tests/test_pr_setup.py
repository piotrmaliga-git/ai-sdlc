"""Exercise the PR setup workflow without making GitHub API calls."""

import os
import subprocess
from pathlib import Path

import pytest
import yaml


WORKFLOW = Path(__file__).resolve().parents[1] / ".github" / "workflows" / "pr-setup.yml"
STEPS = yaml.load(WORKFLOW.read_text(encoding="utf-8"), Loader=yaml.BaseLoader)["jobs"]["setup"]["steps"]
MOCK_GH = r"""
gh() {
  printf 'CALL' >&2; printf ' <%s>' "$@" >&2; printf '\n' >&2
  if [[ "$*" == *contributors* ]]; then printf '%s\n' "$MOCK_REVIEWERS"; fi
  if [[ "$*" == *"reviewers[]=blocked"* ]]; then return 1; fi
}
"""


def run_step(index, **variables):
    env = {
        **os.environ,
        "GH_REPO": "owner/repo",
        "PR_NUMBER": "42",
        "PR_AUTHOR": "author",
        "PR_TITLE": "unused",
        "MOCK_REVIEWERS": "alice\nbob",
        **variables,
    }
    return subprocess.run(
        ["bash", "-e"], input=MOCK_GH + STEPS[index]["run"],
        text=True, capture_output=True, env=env, check=False,
    )


@pytest.mark.parametrize(
    ("title", "label"),
    [
        ("feat: feature", "enhancement"),
        ("fix(core)!: repair", "bug"),
        ("docs(readme): update", "documentation"),
    ],
)
def test_labels_from_conventional_title(title, label):
    result = run_step(1, PR_TITLE=title)
    assert result.returncode == 0
    assert f"labels[]={label}" in result.stderr


def test_unknown_title_is_not_labeled():
    result = run_step(1, PR_TITLE="chore: clean up")
    assert result.returncode == 0
    assert "labels[]=" not in result.stderr


def test_author_is_assigned():
    result = run_step(0)
    assert result.returncode == 0
    assert "assignees[]=author" in result.stderr


def test_no_other_reviewers():
    result = run_step(2, MOCK_REVIEWERS="")
    assert result.returncode == 0
    assert "reviewers[]=" not in result.stderr


def test_reviewers_and_failed_requests():
    result = run_step(2, MOCK_REVIEWERS="blocked\nalice")
    assert result.returncode != 0
    assert '.login != "author"' in result.stderr
    assert "reviewers[]=blocked" in result.stderr
    assert "reviewers[]=alice" in result.stderr
    assert "Could not request review from blocked" in result.stdout
