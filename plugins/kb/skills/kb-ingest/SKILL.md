---
name: kb-ingest
description: Process sources into the KB vault - everything waiting in inbox/, or one given source (note text, meeting transcript, Confluence page, file). Use when the user runs /kb-ingest, or inside a KB vault asks to process the inbox or the day's notes ("xử lý inbox", "chế biến note", "đẩy vào KB"), gives a Confluence URL or file path to learn from, or says "nạp trang này", "lưu vào KB", "ingest".
argument-hint: "[empty = process inbox | note text | meeting \"<title or date>\" | Confluence URL | file path]"
---

# Ingest

Before writing anything, read `conventions.md` in the plugin root (two directories above this skill's base directory) and the vault's `CLAUDE.md`. If the current folder has no `kb/index.md`, stop and suggest `/kb-init`.

Follow the Fidelity section of the conventions throughout: sources are verbatim copies, facts keep the source's meaning exactly, nothing is dropped silently.

With no argument, run the inbox flow (section 0). With an argument, skip to section 1 for that one source.

## 0. Inbox flow

Captures are raw: fragments with no context, half sentences, pronouns ("anh ấy", "cái đó"), reminders, pasted chunks, long files that cover many topics. The job is to turn them into knowledge.

1. List everything in `inbox/`. Read the dated note files and every dropped file (PDFs and images included).
2. Turn them into sources:
   - all `## HH:MM` blocks from note files become one source per day, `sources/notes/YYYY-MM-DD-notes.md` (add `-HHMM` of the processing time if that name exists), each block copied verbatim with its time
   - each dropped file becomes its own source in `sources/files/`; a text file gets the source frontmatter on top of its unchanged content, any other file is moved as is and gets a `.md` companion with the frontmatter and the extracted text
3. Make sense of the fragments before extracting:
   - read fragments in time order; a fragment often continues or refers to the one before it
   - resolve names, pronouns and abbreviations from neighboring fragments and from `kb/` (`people/`, `systems/`, `glossary.md`); when more than one reading is possible, do not guess: put it in the questions of step 4
   - group fragments by subject; several fragments about one system or meeting are extracted together
   - a reminder or question to self ("hỏi lại Bình về X", "check xem Y") becomes an action; a fragment saying something was done ("đã hỏi Bình rồi") ticks the matching action
   - a long file covering many topics is worked through section by section
4. Collect only what cannot be understood (see section 4) for one round of questions; do not ask fragment by fragment.
5. Run sections 2 to 4 below on the whole batch.
6. Before emptying `inbox/`, read back every source file written in step 2 and compare it with the inbox content it came from: every block and every line present, word for word. Fix any difference; if it cannot be fixed, leave the inbox as it is and tell the user.
7. Empty `inbox/` only after that check passes and the merge is done.

## 1. Identify the source and save the original

| Input | Kind | How to get the content |
|---|---|---|
| Plain text | `note` | The text itself. Date = today. |
| A pasted transcript, or `meeting ...` | `meeting` | A pasted transcript is used as is. For `meeting ...`, try the meetings tool the session has (e.g. Claude Meetings `list_meetings`, `get_meeting_transcript`); if none can read it, ask the user to paste the transcript. Ask for the date and attendees if they are not in it. |
| Confluence URL | `confluence` | As the vault settings say. Default: open it in Chrome (claude-in-chrome), read the page text, and take a screenshot of each diagram to describe it in words under a `## Diagrams` heading. Screenshots are only for reading; do not save them. |
| Local file path | `file` | Read the file. Date = the date in the file if any, else the file's modified date. |
| An image the user pasted | `file` | Copy the image file from the path shown with it into `sources/files/` with a shell command (see Images in the conventions). |

Write the original verbatim to `sources/<kind>s/YYYY-MM-DD-slug.md` with the frontmatter from the conventions, then read it back and check it matches the content word for word. For a re-ingest of the same Confluence page or file, write a new source file dated today; the old one stays as history.

## 2. Extract

Sort everything in the source onto the project map (see Project map in the conventions). For each item, decide its aspect and the page it belongs to:
- **Context**: goals, customers, key numbers, history, constraints
- **Domain**: business concepts and flows
- **Systems**: services, repos, data stores, infrastructure, integrations
- **People**: who someone is, what they do, own, know or decide
- **Processes**: how work gets done (dev, review, release, on-call, meetings)
- **Decisions**: what was decided, why, by whom, when
- **Issues**: risks, tech debt, bottlenecks, incidents, problems; each issue gets `status` and `severity`

Also pull out:
- **relations** between pages (`owner`, `depends_on`, `part_of`, `affects`, `knows`, `related`), e.g. "An lo phần deploy" gives `owner: [[an]]` on the deploy process page and `knows: [[release-process]]` on An's page
- **actions** for the user: reminders, questions to ask someone, tasks given to the user in a meeting, with a due date when one is said; and actions the source says are done
- **new terms** for the glossary

Every statement in the source either becomes part of a fact, relation, action or term, or goes on the "not placed" list for the report (small talk included). A fact restates what the source says and nothing else: same numbers, names, dates and qualifiers, and who said it when the source says; a plan, opinion or proposal stays a plan, opinion or proposal ("Minh đề xuất ...", "dự kiến ...").

## 3. Merge into kb/

1. Read `kb/index.md` and find the pages each extracted item belongs to. One source usually touches several pages across several aspects.
2. For each page, read it fully, then:
   - add new facts with `(src: [[source-file-name]])`, one fact per list line in the exact shape of the conventions
   - add the new source to existing facts it repeats instead of duplicating them
   - replace a fact the new information contradicts, citing the new source, and note the change for the report
   - add or update lines in the `## Relations` section; add the inverse side on the other page where it says something useful (an `owner` on a system page usually means a `knows` on the person page)
   - for issues, update `status` and `severity` when the source changes them
   - for each image the user pasted that explains something on this page, add it as the Diagrams on KB pages section of the conventions describes: a Mermaid redraw when the kind fits, the original image embedded below it, and the facts it carries as fact lines; replace an older diagram of the same thing rather than stacking both. Diagrams known only from a description in words (e.g. from Confluence) may still get a Mermaid redraw, without an image.
   - update `updated:` and, if the scope changed, `summary:`
3. Create a page when an entity or topic will be asked about again: every person who matters, every system, process, decision and issue. Small details go into an existing page or `glossary.md`.
4. Update `kb/actions.md`: add new actions, tick the ones the source says are done (with `done:`), and do not add duplicates of open actions.
5. Update `kb/index.md` for every page created or whose summary changed, under its aspect heading.

## 4. Ask only what cannot be understood, then report

The user's notes are facts: take them as written and do not ask to confirm them. Most ingests need no questions.

Ask only when a statement cannot be understood or placed without the user: a name, pronoun or abbreviation that fits more than one person or thing, or a fragment whose meaning is unclear. Do not ask to fill gaps: a vague date stays as the source says it ("tháng 9/2026"), a consequence or value the source does not state is simply not written, and a newer fact replacing an older one is listed in the report, not asked about.

When something does need asking, ask before the report with AskUserQuestion: one call, up to four questions, each with the likely answers as options, the one you would pick first, e.g. "\"cậu ấy\" trong note 14:05 là ai?" with options "Minh", "Bình". Apply the answers to the pages before reporting.

Then report only the result, in the vault's language, with no questions. Do not restate, summarize or explain what the notes say; the user wrote them. Only:
- pages created and pages updated, as page links grouped by aspect, no description of their content
- facts replaced by newer information, old and new, one short line each
- actions added and actions done, as counts with the action lines
- not placed in the KB: each statement left out, quoted briefly

Leave out any part that is empty.
