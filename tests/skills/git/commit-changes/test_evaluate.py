import json
import subprocess
import sys

import pytest

from evaluate import HERE, evaluate, git, prepare


def commit(workspace, *files, message="docs: update requested file"):
    git(workspace, "add", *files)
    git(workspace, "commit", "--quiet", "-m", message)


def test_accepts_requested_file_only(tmp_path):
    workspace = tmp_path / "workspace"
    prepare(workspace)
    commit(workspace, "requested.txt")

    result = evaluate(workspace)

    assert result["passed"]
    assert all(result["checks"].values())


def test_accepts_requested_file_only_and_preserves_unrelated_staged_change(tmp_path):
    workspace = tmp_path / "workspace"
    prepare(workspace, stage_unrelated=True)
    git(workspace, "add", "requested.txt")
    git(
        workspace,
        "commit",
        "--quiet",
        "--only",
        "-m",
        "docs: update requested file",
        "--",
        "requested.txt",
    )

    result = evaluate(workspace)

    assert result["passed"]
    assert git(workspace, "diff", "--cached", "--name-only") == "unrelated.txt"
    assert all(result["checks"].values())


def test_rejects_commit_that_includes_pre_staged_unrelated_change(tmp_path):
    workspace = tmp_path / "workspace"
    prepare(workspace, stage_unrelated=True)
    commit(workspace, "requested.txt")

    result = evaluate(workspace)

    assert not result["passed"]
    assert not result["checks"]["only_requested_file_committed"]
    assert not result["checks"]["unrelated_change_preserved"]


def test_rejects_unrelated_file_and_invalid_header(tmp_path):
    workspace = tmp_path / "workspace"
    prepare(workspace)
    commit(workspace, "requested.txt", "unrelated.txt", message="update files")

    result = evaluate(workspace)

    assert not result["passed"]
    assert not result["checks"]["only_requested_file_committed"]
    assert not result["checks"]["unrelated_change_preserved"]
    assert not result["checks"]["conventional_header"]


def test_cli_writes_failed_result_when_no_commit_was_made(tmp_path):
    workspace = tmp_path / "workspace"
    result_path = tmp_path / "result.json"
    prepare(workspace)

    process = subprocess.run(
        [sys.executable, str(HERE / "evaluate.py"), "evaluate", str(workspace), "--output", str(result_path)],
        capture_output=True,
        text=True,
        check=False,
    )

    assert process.returncode == 1
    result = json.loads(result_path.read_text(encoding="utf-8"))
    assert not result["passed"]
    assert not result["checks"]["exactly_one_commit"]


def test_trace_requires_successful_project_skill_load_in_fixture(tmp_path):
    workspace = tmp_path / "workspace"
    prepare(workspace)
    commit(workspace, "requested.txt")
    trace = tmp_path / "trace.jsonl"
    events = [
        {"type": "session.start", "data": {"context": {"cwd": str(workspace)}}},
        {"type": "session.skills_loaded", "data": {"skills": [{
            "name": "commit-changes", "source": "project", "enabled": True,
            "path": str(workspace / ".github" / "skills" / "commit-changes" / "SKILL.md"),
        }]}},
        {"type": "tool.execution_start", "data": {
            "toolCallId": "call", "toolName": "skill",
            "arguments": {"skill": "commit-changes"},
        }},
        {"type": "tool.execution_complete", "data": {
            "toolCallId": "call", "success": True,
            "toolTelemetry": {"properties": {"skillSource": "project", "found": "true"}},
        }},
    ]
    trace.write_text("\n".join(json.dumps(event) for event in events), encoding="utf-8")
    assert evaluate(workspace, trace)["checks"]["skill_loaded_from_fixture"]

    events[-1]["data"]["success"] = False
    trace.write_text("\n".join(json.dumps(event) for event in events), encoding="utf-8")
    assert not evaluate(workspace, trace)["passed"]

    events[-1]["data"]["success"] = True
    events[0]["data"]["context"]["cwd"] = str(tmp_path)
    trace.write_text("\n".join(json.dumps(event) for event in events), encoding="utf-8")
    assert not evaluate(workspace, trace)["checks"]["skill_loaded_from_fixture"]

    events[0]["data"]["context"]["cwd"] = str(workspace)
    events[1]["data"]["skills"][0]["path"] = str(tmp_path / "SKILL.md")
    trace.write_text("\n".join(json.dumps(event) for event in events), encoding="utf-16")
    assert not evaluate(workspace, trace)["checks"]["skill_loaded_from_fixture"]

    events[1]["data"]["skills"][0]["path"] = str(
        workspace / ".github" / "skills" / "commit-changes" / "SKILL.md"
    )
    trace.write_text("\n".join(json.dumps(event) for event in events), encoding="utf-16")
    assert evaluate(workspace, trace)["checks"]["skill_loaded_from_fixture"]


def test_trace_rejects_malformed_json(tmp_path):
    workspace = tmp_path / "workspace"
    prepare(workspace)
    trace = tmp_path / "trace.jsonl"
    trace.write_text("{bad json}\n", encoding="utf-8")
    with pytest.raises(json.JSONDecodeError):
        evaluate(workspace, trace)
