---
name: kb-clean
description: Wipe the whole knowledge base of a KB vault (inbox, sources and kb pages) and reset it to the empty state of a new vault, keeping the vault settings. Use only when the user runs /kb-clean or explicitly asks to delete or reset the entire KB and start over.
disable-model-invocation: true
---

# Clean

Read `conventions.md` in the plugin root (two directories above this skill's base directory) and the vault's `CLAUDE.md` first. If the current folder has no `kb/index.md`, it is not a vault: say so and stop.

## 1. Show what will be deleted and confirm

Count and show the user:
- pages in `kb/` (excluding `index.md`, `glossary.md`, `actions.md` and briefs), the facts in them, the actions and the briefs
- files in `sources/`
- files in `inbox/`

Say plainly that the vault has no history and the deletion cannot be undone. Ask the user to type the KB name (from the vault settings) to confirm. Proceed only if the reply is exactly that name; anything else cancels.

## 2. Wipe

Delete every file under `inbox/`, `sources/` and `kb/`, keeping the folder layout from the conventions. Recreate the `kb/` folders, `kb/index.md`, `kb/glossary.md` and `kb/actions.md` exactly as the init skill (`../init/SKILL.md`, step 2, items 1, 3 and 4) describes, in the vault's language, with `updated:` today.

Leave `CLAUDE.md`, `private/` and anything else outside `inbox/`, `sources/` and `kb/` untouched.

## 3. Report

Reply briefly in the vault's language: what was removed (counts).
