---
name: note
description: Capture any piece of information into the vault inbox instantly, without processing it. Use when the user runs /kb:note, or, while working inside a KB vault (a folder with kb/index.md), sends a message that states information (a fact, an observation, something someone said, a reminder, a pasted chunk or a file) rather than asking a question or requesting work.
argument-hint: <anything: text, pasted content, or a file path>
---

# Note

Capture must be instant. Do not read `kb/`, do not interpret, do not ask questions, do not commit.

- Text or pasted content: append to `inbox/YYYY-MM-DD.md` (today) as a new block, verbatim:
  ```
  ## HH:MM
  <content exactly as given>
  ```
  Create the file if it does not exist.
- A file path: copy the file into `inbox/` unchanged.

Reply with one short line in the vault's language, e.g. `Đã ghi vào inbox (5 mục chờ xử lý hôm nay).` Mention `/kb:ingest` only when the inbox has 10 or more items.
