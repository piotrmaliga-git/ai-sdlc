# ai-sdlc plugin

This is an [Agent Plugins 1.0](https://docs.github.com/en/copilot/concepts/customizations/plugins) package for supported Copilot clients. It includes the repository's Orchestrator and Executor agents, all six skills, the read-only GitHub MCP endpoint, and the Playwright and Nx MCP servers. The agents are Copilot-specific; skills and MCP configuration use the portable format.

## Install locally

Install Git and [GitHub Copilot CLI](https://docs.github.com/en/copilot/how-tos/copilot-cli/set-up-copilot-cli/install-copilot-cli). To use the plugin in another repository, clone ai-sdlc to a persistent location, then register its `plugin` directory. For example, in PowerShell:

```powershell
git clone https://github.com/piotrmaliga-git/ai-sdlc.git "$HOME\ai-sdlc"
copilot plugin marketplace add "$HOME\ai-sdlc\plugin"
copilot plugin install ai-sdlc@ai-sdlc-marketplace
copilot plugin list
```

If `"$HOME\ai-sdlc"` already exists, skip the clone and use the absolute path to your existing ai-sdlc checkout's `plugin` directory in the marketplace command. Quote paths containing spaces. You can run these commands while in your own project; the plugin directory does not need to be copied into it.

Alternatively, if you are already in the root of an ai-sdlc checkout, use the relative path:

```powershell
copilot plugin marketplace add .\plugin
copilot plugin install ai-sdlc@ai-sdlc-marketplace
copilot plugin list
```

The local marketplace loads the plugin from this checkout; keep it available and start a new Copilot session in your project. Start a new session after plugin changes as well. To remove it, run `copilot plugin uninstall ai-sdlc@ai-sdlc-marketplace`, then `copilot plugin marketplace remove ai-sdlc-marketplace`.

If adding the marketplace reports that the local path does not exist, check that it points to the `plugin` directory **inside the ai-sdlc checkout**, not inside your project. For example, use `Test-Path "$HOME\ai-sdlc\plugin"` and substitute your actual checkout path if needed. If adding the marketplace fails, the subsequent install will also fail with `Marketplace "ai-sdlc-marketplace" not found`; fix the path and rerun the add and install commands.

### VS Code

Open **Chat: Open Customizations**, choose the **Copilot** harness, and inspect **Plugins**. VS Code discovers plugins installed by Copilot CLI. Alternatively, select **Plugins**, then **+** beside **User** or **Workspace**, and enter the absolute path to this `plugin` directory. Enable `chat.plugins.enabled` if necessary. Start a new Copilot session and verify the components. Direct local installs may be cached; reinstall after editing the package.

### GitHub Copilot app

Open **Customize** > **Installed** and check whether `ai-sdlc` is available and enabled after the CLI installation. The app's documented installation path is a marketplace: if the local CLI marketplace is not available in the app, publish the *contents* of `plugin` as a separate Git repository, including `.github/plugin/marketplace.json`, and add that repository's GitHub URL or Git URL through **Customize** > marketplace settings. Then search for `ai-sdlc` and select **Install**. The catalog is inside `plugin`, not at this repository's root, so adding `piotrmaliga-git/ai-sdlc` itself as a marketplace will not find this catalog.

## Verify and use

Start a fresh session in the intended client and workspace. Check the plugin is enabled, the Orchestrator and Executor agents and the six skills appear, and the GitHub, Playwright, and Nx MCP servers are available. Playwright requires Node.js 20+ and a browser; Nx requires an Nx workspace (Nx 21.4+ for the `npx nx mcp` command). The GitHub MCP connection requires client-managed authentication and may be restricted by policy; no credentials are included. Review server access and trust prompts. Installing the plugin does not guarantee that its instructions are selected or followed.

The agents and skills are copied **unchanged** from this repository. Some require `docs/implementation-plan.md`, `docs/technical/` or other project-specific documents and product assumptions that are not included here. Supply compatible documents in the target project or adapt the source instructions before relying on those workflows. The agent profiles also require their named models and may not run if the client or account cannot provide them. Existing project or user customizations with the same names can take precedence.

The optional Pylance Python language support and Chrome DevTools MCP described in the repository README are not configured by this plugin. Pylance is a VS Code extension, not an MCP server. This repository has no hooks to bundle. The scenario evaluators in `tests/` are a development-time harness, not a Copilot runtime component; they remain in this repository and are not installed into other workspaces.

## Maintain the package

The source of truth is `.github/agents/`, `.github/skills/`, and `.mcp.json` at the repository root. When changing them, copy the changed agent or entire skill directory into the corresponding plugin location, keeping skills as immediate subdirectories of `plugin/skills/`. Keep the GitHub endpoint in `plugin/mcp.json` aligned with `.mcp.json`; the plugin also bundles optional Playwright and Nx stdio servers. Update the version in both manifests when releasing a new package. Run from the repository root:

```powershell
uv run --with pytest --with pyyaml python -m pytest plugin\test_plugin.py tests -q
```

The package checks detect drift in bundled agents and skill files, not runtime discovery or model behavior. See the [evaluator guides](../README.md#run-an-evaluation-scenario) for scenario evaluation and review the actual client session.
