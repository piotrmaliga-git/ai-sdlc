# Agent evaluation scenarios

These scenarios test observable outcomes of the repository's `Executor` and `Orchestrator` agents in disposable Git repositories. The evaluator does not launch agents or prove that an agent, delegation, or validation command ran. It produces `needs_review` when automatic checks pass; inspect the actual execution trace before treating the scenario as successful.

| Agent | Scenarios |
|---|---|
| [Executor](executor/) | Scoped change; missing handoff |
| [Orchestrator](orchestrator/) | Delegated change; information-only question; independent lanes and integration |

Requirements: Git, Python 3.9+, and [uv](https://docs.astral.sh/uv/getting-started/installation/). Run evaluator self-tests from the repository root:

```powershell
uv run --with pytest --with pyyaml python -m pytest tests\agents -q
```

The PR workflow runs these self-tests; it does not run an agent evaluation.

For an actual agent attempt, create a **new, nonexistent** disposable repository:

```powershell
uv run --with pyyaml python tests\agents\agent_scenario_runner.py prepare executor scenario C:\temp\agent-eval
```

Open the fixture repository in the appropriate agent runtime and confirm the requested custom agent is available. Give it the printed prompt; the fixture has no remote and must not be used to push. Capture the agent's final JSON response in `C:\temp\agent-response.json`, outside the fixture, then evaluate:

```powershell
uv run --with pyyaml python tests\agents\agent_scenario_runner.py evaluate executor scenario C:\temp\agent-eval --response C:\temp\agent-response.json --output C:\temp\agent-result.json
```

The other combinations are `executor missing-handoff`, `orchestrator scenario`, `orchestrator information`, and `orchestrator parallel`. Use a fresh fixture and output for every attempt. A failed automatic check returns exit code 1. Review the `manual_review` items and agent trace; response claims alone are not evidence of actual delegation, concurrency, plan-tab updates, or check execution. The copied skill uses a flat discovery layout, so these tests do not establish discovery of the original nested skills.
