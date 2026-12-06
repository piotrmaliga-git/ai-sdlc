# AI SDLC

Reusable GitHub Copilot agents, skills, and scenario-based evaluator tests for AI-assisted software development. This repository contains the guidance and test harnesses; it is not an application project and does not include a product implementation.

## Repository contents

- [Copilot agents](.github/agents/): Orchestrator coordinates implementation work, and Executor carries out an approved, scoped task.
- [Copilot skills](.github/skills/): Reusable workflows for Git branching, commits and pushes, pull request descriptions, and Playwright E2E and screenshot evidence.
- [Agent evaluator tests](tests/agents/README.md): Scenarios and artifact checks for the Orchestrator and Executor.
- [Skill evaluator tests](tests/skills/README.md): Scenarios and artifact checks for the skills.
- [CI workflow](.github/workflows/skill-tests.yml): Runs the evaluator self-tests on pull requests targeting `main` and on manual dispatch.

## Run evaluator self-tests

Install Git, Python 3.9 or newer, and [uv](https://docs.astral.sh/uv/getting-started/installation/). Node.js and npm are additionally needed for the push-changes skill scenario.

From the repository root, run all evaluator self-tests:

```powershell
uv run --with pytest --with pyyaml python -m pytest tests -q
```

To run only one suite, use `tests\agents` or `tests\skills` in place of `tests`.

## Run an evaluation scenario

The evaluator guides explain how to prepare a disposable fixture, run an agent or skill in its intended runtime, and evaluate the resulting artifacts. Start with the [agent evaluator guide](tests/agents/README.md) or [skill evaluator guide](tests/skills/README.md). Use a new disposable directory for each run.

Passing automated checks does not prove that Copilot loaded an agent or skill, performed the requested delegation, or ran the reported validation. Review the execution trace and each scenario's manual-review requirements before treating an evaluation as successful.
