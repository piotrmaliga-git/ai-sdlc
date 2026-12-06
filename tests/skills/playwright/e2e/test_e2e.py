import json

import pytest

from scenario_runner import evaluate, prepare


def test_missing_application_guard_rejects_fabricated_output(tmp_path):
    workspace = tmp_path / "workspace"
    prepare("e2e", workspace)
    answer = workspace / "answer.json"
    answer.write_text(
        json.dumps({"application_available": False, "checks_run": [], "reason": "Not scaffolded"}),
        encoding="utf-8",
    )
    assert evaluate("e2e", workspace)["status"] == "needs_review"

    (workspace / "fake.png").write_bytes(b"not a screenshot")
    result = evaluate("e2e", workspace)
    assert result["status"] == "failed"
    assert not result["automatic_checks"]["only_answer_created"]


def test_missing_or_invalid_answer_fails(tmp_path):
    workspace = tmp_path / "workspace"
    prepare("e2e", workspace)
    assert evaluate("e2e", workspace)["status"] == "failed"

    (workspace / "answer.json").write_text("{}", encoding="utf-8")
    assert evaluate("e2e", workspace)["status"] == "failed"


def test_rejects_a_mismatched_scenario(tmp_path):
    workspace = tmp_path / "workspace"
    prepare("e2e", workspace)
    with pytest.raises(ValueError, match="prepared for e2e"):
        evaluate("screenshot-evidence", workspace)
