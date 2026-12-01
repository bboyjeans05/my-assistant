---
name: init
description: Create a new KB vault in the current folder - folder layout, index, glossary, open questions, vault CLAUDE.md, .gitignore and git repository. Use when the user runs /kb:init or asks to set up a new knowledge base vault.
---

# Init

Read `conventions.md` in the plugin root (two directories above this skill's base directory) first.

If the current folder already has `kb/index.md`, it is already a vault: say so and stop. If the folder is a clone of an existing vault repo, there is nothing to do.

Ask the user, in one message, for the vault language (default Vietnamese) and whether to push automatically after each commit (default no). Then create:

1. Folders: `inbox/`, `sources/notes/`, `sources/meetings/`, `sources/confluence/`, `sources/files/`, `kb/systems/`, `kb/domain/`, `kb/people/`, `kb/decisions/`, `kb/topics/`.

2. `CLAUDE.md`:
   ```markdown
   # KB vault

   This folder is a knowledge base vault managed by the `kb` plugin. The plugin's `conventions.md` defines the layout, file formats, certainty labels and rules.

   - A message that states information is captured with `kb:note`.
   - A question about the work is answered with `kb:ask`.
   - `/kb:ingest` processes the inbox; `/kb:check` audits the KB.

   ## Vault settings

   - Language: <language>
   - Confluence pages: read in Chrome (claude-in-chrome), describing each diagram in words
   - Meeting transcripts: Claude Meetings MCP, or pasted by the user
   - Auto push after commit: <yes|no>
   ```

3. `kb/index.md`:
   ```markdown
   # KB index

   One line per page: `- [[page-name]] - summary`.

   ## Systems

   ## Domain

   ## People

   ## Decisions

   ## Topics

   ## Reference
   - [[glossary]] - <"Internal terms" in the vault language>
   - [[open-questions]] - <"Open questions and unresolved conflicts" in the vault language>
   ```

4. `kb/glossary.md` and `kb/open-questions.md`, each with `type: topic`, a one-line `summary`, `updated:` today, a title, and one line showing the entry format from the conventions.

5. `.gitignore`:
   ```
   private/
   inbox/*
   !inbox/*.md
   sources/files/*
   !sources/files/*.md
   .obsidian/workspace*.json
   __pycache__/
   ```

6. `git init`, then commit everything as `init: new vault`.

Reply with the folder tree and the next step: capture with `/kb:note`, process with `/kb:ingest`, ask with `/kb:ask`.
