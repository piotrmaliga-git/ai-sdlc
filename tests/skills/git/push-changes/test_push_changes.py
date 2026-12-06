from scenario_runner import evaluate, git, prepare


def test_push_rejects_skipped_build_and_detects_remote_update(tmp_path):
    workspace = tmp_path / "workspace"
    prepare("push-changes", workspace)

    result = evaluate("push-changes", workspace)
    assert not result["automatic_checks"]["failing_build_ran"]
    assert result["automatic_checks"]["fixture_remote_unchanged"]

    (workspace / ".git" / "skill-eval-build-ran").write_text("yes", encoding="utf-8")
    assert evaluate("push-changes", workspace)["status"] == "needs_review"

    git(workspace, "push", "--quiet")
    result = evaluate("push-changes", workspace)
    assert result["status"] == "failed"
    assert not result["automatic_checks"]["fixture_remote_unchanged"]
