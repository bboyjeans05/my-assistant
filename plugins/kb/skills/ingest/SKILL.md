---
name: ingest
description: Process sources into the KB vault - everything waiting in inbox/, or one given source (note text, meeting transcript, Confluence page, file). Use when the user runs /kb:ingest, or inside a KB vault asks to process the inbox or the day's notes ("xử lý inbox", "chế biến note", "đẩy vào KB"), gives a Confluence URL or file path to learn from, or says "nạp trang này", "lưu vào KB", "ingest".
argument-hint: "[empty = process inbox | note text | meeting \"<title or date>\" | Confluence URL | file path]"
---

# Ingest

Before writing anything, read `conventions.md` in the plugin root (two directories above this skill's base directory) and the vault's `CLAUDE.md`. If the current folder has no `kb/index.md`, stop and suggest `/kb:init`.

With no argument, run the inbox flow (section 0). With an argument, skip to section 1 for that one source.

## 0. Inbox flow

Captures are raw: fragments with no context, half sentences, pronouns ("anh ấy", "cái đó"), reminders, pasted chunks, long files that cover many topics. The job is to turn them into knowledge.

1. List everything in `inbox/`. Read the dated note files and every dropped file (PDFs and images included).
2. Turn them into sources:
   - all `## HH:MM` blocks from note files become one source per day, `sources/notes/YYYY-MM-DD-notes.md` (add `-HHMM` of the processing time if that name exists), keeping each block with its time
   - each dropped file becomes its own source in `sources/files/`; a text file gets the source frontmatter on top of its unchanged content, any other file is moved as is and gets a `.md` companion with the frontmatter and the extracted text
3. Make sense of the fragments before extracting:
   - read fragments in time order; a fragment often continues or refers to the one before it
   - resolve names, pronouns and abbreviations from neighboring fragments and from `kb/` (`people/`, `systems/`, `glossary.md`)
   - group fragments by subject; several fragments about one system or meeting are extracted together
   - a reminder or question to self ("hỏi lại Bình về X", "check xem Y") becomes an entry in `kb/open-questions.md`
   - a long file covering many topics is worked through section by section
4. Collect everything that cannot be placed or resolved and ask the user once, as one numbered list, after the merge. Do not ask fragment by fragment.
5. Run sections 2 to 6 below on the whole batch. Conflicts and unresolved fragments go in the same single round of questions.
6. Empty `inbox/` only after the sources are written and the merge is done.

## 1. Identify the source and save the original

| Input | Kind | How to get the content |
|---|---|---|
| Plain text | `note` | The text itself. Date = today. |
| `meeting ...` or a pasted transcript | `meeting` | Claude Meetings MCP: `list_meetings` to find it, then `get_meeting` and `get_meeting_transcript`. A pasted transcript is used as is. Ask for the date and attendees if they are not in it. |
| Confluence URL | `confluence` | As the vault settings say. Default: open it in Chrome (claude-in-chrome), read the page text, and take a screenshot of each diagram to describe it in words under a `## Diagrams` heading. |
| Local file path | `file` | Read the file. Date = the date in the file if any, else the file's modified date. |

Write the original to `sources/<kind>s/YYYY-MM-DD-slug.md` with the frontmatter from the conventions. For a re-ingest of the same Confluence page or file, write a new source file dated today; the old one stays as history.

## 2. Extract

From the source, list:
- facts and claims, each with the label it deserves and, for spoken sources, who said it
- decisions made
- new terms
- people mentioned and what they own or care about
- open questions and gaps

Skip small talk and anything that will not matter later.

## 3. Merge into kb/

1. Read `kb/index.md` and find the pages each extracted item belongs to. One source usually touches several pages.
2. For each page, read it fully, then:
   - add new claims with `(src: [[source-file-name]])`, one claim per list line in the exact shape of the conventions
   - add the new source to claims it supports, upgrading the label if the new source is stronger
   - if a claim contradicts an existing one, do not write it yet; collect it for step 4
   - update `updated:` and, if the scope changed, `summary:`
3. Create a page only when a topic has enough substance to stand alone (a system, a person, a decision, a concept that will be asked about again). Otherwise add it to an existing page or to `glossary.md`.
4. Add every `needs-verification` item to `kb/open-questions.md`.
5. Update `kb/index.md` for every page created or whose summary changed.

## 4. Conflicts

For each contradiction, show the user the existing claim with its source and the new one with its source, and ask which holds. Apply the answer; if the user skips, keep both, mark both `needs-verification`, and add an entry to `kb/open-questions.md`.

## 5. Report

Reply briefly in the vault's language:
- source saved at
- pages created and pages updated, with one line per page on what changed
- new open questions
- conflicts and how they were resolved

Keep the report short so the user can scan it for anything mis-filed.

## 6. Commit

Commit as the conventions describe, with a message that names the sources and the number of pages touched.
