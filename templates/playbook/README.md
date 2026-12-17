# Playbook templates

One template for each standing document, so that every playbook has the same structure. The folder mirrors a playbook: `MASTER_PLAYBOOK.md` here governs `MASTER_PLAYBOOK.md` there. `AGENTS/agent.md` governs every agent role file except `devils-advocate.md`, which has its own template, and `human-roles.md`, which has none.

## The words we use

| Word | Meaning | Where it lives |
|---|---|---|
| Playbook | Everything one function needs to work: rules, routes, roles and limits | One package in `playbooks/` or `candidates/` |
| Recipe | One shared way to do a job, for any playbook | `recipes/` |
| Cookbook | The recipes that one playbook uses | `COOKBOOK.md` in the playbook |
| Form | A record that somebody fills in | `FORMS/` in the playbook |
| Template | The fixed structure of a playbook document | This folder only |

## Write or refresh a playbook

1. Copy the template and keep its `Template:` line. It says which version the document follows.
2. Follow each `> Instruction:` line, then delete it.
3. Replace each `[FILL: ...]` field with this playbook's own text.
4. Keep all other text word for word and in the same order. Write your own text only in place of a field, or under a heading of your own. Tables and lists may have more rows. The devil's advocate is the same in every playbook, apart from its reading list, examples and contacts.
5. Keep every heading, in order. If a section does not apply, write `Not applicable:` and the reason in its field. You may add your own headings, except in `devils-advocate.md`.
6. Refer to another playbook by name only, never with a version number. Exact versions belong in one machine-readable file. Only CHANGELOG.md may mention old versions.
7. In START_HERE.md, make every file name a relative link.
8. Move the fill-in records from `templates/` to `FORMS/` and fix every reference. Move steps that another playbook could use into a recipe, in a pull request of their own, and link it.
9. Remove the playbook from `not-refreshed.json`.
10. Run `python3 -I scripts/check_playbook_templates.py` from the repository root.

## Change a template

Any change to a template, even one word, raises the number on its `Template:` line by one. Every refreshed playbook then fails the check until it follows the new version, so refresh them in the same pull request. Collect small changes and make them together.

## The model line in role files

Role files have no `model` key in their front matter: Claude Code reads that key as a model name (an alias, a full name or `inherit`), so a sentence there is an invalid value. The line "Model: the lead names the model when it starts this agent." sits in the body under the role's first heading, and the devil's advocate's line adds that it is at least as capable as the model that did the work it challenges. Agent templates v4 made this change. The meaning is the same as in v3, so a playbook that follows it takes a patch version.

## Playbooks not refreshed yet

`not-refreshed.json` lists the playbooks written before the templates. The check reports their gaps but does not fail them. Names can only be removed. A new playbook follows the templates from its first day.

## What the check does not prove

It reads structure: headings, fixed text, versions, links and empty fields. It cannot tell whether the text is true, useful or safe. A reviewer still reads it.
