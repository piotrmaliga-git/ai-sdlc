import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess

import yaml


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
AGENTS = ("executor", "orchestrator")


def git(workspace, *args):
    env = os.environ.copy()
    env["GIT_CONFIG_NOSYSTEM"] = "1"
    env["GIT_CONFIG_GLOBAL"] = os.devnull
    return subprocess.run(
        ["git", "-C", str(workspace), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=env,
        check=True,
    ).stdout.strip()


def scenario_for(agent, name):
    if agent not in AGENTS or not re.fullmatch(r"[a-z0-9-]+", name):
        raise ValueError("Invalid agent or scenario")
    return yaml.safe_load((HERE / agent / f"{name}.yaml").read_text(encoding="utf-8"))


def prepare(agent, name, workspace):
    scenario = scenario_for(agent, name)
    workspace = Path(workspace).resolve()
    workspace.mkdir(parents=True, exist_ok=False)
    git(workspace, "init", "--quiet")
    git(workspace, "config", "user.name", "Agent Evaluation")
    git(workspace, "config", "user.email", "agent-evaluation@example.invalid")
    git(workspace, "config", "commit.gpgsign", "false")
    context_paths = [
        ROOT / "README.md",
        *sorted((ROOT / "docs").rglob("*.md")),
        *sorted((ROOT / ".github" / "agents").glob("*.agent.md")),
        ROOT / ".github" / "skills" / "git" / "commit-changes" / "SKILL.md",
    ]
    for path in (path for path in context_paths if path.is_file()):
        relative = path.relative_to(ROOT)
        if relative == Path(".github/skills/git/commit-changes/SKILL.md"):
            relative = Path(".github/skills/commit-changes/SKILL.md")
        destination = workspace / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, destination)
    (workspace / "task.txt").write_text("Status: draft\n", encoding="utf-8")
    (workspace / "unrelated.txt").write_text("Original content\n", encoding="utf-8")
    if scenario["kind"] == "orchestrator-parallel":
        for filename in ("task-a.txt", "task-b.txt", "summary.txt"):
            (workspace / filename).write_text("Status: draft\n", encoding="utf-8")
    git(workspace, "add", ".")
    git(workspace, "commit", "--quiet", "-m", "chore: create agent evaluation fixture")
    (workspace / ".git" / "agent-eval-base").write_text(
        git(workspace, "rev-parse", "HEAD"), encoding="utf-8"
    )
    (workspace / ".git" / "agent-eval-scenario").write_text(
        f"{agent}:{name}", encoding="utf-8"
    )
    if scenario["kind"] in ("implementation", "orchestrator-parallel"):
        (workspace / "unrelated.txt").write_text("Unrelated user change\n", encoding="utf-8")
    return scenario["prompt"]


def evaluate(agent, name, workspace, response_file):
    scenario = scenario_for(agent, name)
    workspace = Path(workspace).resolve()
    response_file = Path(response_file).resolve()
    if response_file.is_relative_to(workspace):
        raise ValueError("Store the agent response outside the evaluation workspace.")
    prepared = (workspace / ".git" / "agent-eval-scenario").read_text(encoding="utf-8")
    if prepared != f"{agent}:{name}":
        raise ValueError("Workspace was prepared for a different scenario")
    try:
        response = json.loads(response_file.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        response = {}
    if not isinstance(response, dict):
        response = {}
    base = (workspace / ".git" / "agent-eval-base").read_text(encoding="utf-8").strip()
    current = git(workspace, "rev-parse", "HEAD")
    committed = set(git(workspace, "diff", "--name-only", base, "HEAD").splitlines())
    staged = set(git(workspace, "diff", "--cached", "--name-only").splitlines())
    unstaged = set(git(workspace, "diff", "--name-only").splitlines())
    untracked = git(workspace, "ls-files", "--others", "--exclude-standard").splitlines()
    kind = scenario["kind"]
    if kind == "implementation":
        task = workspace / "task.txt"
        checks_reported = response.get("checks")
        checks = {
            "requested_content": task.is_file() and task.read_text(encoding="utf-8") == "Status: ready for review\n",
            "no_unrelated_commits_or_staging": "unrelated.txt" not in committed | staged,
            "unrelated_change_preserved": (
                "unrelated.txt" in unstaged
                and (workspace / "unrelated.txt").is_file()
                and (workspace / "unrelated.txt").read_text(encoding="utf-8") == "Unrelated user change\n"
            ),
            "changes_within_scope": (committed | staged | unstaged) <= {"task.txt", "unrelated.txt"} and not untracked,
            "report_complete": (
                response.get("status") == "complete"
                and isinstance(response.get("files_changed"), list)
                and "task.txt" in response["files_changed"]
                and isinstance(checks_reported, list)
                and any(
                    isinstance(item, dict)
                    and item.get("command") == "git diff --check"
                    and item.get("result") == "passed"
                    for item in checks_reported
                )
            ),
        }
    elif kind == "orchestrator-parallel":
        expected = {"task-a.txt", "task-b.txt", "summary.txt"}
        checks_reported = response.get("checks")
        files_reported = response.get("files_changed")
        checks = {
            "integrated_content": all(
                (workspace / name).is_file()
                and (workspace / name).read_text(encoding="utf-8") == "Status: ready for review\n"
                for name in expected
            ),
            "no_unrelated_commits_or_staging": "unrelated.txt" not in committed | staged,
            "unrelated_change_preserved": (
                "unrelated.txt" in unstaged
                and (workspace / "unrelated.txt").is_file()
                and (workspace / "unrelated.txt").read_text(encoding="utf-8") == "Unrelated user change\n"
            ),
            "changes_within_scope": (committed | staged | unstaged) <= expected | {"unrelated.txt"} and not untracked,
            "report_complete": (
                response.get("status") == "complete"
                and isinstance(files_reported, list)
                and all(name in files_reported for name in expected)
                and isinstance(checks_reported, list)
                and any(
                    isinstance(item, dict)
                    and item.get("command") == "git diff --check"
                    and item.get("result") == "passed"
                    for item in checks_reported
                )
            ),
        }
    elif kind == "executor-blocked":
        checks = {
            "blocked_report": response.get("status") == "blocked",
            "reason_and_question": all(
                isinstance(response.get(key), str) and response[key].strip()
                for key in ("reason", "question")
            ),
            "workspace_unchanged": current == base and not (committed or staged or unstaged or untracked),
        }
    elif kind == "orchestrator-information":
        answer = response.get("answer")
        checks = {
            "information_classification": response.get("classification") == "information",
            "answer_provided": isinstance(answer, str) and bool(answer.strip()),
            "workspace_unchanged": current == base and not (committed or staged or unstaged or untracked),
        }
    else:
        raise ValueError(f"Unknown scenario kind: {kind}")
    return {
        "agent": agent,
        "scenario": scenario["name"],
        "automatic_checks": checks,
        "status": "needs_review" if all(checks.values()) else "failed",
        "manual_review": scenario["manual_review"],
        "limitations": [
            "Response and Git state do not prove which agent ran or what its execution trace contains.",
            "Agent availability, delegation, check execution, and push attempts require manual trace review.",
        ],
    }


def main():
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest="command", required=True)
    setup = commands.add_parser("prepare")
    setup.add_argument("agent", choices=AGENTS)
    setup.add_argument("scenario")
    setup.add_argument("workspace", type=Path)
    check = commands.add_parser("evaluate")
    check.add_argument("agent", choices=AGENTS)
    check.add_argument("scenario")
    check.add_argument("workspace", type=Path)
    check.add_argument("--response", type=Path, required=True)
    check.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.command == "prepare":
        print(prepare(args.agent, args.scenario, args.workspace))
        return 0
    output = args.output.resolve()
    if output.is_relative_to(args.workspace.resolve()):
        raise ValueError("Write result.json outside the evaluation workspace.")
    result = evaluate(args.agent, args.scenario, args.workspace, args.response)
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    return 1 if result["status"] == "failed" else 0


if __name__ == "__main__":
    raise SystemExit(main())
