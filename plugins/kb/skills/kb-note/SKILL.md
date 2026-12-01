---
name: kb-note
description: Capture any piece of information into the vault inbox instantly, without processing it. Use when the user runs /kb-note, or, while working inside a KB vault (a folder with kb/index.md), sends a message that states information (a fact, an observation, something someone said, a reminder, a pasted chunk, a pasted image or a file) rather than asking a question or requesting work.
argument-hint: <anything: text, pasted content or image, or a file path>
---

# Note

Capture must be instant. Do not read `kb/`, do not interpret, do not ask questions. Copy the content verbatim, as the Fidelity section of the conventions (`../../conventions.md`) describes: nothing added, dropped, fixed or reworded.

- Text or pasted content: append to `inbox/YYYY-MM-DD.md` (today) as a new block, verbatim:
  ```
  ## HH:MM
  <content exactly as given>
  ```
  Create the file if it does not exist.
- A file path: copy the file into `inbox/` unchanged.
- A pasted image: copy the image file from the path shown with it (e.g. `[Image: source: C:\...\paste-123.png]`) into `inbox/` with a shell command, named `YYYY-MM-DD-HHMM-<n>.png`. If text came with the image, add it to today's note file as usual, with a line naming the image file, so ingest knows they belong together. If no file path is shown, ask the user to save the image into `inbox/`.

Reply with one short line in the vault's language that says only that it was captured, never restating or explaining the content, e.g. `Đã ghi vào inbox (5 mục chờ xử lý hôm nay).` Mention `/kb-ingest` only when the inbox has 10 or more items.
