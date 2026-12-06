# ai-sdlc plugin

An [Agent Plugins 1.0](https://docs.github.com/en/copilot/concepts/customizations/plugins) package for supported Copilot clients.

## What it contains

- The **Orchestrator** and **Executor** agents (Copilot-specific).
- Six skills: `branch-naming`, `commit-changes`, `push-changes`, `pull-request-description`, `e2e`, and `screenshot-evidence`.
- MCP configuration for the read-only GitHub endpoint, plus Playwright and Chrome DevTools (both pinned to specific versions).

The marketplace also lists [Microsoft TokenEconomizer](https://github.com/microsoft/TokenEconomizer) as a required companion plugin. Install it in addition to ai-sdlc; see step 4 of the [installation guide](#install-from-the-marketplace).

## Contents

- [Install from the marketplace](#install-from-the-marketplace)
- [Troubleshooting and removal](#troubleshooting-and-removal)
- [VS Code and the Copilot app](#vs-code-and-the-copilot-app)
- [Verify and use](#verify-and-use)
- [Requirements and limitations](#requirements-and-limitations)
- [Maintain the package](#maintain-the-package)

## Install from the marketplace

You need [Git](https://git-scm.com/install/) and a GitHub account with Copilot access. No local ai-sdlc checkout is needed.

### 1. Install Copilot CLI

Skip this step if `copilot --version` already works.

**Windows** (PowerShell; open a new window afterwards):

```powershell
winget install GitHub.Copilot
```

**Linux** (needs `curl` and `bash`):

```bash
curl -fsSL https://gh.io/copilot-install | bash
```

**macOS** (needs [Homebrew](https://brew.sh/)):

```bash
brew install --cask copilot-cli
```

If `copilot` is not found afterwards, see the [official installation guide](https://docs.github.com/en/copilot/how-tos/copilot-cli/set-up-copilot-cli/install-copilot-cli).

### 2. Sign in

Run `copilot`, enter `/login`, and follow the prompts. Enter `/exit` to return to your terminal. Skip this if you are already signed in.

### 3. Install the plugin

Run these commands one at a time (PowerShell on Windows, a terminal on Linux or macOS). You can run them from any project.

```bash
copilot plugin marketplace add piotrmaliga-git/ai-sdlc
copilot plugin install ai-sdlc@ai-sdlc-marketplace
```

### 4. Install TokenEconomizer

TokenEconomizer is a required companion plugin. Install it in addition to ai-sdlc, because installing ai-sdlc does not install it automatically.

```bash
copilot plugin install tokeneconomizer@ai-sdlc-marketplace
```

TokenEconomizer needs Python 3.10+ and runs repository hooks once you trust its source and approve them. Read its [installation guide](https://github.com/microsoft/TokenEconomizer/blob/main/plugin/README.md) first.

### 5. Verify the installation

```bash
copilot plugin list
```

Confirm that both `ai-sdlc` and `tokeneconomizer` are listed. Then start a new Copilot session and use `/env` to see the loaded components.

## Troubleshooting and removal

- **Stale marketplace registration** (an older local `ai-sdlc-marketplace` pointing to a missing checkout): run `copilot plugin marketplace remove ai-sdlc-marketplace --force`, then add the GitHub marketplace again. This also uninstalls plugins from that marketplace, so continue only if removal succeeds.
- **Uninstall:** `copilot plugin uninstall ai-sdlc@ai-sdlc-marketplace` and `copilot plugin uninstall tokeneconomizer@ai-sdlc-marketplace`, then `copilot plugin marketplace remove ai-sdlc-marketplace`.

## VS Code and the Copilot app

**VS Code:** run **Chat: Open Customizations**, choose the **Copilot** harness, and open **Plugins**. Plugins installed by the CLI are discovered automatically. To install manually, choose **+** beside **User** or **Workspace** and enter the absolute path to this `plugin` directory. Enable `chat.plugins.enabled` if needed, then start a new session. Local installs may be cached, so reinstall after editing the package.

**GitHub Copilot app:** open **Customize** > **Installed** and check that `ai-sdlc` is present and enabled. If it is missing, add `https://github.com/piotrmaliga-git/ai-sdlc` in **Customize** > marketplace settings, search for `ai-sdlc`, and select **Install**.

## Verify and use

In a fresh session, check that:

- the plugins `ai-sdlc` and `tokeneconomizer` are enabled;
- the Orchestrator and Executor agents and the six skills appear;
- the GitHub, Playwright, and Chrome DevTools MCP servers are available.

Installing the plugin does not guarantee its instructions are selected or followed.

## Requirements and limitations

| Item | Detail |
|---|---|
| Playwright MCP | Node.js 20+ and a browser. |
| Chrome DevTools MCP | Node.js LTS, npm, and Chrome. |
| GitHub MCP | Authentication is managed by the client and may be restricted by policy. No credentials are included. Review access and trust prompts. |
| Nx MCP | Not bundled. In an Nx 21.4+ workspace, add it yourself with command `npx` and args `nx mcp`. |
| Pylance | A VS Code extension, not an MCP server. Not configured by this plugin. |
| Hooks | None are bundled. |
| Evaluators | The scenario evaluators in `tests/` are a development harness. They stay in the repository and are not installed. |

Important to know before relying on the agents and skills:

- They are copied **unchanged** from this repository.
- Some need `docs/implementation-plan.md`, `docs/technical/`, or other project documents that are **not included**. Supply compatible documents in your project or adapt the instructions.
- The agent profiles require specific models and may not run if your client or account cannot provide them.
- Project or user customizations with the same names can take precedence.

## Maintain the package

**Source of truth:** `.github/agents/`, `.github/skills/`, and `.mcp.json` at the repository root.

When you change a source file:

1. Copy the changed agent, or the whole skill directory, into the plugin. Skills must be immediate subdirectories of `plugin/skills/`.
2. Keep the GitHub endpoint URL in `plugin/mcp.json` the same as in `.mcp.json`. Only `type` differs on purpose: `http` in the repository, `streamable-http` in the Agent Plugins schema.
3. Bump the pinned Playwright and Chrome DevTools versions deliberately, and update `plugin/test_plugin.py` to match.

When you release:

1. Update the version in the plugin manifest and in both marketplace catalogs.
2. Keep the TokenEconomizer entry pinned to a commit SHA in both catalogs.

Check everything from the repository root:

```powershell
uv run --with pytest --with pyyaml python -m pytest plugin\test_plugin.py tests -q
```

These checks detect drift in bundled files. They do not test runtime discovery or model behavior, so verify in a real client session. For scenario evaluation, see the [evaluator guides](../README.md#evaluating-an-agent-or-skill).
