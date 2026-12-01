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

1. Folders: `inbox/`, `sources/notes/`, `sources/meetings/`, `sources/confluence/`, `sources/files/`, and under `kb/`: `context/`, `domain/`, `systems/`, `people/`, `processes/`, `decisions/`, `issues/`, `briefs/`.

2. `CLAUDE.md`:
   ```markdown
   # KB vault

   This folder is a knowledge base vault managed by the `kb` plugin. The plugin's `conventions.md` defines the layout, file formats and rules.

   - A message that states information is captured with `kb-note`.
   - A question about the work is answered with `kb-ask`.
   - `/kb-ingest` processes the inbox, `/kb-brief` writes today's suggestions, `/kb-check` audits the KB, `/kb-dashboard` opens the dashboard, `/kb-clean` wipes the KB.

   ## Vault settings

   - KB name: <name>
   - Language: <language>
   - Confluence pages: read in Chrome (claude-in-chrome), describing each diagram in words
   - Meeting transcripts: pasted by the user (Claude Meetings cannot be read from Claude Code)
   ```

3. `kb/index.md`, with the aspect names translated into the vault language:
   ```markdown
   # KB index

   ## Context

   ## Domain

   ## Systems

   ## People

   ## Processes

   ## Decisions

   ## Issues

   ## Reference
   - [[glossary]] - <"Internal terms" in the vault language>
   - [[actions]] - <"To-do list" in the vault language>
   ```

4. `kb/glossary.md` and `kb/actions.md`, each with `type: reference`, a one-line `summary`, `updated:` today and a title, and nothing else.

## 3. Report

Reply with the KB name and the next steps, in a few lines: capture anything with `/kb-note` or by just typing it, process with `/kb-ingest`, ask with `/kb-ask`, start the day with `/kb-brief` and `/kb-dashboard`.
