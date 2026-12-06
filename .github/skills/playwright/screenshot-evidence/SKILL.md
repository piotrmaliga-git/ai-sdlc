---
name: screenshot-evidence
description: Capture and review reproducible Playwright screenshot evidence for this project's responsive UI and stage gates.
---

# Playwright screenshot evidence

Use this skill for screenshot evidence or visual review of this project's UI. Read `docs/implementation-plan.md`, `docs/technical/testing.md`, and `docs/product/design-and-assets.md` for the applicable gate, visual requirements, and reference assets.

1. Identify the source revision, target URL, build mode, and affected page or state. Use an existing configured local or approved preview server; verify it is ready. If the app or required state is unavailable, report the blocker rather than fabricating evidence. Do not send form submissions to a real endpoint.
2. For Stage 4 group gate evidence, capture the affected sections at widths of 390 and 1440 CSS pixels for each combination of `/pl` and `/en` and light and dark themes. Include each temporary style alternative when it is in scope. For other tasks, select and report the relevant subset; do not present partial coverage as the full gate.
3. Set viewport height, device scale, locale, theme, style, and state explicitly or record their actual values. Verify the displayed route, theme, and selected style before capture. Use isolated browser state for each case; wait for rendering, fonts, and relevant images or UI state to be ready. Account for lazy-loaded content and motion without changing the behavior under review.
4. Use Playwright's screenshot capability for the required gate evidence; use full-page captures for layout and viewport or element captures for details where useful. Name files so locale, theme, width, style, and state are identifiable. Save review artifacts outside the repository unless the task explicitly requires tracked files, and attach them to the gate report when applicable.
5. Inspect the captured images, not just their successful creation. Compare against project requirements and the business-card brand reference; inspiration images inform layout and interaction, not branding or colors. Report visible defects, missing images, skipped matrix cases, and artifact paths with viewport height, scale, browser, URL, build mode, and revision.
6. Screenshots are review evidence, not proof of keyboard accessibility, contrast, reduced motion, hydration, or test success. Perform or report those checks separately as required. There is no pixel-diff gate until a baseline exists; never silently create or update a baseline.

Playwright MCP can assist interactive capture; Chrome DevTools MCP can assist diagnosis, but does not replace the required Playwright evidence or automated E2E and accessibility runs. Do not upload screenshots or attach them to a pull request unless requested or required by the active gate workflow.
