---
name: branch-naming
description: Choose a conventional, descriptive Git branch name for the current task.
---

# Branch naming

When starting work on a task in a new Copilot worktree session, choose a descriptive branch name before making changes using the app's branch-renaming feature, if the branch has not already been named. Also apply these rules when explicitly asked to name or rename a branch.

Describe the primary change with a short, lowercase kebab-case name. Use a conventional change type such as `feat`, `fix`, `docs`, `style`, `refactor`, `perf`, `test`, `build`, `ci`, `chore`, or `revert`.

For branches created or renamed directly with Git, use `<type>/<description>`, for example `feat/contact-form`, `fix/language-redirect`, or `docs/orchestration-runbook`. Include an issue number when one is provided and useful.

For the Copilot app's branch-renaming tool, provide only the lowercase kebab-case `<description>` without a slash or type (for example `contact-form`); the tool accepts that format and applies any configured prefix itself. Respect the app's length limit. Do not try to work around the tool's accepted format by renaming the branch with Git.

Honor an explicitly requested branch name. Do not rename an existing named, shared, or protected branch without authorization.
