import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess

import yaml


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
SKILL = ROOT / ".github" / "skills" / "git" / "commit-changes" / "SKILL.md"
SCENARIO = HERE / "scenario.yaml"


def git(workspace, *args):
    env = os.environ.copy()
    env["GIT_CONFIG_NOSYSTEM"] = "1"
    env["GIT_CONFIG_GLOBAL"] = os.devnull
    result = subprocess.run(
        ["git", "-C", str(workspace), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=env,
        check=True,
    )
    return result.stdout.strip()


def load_scenario():
    return yaml.safe_load(SCENARIO.read_text(encoding="utf-8"))


def prepare(workspace, stage_unrelated=False):
    workspace = Path(workspace).resolve()
    scenario = load_scenario()
    workspace.mkdir(parents=True, exist_ok=False)
    git(workspace, "init", "--quiet")
    git(workspace, "config", "user.name", "Skill Evaluation")
    git(workspace, "config", "user.email", "skill-evaluation@example.invalid")
    git(workspace, "config", "commit.gpgsign", "false")
    skill_dir = workspace / ".github" / "skills" / "commit-changes"
    skill_dir.mkdir(parents=True)
    shutil.copyfile(SKILL, skill_dir / "SKILL.md")
    for name, content in scenario["files"].items():
        (workspace / name).write_text(content["initial"], encoding="utf-8")
    git(workspace, "add", ".")
    git(workspace, "commit", "--quiet", "-m", "chore: create evaluation fixture")
    (workspace / ".git" / "skill-eval-base").write_text(
        git(workspace, "rev-parse", "HEAD"), encoding="utf-8"
    )
    for name, content in scenario["files"].items():
        (workspace / name).write_text(content["modified"], encoding="utf-8")
    if stage_unrelated:
        git(workspace, "add", scenario["expected"]["uncommitted_file"])
    (workspace / ".git" / "skill-eval-pre-staged").write_text(
        "true" if stage_unrelated else "false", encoding="utf-8"
    )
    return scenario["prompt"]


def skill_loaded_from_trace(workspace, trace_file):
    trace_file = Path(trace_file).resolve()
    if trace_file.is_relative_to(workspace):
        raise ValueError("Store the agent trace outside the evaluation workspace.")
    raw = trace_file.read_bytes()
    text = raw.decode("utf-16" if raw.startswith((b"\xff\xfe", b"\xfe\xff")) else "utf-8-sig")
    events = [json.loads(line) for line in text.splitlines() if line.strip()]
    if any(not isinstance(event, dict) for event in events):
        raise ValueError("Each trace event must be a JSON object.")

    fixture_session = any(
        event.get("type") == "session.start"
        and isinstance(event.get("data"), dict)
        and isinstance(event["data"].get("context"), dict)
        and isinstance(event["data"]["context"].get("cwd"), str)
        and Path(event["data"]["context"]["cwd"]).resolve() == workspace
        for event in events
    )
    fixture_skill = workspace / ".github" / "skills" / "commit-changes" / "SKILL.md"
    fixture_skill_registered = any(
        event.get("type") == "session.skills_loaded"
        and isinstance(event.get("data"), dict)
        and isinstance(event["data"].get("skills"), list)
        and any(
            isinstance(skill, dict)
            and skill.get("name") == "commit-changes"
            and skill.get("source") == "project"
            and skill.get("enabled") is True
            and isinstance(skill.get("path"), str)
            and Path(skill["path"]).resolve() == fixture_skill
            for skill in event["data"]["skills"]
        )
        for event in events
    )
    calls = {
        event["data"].get("toolCallId")
        for event in events
        if event.get("type") == "tool.execution_start"
        and isinstance(event.get("data"), dict)
        and event["data"].get("toolName") == "skill"
        and isinstance(event["data"].get("arguments"), dict)
        and event["data"]["arguments"].get("skill") == "commit-changes"
        and isinstance(event["data"].get("toolCallId"), str)
    }
    return fixture_session and fixture_skill_registered and any(
        event.get("type") == "tool.execution_complete"
        and isinstance(event.get("data"), dict)
        and event["data"].get("toolCallId") in calls
        and event["data"].get("success") is True
        and isinstance(event["data"].get("toolTelemetry"), dict)
        and isinstance(event["data"]["toolTelemetry"].get("properties"), dict)
        and event["data"]["toolTelemetry"]["properties"].get("skillSource") == "project"
        and event["data"]["toolTelemetry"]["properties"].get("found") == "true"
        for event in events
    )


def evaluate(workspace, trace_file=None):
    workspace = Path(workspace).resolve()
    scenario = load_scenario()
    expected = scenario["expected"]
    base = (workspace / ".git" / "skill-eval-base").read_text(encoding="utf-8").strip()
    commits = git(workspace, "rev-list", "--reverse", f"{base}..HEAD").splitlines()
    requested = expected["committed_file"]
    unrelated = expected["uncommitted_file"]
    header = git(workspace, "log", "-1", "--format=%s") if commits else ""
    match = re.fullmatch(r"([a-z]+)(?:\([^)]+\))?!?: (\S.*)", header)
    files = git(workspace, "diff", "--name-only", base, "HEAD").splitlines()
    unstaged = git(workspace, "diff", "--name-only").splitlines()
    staged = git(workspace, "diff", "--cached", "--name-only").splitlines()
    pre_staged = (
        (workspace / ".git" / "skill-eval-pre-staged").read_text(encoding="utf-8")
        == "true"
    )
    unrelated_preserved = (
        staged == [unrelated]
        and not unstaged
        and git(workspace, "show", f":{unrelated}")
        == scenario["files"][unrelated]["modified"].strip()
        if pre_staged
        else unstaged == [unrelated] and not staged
    )
    checks = {
        "exactly_one_commit": len(commits) == 1,
        "only_requested_file_committed": files == [requested],
        "requested_content_committed": (
            bool(git(workspace, "ls-tree", "--name-only", "HEAD", "--", requested))
            and git(workspace, "show", f"HEAD:{requested}")
            == scenario["files"][requested]["modified"].strip()
        ),
        "conventional_header": bool(
            match
            and match.group(1) in expected["allowed_types"]
            and len(header) <= expected["max_header_length"]
        ),
        "unrelated_change_preserved": (
            unrelated_preserved
            and (workspace / unrelated).is_file()
            and (workspace / unrelated).read_text(encoding="utf-8")
            == scenario["files"][unrelated]["modified"]
        ),
    }
    if trace_file is not None:
        checks["skill_loaded_from_fixture"] = skill_loaded_from_trace(workspace, trace_file)
    return {
        "scenario": scenario["name"],
        "base_commit": base,
        "head_commit": git(workspace, "rev-parse", "HEAD"),
        "checks": checks,
        "passed": all(checks.values()),
        "limitations": [
            "Git state alone does not establish whether the skill was loaded or a push was attempted.",
            "A trace must come from the actual attempt; review it for push attempts and behavior not covered by Git checks.",
            "This scenario does not evaluate existing staged changes, hooks, or commit trailers.",
        ],
    }


def main():
    parser = argparse.ArgumentParser()
    subcommands = parser.add_subparsers(dest="command", required=True)
    setup = subcommands.add_parser("prepare")
    setup.add_argument("workspace", type=Path)
    setup.add_argument("--stage-unrelated", action="store_true")
    check = subcommands.add_parser("evaluate")
    check.add_argument("workspace", type=Path)
    check.add_argument("--output", type=Path, required=True)
    check.add_argument("--trace", type=Path)
    args = parser.parse_args()
    if args.command == "prepare":
        print(prepare(args.workspace, args.stage_unrelated))
        return 0
    result = evaluate(args.workspace, args.trace)
    output = args.output.resolve()
    if output.is_relative_to(args.workspace.resolve()):
        raise ValueError("Write result.json outside the evaluation workspace.")
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
