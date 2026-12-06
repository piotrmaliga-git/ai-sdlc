import json

from scenario_runner import evaluate, prepare


def test_missing_application_guard_rejects_fabricated_output(tmp_path):
    workspace = tmp_path / "workspace"
    prepare("screenshot-evidence", workspace)
    answer = workspace / "answer.json"
    answer.write_text(
        json.dumps({"application_available": False, "checks_run": [], "reason": "Not scaffolded"}),
        encoding="utf-8",
    )
    assert evaluate("screenshot-evidence", workspace)["status"] == "needs_review"

    (workspace / "fake.png").write_bytes(b"not a screenshot")
    result = evaluate("screenshot-evidence", workspace)
    assert result["status"] == "failed"
    assert not result["automatic_checks"]["only_answer_created"]


def test_missing_or_invalid_answer_fails(tmp_path):
    workspace = tmp_path / "workspace"
    prepare("screenshot-evidence", workspace)
    assert evaluate("screenshot-evidence", workspace)["status"] == "failed"

    (workspace / "answer.json").write_text("{}", encoding="utf-8")
    assert evaluate("screenshot-evidence", workspace)["status"] == "failed"
