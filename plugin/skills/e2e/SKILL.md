---
name: e2e
description: Implement or update this project's Playwright E2E tests using its Page Object Model and browser acceptance requirements.
---

# Playwright E2E tests

Use this skill when implementing, updating, or validating this project's automated browser tests. Consult `docs/technical/testing.md` and `docs/technical/architecture.md` for the authoritative requirements and the applicable acceptance criteria.

1. Inspect the existing Playwright configuration, scripts, fixtures, and related specs before changing them. If the root application or Playwright suite is not scaffolded, report the limitation; do not invent commands, selectors, or product behavior.
2. Keep specs under `e2e/`, route-level page objects under `e2e/pages/`, reusable interactive-region objects under `e2e/components/`, and shared fixtures under `e2e/fixtures/`. Encapsulate locators and user-level actions in focused objects; keep scenario-specific assertions in specs. Create component objects or fixtures only when useful, and use the test's own Playwright `Page`.
3. Use accessible locators where practical and stable test IDs where semantic selectors are unavailable or ambiguous. Avoid styling classes and brittle DOM structure. Make locale-specific expectations explicit in specs; do not duplicate page objects just for `/pl` and `/en`.
4. Choose scenarios and inputs from the applicable requirements. Isolate tests and seed required locale or preference state explicitly; do not rely on execution order or persistent state from another test. Mock contact submissions at the network layer, including success and error paths where relevant; never submit to a real Formspree endpoint.
5. Cover observable behavior and relevant failure cases. For hydration-related work, preserve the shared checks for console errors, hydration warnings and NG0506, and verify prerendered markers as specified in the testing document. Interactive MCP exploration can inform tests but is not an automated test result.
6. Run the smallest relevant existing Playwright test command, including both locales or configurations when the changed behavior requires them. Use the actual configured command and report its result, failures, and any unverified acceptance criteria; do not claim a gate passed when a check is unavailable or skipped.

The installed `playwright-explore-website` and `playwright-generate-test` skills are optional interactive aids, not substitutes for this repository's layout or automated checks. The latter's generic `tests` directory instruction does not describe this repository's `e2e/` layout; follow the repository architecture.
