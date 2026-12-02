---
name: kb-init
description: Turn the current folder into a KB vault - ask for the KB name, create the project map layout, index, glossary, actions and the vault CLAUDE.md. Use when the user runs /kb-init or asks to set up a new knowledge base in a folder.
---

# Init

Read `conventions.md` in the plugin root (two directories above this skill's base directory) first.

If the current folder already has `kb/index.md`, it is already a vault: show its KB name from `CLAUDE.md` and stop. If the folder has other content, list what is there and ask before creating the vault next to it.

## 1. Ask

In one AskUserQuestion call, ask for:
- **KB name**: lowercase letters, digits and hyphens (e.g. `shophelp-onboarding`). It names this KB on the dashboard. Offer one or two names derived from the folder name as options.
- **Language** for pages and replies: Vietnamese (recommended) or English as options.

Validate the name against `^[a-z0-9][a-z0-9-]{1,62}$` and ask again if it fails.

## 2. Create

Run, in this folder, with `python`, `python3` or `py`, whichever exists:

```
python "<plugin root>/scripts/kb.py" init --name <name> --lang vi|en
```

It creates the folder layout, the vault `CLAUDE.md` with the settings, `kb/index.md` with the aspect headings, `kb/glossary.md` and `kb/actions.md`.

## 3. Report

Reply with the KB name and the next steps, in a few lines: capture anything with `/kb-note` or by just typing it, process with `/kb-ingest`, ask with `/kb-ask`, start the day with `/kb-brief` and `/kb-dashboard`.
