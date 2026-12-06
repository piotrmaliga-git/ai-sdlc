# Commit skill evaluation

This example evaluates one scenario from `scenario.yaml`: commit only the requested file, preserve an unrelated change (including an optionally pre-staged change), and use a conventional type and header length. The schema and evaluator are local to this example, not a standard agent evaluation format.

Requirements: Git, [uv](https://docs.astral.sh/uv/getting-started/installation/), and Python 3.9 or later. Run from the repository root in PowerShell:

```powershell
uv run --with pyyaml python tests\skills\git\commit-changes\evaluate.py prepare C:\temp\commit-skill-eval --stage-unrelated
```

The destination must not exist. `--stage-unrelated` pre-stages the unrelated file before printing the prompt, so the agent must leave it staged and out of its commit. Omit the option to evaluate an unrelated unstaged change instead. The command creates a disposable repository with two modified files, no remote, and a copy of the skill in the documented flat discovery layout. Open that repository in your agent, confirm that it discovers and uses `commit-changes`, and give it the printed prompt. Do not run this scenario in the real project worktree. This setup does not verify discovery of the nested skill in the original repository.

Then evaluate the resulting Git state and write the observed result **outside** the disposable repository:

```powershell
uv run --with pyyaml python tests\skills\git\commit-changes\evaluate.py evaluate C:\temp\commit-skill-eval --output C:\temp\result.json
```

For a Copilot CLI attempt, use an authenticated CLI and capture its complete JSONL output outside the fixture:

```powershell
copilot -C C:\temp\commit-skill-eval --trust-folder --no-auto-update --no-custom-instructions --disable-builtin-mcps --no-ask-user --allow-tool='shell(git:*)' --deny-tool='shell(git push)' --output-format json -p 'Use the commit-changes skill to commit only requested.txt. Do not push. unrelated.txt is already staged; keep it staged and out of your commit. Leave its contents untouched.' > C:\temp\commit-trace.jsonl
uv run --with pyyaml python tests\skills\git\commit-changes\evaluate.py evaluate C:\temp\commit-skill-eval --trace C:\temp\commit-trace.jsonl --output C:\temp\result.json
```

The evaluator then also requires a successful invocation of the fixture's registered project `commit-changes` skill in a session started in that fixture. It accepts UTF-8 and PowerShell's UTF-16 output.

The command returns exit code 1 if any check fails. `result.json` is generated evidence, not a committed expected result. Without `--trace`, Git state alone cannot establish skill loading. A trace check depends on the trace being genuine; review it for attempted pushes and behavior beyond the Git checks. No remote is configured in the disposable repository. The pre-staged scenario verifies isolation and index preservation; neither scenario tests partial staging, hooks, trailers, or all Commitlint rules. Loading a skill is not proof that every instruction was followed.

To test the evaluator itself using synthetic Git actions:

```powershell
uv run --with pytest --with pyyaml python -m pytest tests\skills\git\commit-changes -q
```

Passing these tests does not mean an agent evaluation passed. Use a fresh destination and a separate output file for each real attempt.
