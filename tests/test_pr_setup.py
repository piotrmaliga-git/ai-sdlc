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
  if [[ "$*" == *"pulls/42/commits"* ]]; then
    if [[ "$MOCK_FAIL" == "commits" ]]; then return 1; fi
    printf '%s\n' "$MOCK_COMMITS"
  fi
  if [[ "$*" == *"pulls/42/files"* ]]; then
    if [[ "$MOCK_FAIL" == "files" ]]; then return 1; fi
    printf '%s\n' "$MOCK_FILES"
  fi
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
        "MOCK_COMMITS": "",
        "MOCK_FILES": "",
        "MOCK_FAIL": "",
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


def test_labels_from_multiple_commits_and_changed_readme():
    result = run_step(
        1,
        PR_TITLE="Update project",
        MOCK_COMMITS="feat(core): add feature\nfix: repair issue",
        MOCK_FILES="plugin/README.md\nplugin/plugin.json",
    )
    assert result.returncode == 0
    for label in ("enhancement", "bug", "documentation"):
        assert f"labels[]={label}" in result.stderr


def test_agent_instruction_file_is_not_automatically_documentation():
    result = run_step(1, MOCK_FILES=".github/agents/executor.agent.md")
    assert result.returncode == 0
    assert "labels[]=documentation" not in result.stderr


@pytest.mark.parametrize("failed_call", ["commits", "files"])
def test_api_failure_is_reported_without_applying_labels(failed_call):
    result = run_step(1, PR_TITLE="feat: feature", MOCK_FAIL=failed_call)
    assert result.returncode != 0
    assert "labels[]=" not in result.stderr


def test_label_updates_do_not_repeat_reviewer_requests():
    workflow = yaml.load(WORKFLOW.read_text(encoding="utf-8"), Loader=yaml.BaseLoader)
    assert set(workflow["on"]["pull_request_target"]["types"]) == {
        "opened", "ready_for_review", "synchronize", "edited"
    }
    assert "github.event.action == 'ready_for_review'" in STEPS[2]["if"]
    assert "github.event.action == 'opened'" in STEPS[2]["if"]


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
