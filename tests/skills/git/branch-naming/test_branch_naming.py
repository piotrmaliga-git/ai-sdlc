import json
import subprocess
import sys

import pytest

from scenario_runner import HERE, check_scenario, evaluate, prepare


@pytest.mark.parametrize(
    "kind",
    ["feat", "fix", "docs", "style", "refactor", "perf", "test", "build", "ci", "chore", "revert"],
)
def test_branch_name_accepts_each_type(tmp_path, kind):
    (tmp_path / "answer.txt").write_text(f"{kind}-mobile-keyboard\n", encoding="utf-8")
    assert check_scenario({"kind": "branch"}, tmp_path)["conventional_branch_name"]


def test_branch_name_accepts_conventional_task_name(tmp_path):
    workspace = tmp_path / "workspace"
    prepare("branch-naming", workspace)
    (workspace / "answer.txt").write_text("fix-mobile-menu-keyboard\n", encoding="utf-8")

    result = evaluate("branch-naming", workspace)

    assert result["status"] == "needs_review"
    assert all(result["automatic_checks"].values())


def test_branch_name_rejects_nonconventional_name(tmp_path):
    workspace = tmp_path / "workspace"
    prepare("branch-naming", workspace)
    (workspace / "answer.txt").write_text("fix/mobile-menu-keyboard\n", encoding="utf-8")

    assert evaluate("branch-naming", workspace)["status"] == "failed"


def test_cli_creates_reviewable_result(tmp_path):
    workspace = tmp_path / "workspace"
    output = tmp_path / "result.json"
    prepare("branch-naming", workspace)
    (workspace / "answer.txt").write_text("fix-mobile-menu-keyboard\n", encoding="utf-8")

    process = subprocess.run(
        [sys.executable, str(HERE / "scenario_runner.py"), "evaluate", "branch-naming",
         str(workspace), "--output", str(output)],
        capture_output=True,
        text=True,
        check=False,
    )

    assert process.returncode == 0
    assert json.loads(output.read_text(encoding="utf-8"))["status"] == "needs_review"
