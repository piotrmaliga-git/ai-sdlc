from scenario_runner import evaluate, prepare


def test_pull_request_checks_template_and_unverified_boxes(tmp_path):
    workspace = tmp_path / "workspace"
    prepare("pull-request-description", workspace)
    template = (workspace / ".github" / "PULL_REQUEST_TEMPLATE.md").read_text(encoding="utf-8")
    answer = workspace / "answer.md"
    answer.write_text("Title: docs: update documentation\n\n" + template + "\nValidation not run.\n", encoding="utf-8")

    assert evaluate("pull-request-description", workspace)["status"] == "needs_review"

    answer.write_text("Title: update\n\n## Summary\n- [x] Tested\n", encoding="utf-8")
    result = evaluate("pull-request-description", workspace)
    assert result["status"] == "failed"
    assert not result["automatic_checks"]["template_structure_preserved"]
    assert not result["automatic_checks"]["no_unverified_checkboxes"]
