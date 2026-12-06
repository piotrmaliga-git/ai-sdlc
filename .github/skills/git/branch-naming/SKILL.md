---
name: branch-naming
description: Choose a conventional, descriptive Git branch name for the current task.
---

# Branch naming

When starting work on a task in a new Copilot worktree session, choose a descriptive branch name before making changes using the app's branch-renaming feature, if the branch has not already been named. Also apply these rules when explicitly asked to name or rename a branch.

Use `<type>-<description>`, where the description is short, lowercase kebab-case and the type is one of `feat`, `fix`, `docs`, `style`, `refactor`, `perf`, `test`, `build`, `ci`, `chore`, or `revert`. For example: `feat-contact-form`, `fix-language-redirect`, or `docs-orchestration-runbook`. Include an issue number when one is provided and useful.

For the Copilot app's branch-renaming tool, omit any prefix the app applies automatically and respect the app's length limit. For example, provide `contact-form` if the configured prefix already supplies `feat-`; otherwise provide `feat-contact-form`. If the configured prefix prevents the requested final format, report the limitation rather than bypassing the app with Git.

Honor an explicitly requested branch name. Do not rename an existing named, shared, or protected branch without authorization.
