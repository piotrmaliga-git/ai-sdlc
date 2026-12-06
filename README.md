# AI SDLC

Reusable GitHub Copilot agents, skills, and scenario-based evaluators for AI-assisted software development.

This repository provides workflow guidance and test harnesses—not a software product or application. Use the agents to coordinate and implement scoped work, the skills for repeatable development tasks, and the evaluators to inspect the artifacts produced in controlled scenarios.

## Install the ai-sdlc plugin

The [ai-sdlc plugin](plugin/README.md) packages the agents, skills, and MCP configuration for supported GitHub Copilot clients. The marketplace is hosted on GitHub; you do not need a local clone.

1. Install [Git](https://git-scm.com/install/windows) and [GitHub Copilot CLI](https://docs.github.com/en/copilot/how-tos/copilot-cli/set-up-copilot-cli/install-copilot-cli). You need a GitHub account with Copilot access. On Windows, install the CLI with PowerShell:

   ```powershell
   winget install GitHub.Copilot
   ```

   Open a new PowerShell window and check `copilot --version`.

2. Run `copilot`, enter `/login`, and follow the sign-in prompts. Enter `/exit` to return to the shell.

3. Register the online marketplace and install the plugin. Run each command separately:

   ```powershell
   copilot plugin marketplace add piotrmaliga-git/ai-sdlc
   copilot plugin install ai-sdlc@ai-sdlc-marketplace
   copilot plugin list
   ```

   Confirm that `ai-sdlc` appears in the list. Start a new Copilot session in your project and use `/env` to inspect loaded components.

If `ai-sdlc-marketplace` is already registered to a missing local path, try `copilot plugin marketplace remove ai-sdlc-marketplace --force` before step 3. This also uninstalls plugins associated with that marketplace. Continue only if removal succeeds.

The marketplace also lists TokenEconomizer as an optional, separately installed companion plugin. See the [plugin installation guide](plugin/README.md) for MCP requirements, troubleshooting, VS Code, the GitHub Copilot app, and project-specific limitations. The evaluation harness remains in this repository rather than being installed by the plugin.

## What’s included

### Agents

- [Orchestrator](.github/agents/orchestrator.agent.md) coordinates substantial implementation requests: clarifies requirements, plans and delegates bounded work, integrates results, and reports verified evidence.
- [Executor](.github/agents/executor.agent.md) implements an approved handoff, runs focused checks, and reports changes and results back to the Orchestrator.

### Skills

The skills provide focused guidance for common development workflows:

- **Git:** [branch naming](.github/skills/git/branch-naming/SKILL.md), [commits](.github/skills/git/commit-changes/SKILL.md), and [pushing changes](.github/skills/git/push-changes/SKILL.md).
- **GitHub:** [pull request descriptions](.github/skills/github/pull-request-description/SKILL.md), including use of the repository’s PR template and verified validation evidence.
- **Playwright:** [E2E tests](.github/skills/playwright/e2e/SKILL.md) and [screenshot evidence](.github/skills/playwright/screenshot-evidence/SKILL.md), following the project’s documented testing and visual-review requirements.

### Evaluators

- [Agent evaluators](tests/agents/README.md) cover Executor and Orchestrator scenarios, including scoped implementation, information requests, and delegation.
- [Skill evaluators](tests/skills/README.md) cover task-specific workflows and evaluate observable outputs in disposable repositories.

Evaluators are scenario-based checks, not agent runners. They inspect artifacts and identify items that need human review; they do not prove that Copilot loaded a particular agent or skill, performed a delegation, or ran a reported command.

## MCP server catalog

The catalog below covers the server types relevant to these workflows. The shared [`.mcp.json`](.mcp.json) declares only the read-only GitHub server; the distributable plugin also configures Playwright, Chrome DevTools, and Nx.

| Server | Use in AI SDLC | Setup |
|---|---|---|---|
| [GitHub MCP server](https://github.com/github/github-mcp-server) | Read repository, issue, pull request, and workflow context. | Shared configuration; authentication and policy approval may be needed. |
| [Pylance Python support](https://marketplace.visualstudio.com/items?itemName=ms-python.vscode-pylance) | Inspect Python code, diagnostics, and environments, including the evaluator scripts. | VS Code extension; Pylance is not an MCP server and is not bundled by the plugin. |
| [Playwright MCP server](https://github.com/microsoft/playwright-mcp) | Explore a running UI and assist with Playwright evidence. | Bundled by the plugin; requires Node.js 20+ and a browser. |
| [Chrome DevTools MCP server](https://github.com/ChromeDevTools/chrome-devtools-mcp) | Inspect browser console, network, and performance when debugging a UI. | Bundled by the plugin; requires Node.js LTS, npm, and Chrome. |
| [Nx MCP server](https://nx.dev/docs/features/enhance-ai) | Provide Nx documentation and workspace context for Nx-based projects. | Bundled by the plugin; requires an Nx workspace (Nx 21.4+). This repository is not an Nx workspace. |

No Python MCP server is currently specified; Pylance is available as VS Code language support, not as an MCP server. The browser servers are useful when working with an application, which this repository does not contain. Configuration does not guarantee a server is connected or accessible to a particular agent. Trust and authenticate servers as needed, review tool requests, and never commit credentials.

## Getting started

1. Open this repository in a GitHub Copilot environment that supports repository agents and skills.
2. Confirm the relevant agent or skill is available, and check that the GitHub MCP server connects if your task needs GitHub context.
3. Give the agent a clearly scoped task. For delegated implementation, the Orchestrator coordinates the work and the Executor handles the approved implementation handoff.
4. Review the resulting changes, execution trace, and validation evidence. Agent or skill guidance does not replace code review or project-specific acceptance checks.

## Run the evaluator self-tests

Install Git, Python 3.9 or newer, and [uv](https://docs.astral.sh/uv/getting-started/installation/). From the repository root, run all automated evaluator self-tests:

```powershell
uv run --with pytest --with pyyaml python -m pytest tests -q
```

Run one suite by replacing `tests` with `tests\agents` or `tests\skills`. These self-tests validate the evaluator code and scenarios; they do not launch Copilot or execute an agent or skill scenario.

The [CI workflow](.github/workflows/skill-tests.yml) runs the self-tests on pull requests targeting `main` and on manual dispatch.

## Run an evaluation scenario

To evaluate an actual agent or skill attempt, follow the corresponding guide:

- [Agent evaluation guide](tests/agents/README.md)
- [Skill evaluation guide](tests/skills/README.md)

Each guide explains how to prepare a **new disposable repository**, run the scenario in the intended Copilot environment, and evaluate its output. Use a fresh fixture for each attempt. The push-changes scenario has additional Node.js/npm requirements and uses a local fixture remote; follow its guide and do not run it against a real checkout.

An automatic pass is not, by itself, a successful evaluation. Review the generated `manual_review` items and execution trace before drawing conclusions. In particular, the current Playwright scenarios check that the missing-application limitation is reported; they do not test a running product UI.

## Scope and limitations

- This repository contains reusable instructions and evaluator tests, not an application implementation.
- Scenario checks focus on observable artifacts and expected blocker handling. Human review is required for behavior that cannot be established from those artifacts.
- Evaluator results should be treated as evidence for a specific scenario and run, not as a general guarantee of agent quality or runtime discovery.
