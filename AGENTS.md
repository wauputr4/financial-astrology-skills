# Agent guidance

This repository contains open Agent Skills. Keep skills portable across Claude Code, Codex, OpenCode, Cursor, GitHub Copilot, and other skills-compatible agents.

Guidelines:

- Do not add Hermes-specific frontmatter or private user context to `SKILL.md`.
- Keep `SKILL.md` concise and move detailed protocols to `references/`.
- Keep scripts self-contained and fail with clear dependency messages.
- Never present exploratory market results as financial advice.
- Validate with `npx skills add . --list` before publishing.
