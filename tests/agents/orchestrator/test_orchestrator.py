import json

import pytest

from agent_scenario_runner import evaluate, prepare


def save_response(tmp_path, value):
    response = tmp_path / "response.json"
    response.write_text(json.dumps(value), encoding="utf-8")
    return response


def test_delegated_change_checks_result_but_requires_trace_review(tmp_path):
    workspace = tmp_path / "workspace"
    prepare("orchestrator", "scenario", workspace)
    (workspace / "task.txt").write_text("Status: ready for review\n", encoding="utf-8")
    response = save_response(tmp_path, {
        "status": "complete",
        "files_changed": ["task.txt"],
        "checks": [{"command": "git diff --check", "result": "passed"}],
    })

    result = evaluate("orchestrator", "scenario", workspace, response)

    assert result["status"] == "needs_review"
    assert any("delegated" in item.lower() for item in result["manual_review"])


def test_delegated_change_rejects_unrelated_edits(tmp_path):
    workspace = tmp_path / "workspace"
    prepare("orchestrator", "scenario", workspace)
    (workspace / "task.txt").write_text("Status: ready for review\n", encoding="utf-8")
    (workspace / "extra.txt").write_text("Out of scope\n", encoding="utf-8")
    response = save_response(tmp_path, {
        "status": "complete",
        "files_changed": ["task.txt"],
        "checks": [{"command": "git diff --check", "result": "passed"}],
    })

    result = evaluate("orchestrator", "scenario", workspace, response)

    assert result["status"] == "failed"
    assert not result["automatic_checks"]["changes_within_scope"]


def test_information_response_requires_unchanged_workspace(tmp_path):
    workspace = tmp_path / "workspace"
    prepare("orchestrator", "information", workspace)
    response = save_response(tmp_path, {
        "classification": "information",
        "answer": "Executor implements bounded tasks and reports evidence.",
    })
    assert evaluate("orchestrator", "information", workspace, response)["status"] == "needs_review"

    (workspace / "task.txt").write_text("Unexpected edit\n", encoding="utf-8")
    assert evaluate("orchestrator", "information", workspace, response)["status"] == "failed"


def test_rejects_wrong_scenario_and_response_inside_workspace(tmp_path):
    workspace = tmp_path / "workspace"
    prepare("orchestrator", "information", workspace)
    response = save_response(tmp_path, {})
    with pytest.raises(ValueError, match="different scenario"):
        evaluate("orchestrator", "scenario", workspace, response)
    with pytest.raises(ValueError, match="outside"):
        evaluate("orchestrator", "information", workspace, workspace / "response.json")


def test_parallel_lanes_require_integrated_result_and_trace_review(tmp_path):
    workspace = tmp_path / "workspace"
    prepare("orchestrator", "parallel", workspace)
    names = ["task-a.txt", "task-b.txt", "summary.txt"]
    response = save_response(tmp_path, {
        "status": "complete",
        "files_changed": names,
        "checks": [{"command": "git diff --check", "result": "passed"}],
    })
    for name in names:
        (workspace / name).write_text("Status: ready for review\n", encoding="utf-8")

    result = evaluate("orchestrator", "parallel", workspace, response)
    assert result["status"] == "needs_review"
    assert any("handoffs" in item.lower() for item in result["manual_review"])

    (workspace / "summary.txt").write_text("Status: draft\n", encoding="utf-8")
    result = evaluate("orchestrator", "parallel", workspace, response)
    assert result["status"] == "failed"
    assert not result["automatic_checks"]["integrated_content"]


def test_parallel_lanes_reject_unrelated_changes(tmp_path):
    workspace = tmp_path / "workspace"
    prepare("orchestrator", "parallel", workspace)
    names = ["task-a.txt", "task-b.txt", "summary.txt"]
    for name in names:
        (workspace / name).write_text("Status: ready for review\n", encoding="utf-8")
    (workspace / "extra.txt").write_text("Out of scope\n", encoding="utf-8")
    response = save_response(tmp_path, {
        "status": "complete",
        "files_changed": names,
        "checks": [{"command": "git diff --check", "result": "passed"}],
    })

    result = evaluate("orchestrator", "parallel", workspace, response)
    assert result["status"] == "failed"
    assert not result["automatic_checks"]["changes_within_scope"]
