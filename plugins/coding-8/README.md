# Coding Playbook 8.7.0

Made by `scripts/build_plugin.py` from `playbooks/coding` in https://github.com/krystianzajac/business-os, for the release tag `coding-v8.7.0`. Do not edit it here.

Licences: `playbook/LICENSING.md`. In a page of the playbook, a link to `../../recipes/` means `playbook/RECIPES/` here. Links to other files that are not in this folder open in the repository.

These recipes are draft-only: `RECIPES/agent-teams/RECIPE.md`, `RECIPES/brief-and-scope/RECIPE.md`, `RECIPES/durable-memory-and-resume/RECIPE.md`, `RECIPES/independent-parallel-verification/RECIPE.md`, `RECIPES/onboard-agent-identity/RECIPE.md`, `RECIPES/qualify-agent-for-role/RECIPE.md`, `RECIPES/stay-current/RECIPE.md`, `RECIPES/versioning/RECIPE.md`, `RECIPES/weekly-retro/RECIPE.md`. An agent that follows one will prepare and show, and stop before any effect.

These recipes are draft-only: `RECIPES/one-list-of-decisions/RECIPE.md`, `RECIPES/one-task-list/RECIPE.md`, `RECIPES/work-with-other-agents/RECIPE.md`. An agent that follows one will follow its first step, which says what stops and what goes on.

For an agent without plugins, copy this whole folder into your project and add this line to the file your agent reads first, usually `AGENTS.md`:

> When a task matches one of the skills in `coding-8/skills/`, read that `SKILL.md` before you start.

To update, replace the whole folder. Copying it grants no access and changes no settings.

## Install

- Claude Code: `/plugin install coding-8 --marketplace krystianzajac/business-os`
- Codex: `codex plugin marketplace add krystianzajac/business-os`, then `codex plugin add coding-8@business-os`

The first time a skill opens a page of the plugin, Claude Code asks you to allow reading the plugin's folder. Allow it, or the skill cannot read the playbook.

To stay on this exact version, add `#coding-v8.7.0` to the marketplace name in Claude Code, or `--ref coding-v8.7.0` in Codex.

## What has been tested

The skills are plain text with a name and a description, so they are not tied to one agent. An agent that is not named here as tested is not tested.

- **Claude Code 2.1.346, 16 requests, each in a fresh session (Sonnet, default permission mode, throwaway projects), run on Coding 7.0.0 (plugin coding-7):** the right skill opened in 12 of 12 playbook requests, and none of 4 requests outside the playbook opened one.
- **Coding 8.7.0 (this plugin): not run in sessions.** Since 8.0.1 the skills coding-start, coding-plan, coding-review and coding-release read MASTER_PLAYBOOK.md and FORMS/ pages, coding-brief also reads three FORMS/ pages, and coding-stay-current, coding-retro, coding-decisions, coding-agents and coding-tasks are new. The results above are those of 7.0.0, and are not claimed for 8.7.0. A repository test checks that every page a skill reads exists in the plugin and in the release ZIP.
- **Draft-only recipes** stopped and showed what they would do, in every row where one opened.
- **Reading the plugin's pages needs the user's permission the first time.** In a headless run it was refused.
- **Codex and the plain copy: not tested.** Installing from GitHub itself and from the published tag: not checked.

## Guards

This plugin installs no guard, hook or setting. A guard that the playbook describes protects only the agent in which you set it up and saw it refuse. One set up in Claude Code does not protect another agent.
