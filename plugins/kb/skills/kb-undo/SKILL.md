---
name: kb-undo
description: Bring a KB vault back to how it was before the last ingest or clean. Use when the user runs /kb-undo or, inside a KB vault, says the last ingest went wrong and wants it reverted ("hoàn tác", "undo ingest vừa rồi", "khôi phục lại").
disable-model-invocation: true
---

# Undo

Read `conventions.md` in the plugin root (two directories above this skill's base directory) and the vault's `CLAUDE.md` first. If the current folder has no `kb/index.md`, it is not a vault: say so and stop.

`kb.py` means `python "<plugin root>/scripts/kb.py"`, run in the vault folder.

1. Run `kb.py undo --dry-run`. It shows the latest restore point (label and time), the KB pages that will go back to their earlier version, and the sources that will be removed.
2. Ask with AskUserQuestion whether to restore it, naming the label and time, and saying how many pages go back and that changes made to those pages since then (a brief, a saved answer, an action ticked on the dashboard) are reverted too. Options: restore (recommended), cancel.
3. On yes, run `kb.py undo`. Notes captured after the restore point are kept: they stay in the inbox.
4. Reply in one line in the vault's language: what was restored, and that the inbox now holds what that ingest had taken, ready for `/kb-ingest` again. Each run of `/kb-undo` goes one restore point further back.
