# ai-sdlc plugin

This is an [Agent Plugins 1.0](https://docs.github.com/en/copilot/concepts/customizations/plugins) package for supported Copilot clients. It includes the repository's Orchestrator and Executor agents, all six skills, the read-only GitHub MCP endpoint, and the Playwright and Chrome DevTools MCP servers (pinned to specific versions). The agents are Copilot-specific; skills and MCP configuration use the portable format.

The ai-sdlc marketplace also lists [Microsoft TokenEconomizer](https://github.com/microsoft/TokenEconomizer) as a separate companion plugin. It is not bundled into or automatically installed with ai-sdlc.

## Install from the marketplace

You need [Git](https://git-scm.com/install/) and a GitHub account with Copilot access. Install GitHub Copilot CLI for your operating system, then sign in and install the plugin using the shared steps below. No local ai-sdlc checkout is needed.

### 1. Install Copilot CLI

Skip this step if `copilot --version` already works.

**Windows:** In PowerShell, use WinGet:

```powershell
winget install GitHub.Copilot
```

Open a new PowerShell window after installation.

**Linux:** In a terminal with `curl` and `bash` installed, run:

```bash
curl -fsSL https://gh.io/copilot-install | bash
```

**macOS:** In a terminal with [Homebrew](https://brew.sh/) installed, run:

```bash
brew install --cask copilot-cli
```

Check `copilot --version` in your terminal. If the command is not found, follow the [official CLI installation guide](https://docs.github.com/en/copilot/how-tos/copilot-cli/set-up-copilot-cli/install-copilot-cli) for alternative installation methods and setup.

### 2. Sign in

Run `copilot`, enter `/login`, and follow the sign-in prompts. Enter `/exit` to return to your terminal. If you are already signed in, you can skip login.

### 3. Install the plugin

Run these commands separately in PowerShell on Windows or a terminal on Linux or macOS:

```bash
copilot plugin marketplace add piotrmaliga-git/ai-sdlc
copilot plugin install ai-sdlc@ai-sdlc-marketplace
copilot plugin list
```

Confirm that `ai-sdlc` appears in the list. You can run these commands from your own project. Start a new Copilot session after installing or updating the plugin, then use `/env` to inspect loaded components.

### Troubleshooting and optional plugins

To install TokenEconomizer separately from the same registered marketplace:

```bash
copilot plugin install tokeneconomizer@ai-sdlc-marketplace
```

TokenEconomizer requires Python 3.10+ and runs repository hooks after you trust its source and approve the hooks. Review its [installation guide](https://github.com/microsoft/TokenEconomizer/blob/main/plugin/README.md) before enabling it; installing ai-sdlc alone does not install or enable TokenEconomizer.

If an older local `ai-sdlc-marketplace` registration points to a missing checkout, try `copilot plugin marketplace remove ai-sdlc-marketplace --force` before adding the GitHub-hosted marketplace. This also uninstalls plugins associated with that marketplace. Continue only if removal succeeds. To remove an installation later, uninstall its plugins with `copilot plugin uninstall ai-sdlc@ai-sdlc-marketplace` and unregister the marketplace with `copilot plugin marketplace remove ai-sdlc-marketplace`.

### VS Code

Open **Chat: Open Customizations**, choose the **Copilot** harness, and inspect **Plugins**. VS Code discovers plugins installed by Copilot CLI. Alternatively, select **Plugins**, then **+** beside **User** or **Workspace**, and enter the absolute path to this `plugin` directory. Enable `chat.plugins.enabled` if necessary. Start a new Copilot session and verify the components. Direct local installs may be cached; reinstall after editing the package.

### GitHub Copilot app

Open **Customize** > **Installed** and check whether `ai-sdlc` is available and enabled after the CLI installation. If the CLI marketplace is not available in the app, add `https://github.com/piotrmaliga-git/ai-sdlc` through **Customize** > marketplace settings. Then search for `ai-sdlc` and select **Install**.

## Verify and use

Start a fresh session in the intended client and workspace. Check the plugin is enabled, the Orchestrator and Executor agents and the six skills appear, and the GitHub, Playwright, and Chrome DevTools MCP servers are available. Playwright requires Node.js 20+ and a browser; Chrome DevTools requires Node.js LTS, npm, and Chrome. The Nx MCP server is not bundled; in an Nx workspace (Nx 21.4+), add it yourself with command `npx` and args `nx mcp`. The GitHub MCP connection requires client-managed authentication and may be restricted by policy; no credentials are included. Review server access and trust prompts. Installing the plugin does not guarantee that its instructions are selected or followed.

The agents and skills are copied **unchanged** from this repository. Some require `docs/implementation-plan.md`, `docs/technical/` or other project-specific documents and product assumptions that are not included here. Supply compatible documents in the target project or adapt the source instructions before relying on those workflows. The agent profiles also require their named models and may not run if the client or account cannot provide them. Existing project or user customizations with the same names can take precedence.

The optional Pylance Python language support described in the repository README is not configured by this plugin. Pylance is a VS Code extension, not an MCP server. This repository has no hooks to bundle. The scenario evaluators in `tests/` are a development-time harness, not a Copilot runtime component; they remain in this repository and are not installed into other workspaces.

## Maintain the package

The source of truth is `.github/agents/`, `.github/skills/`, and `.mcp.json` at the repository root. When changing them, copy the changed agent or entire skill directory into the corresponding plugin location, keeping skills as immediate subdirectories of `plugin/skills/`. Keep the GitHub endpoint URL in `plugin/mcp.json` aligned with `.mcp.json`; the `type` value intentionally differs (`http` in the repository config, `streamable-http` in the Agent Plugins schema). The plugin also bundles pinned Playwright and Chrome DevTools stdio servers; bump those versions deliberately and update `plugin/test_plugin.py`. The TokenEconomizer marketplace entry is pinned to a commit SHA in both catalogs. Update the version in the plugin manifest and both marketplace catalogs when releasing a new package. Run from the repository root:

```powershell
uv run --with pytest --with pyyaml python -m pytest plugin\test_plugin.py tests -q
```

The package checks detect drift in bundled agents and skill files, not runtime discovery or model behavior. See the [evaluator guides](../README.md#run-an-evaluation-scenario) for scenario evaluation and review the actual client session.
