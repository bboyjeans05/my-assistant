---
name: kb-ingest
description: Process sources into the KB vault - everything waiting in inbox/, or one given source (note text, meeting transcript, link, file). Use when the user runs /kb-ingest, or inside a KB vault asks to process the inbox or the day's notes ("xử lý inbox", "chế biến note", "đẩy vào KB"), gives a Confluence URL or file path to learn from, or says "nạp trang này", "lưu vào KB", "ingest".
argument-hint: "[empty = process inbox | note text | meeting \"<title or date>\" | link | file path]"
---

# Ingest

Before writing anything, read `conventions.md` in the plugin root (two directories above this skill's base directory) and the vault's `CLAUDE.md`. If the current folder has no `kb/index.md`, stop and suggest `/kb-init`.

`kb.py` below means `python "<plugin root>/scripts/kb.py"`, run in the vault folder (see Tools in the conventions).

Follow the Fidelity section of the conventions throughout: sources are verbatim copies, facts keep the source's meaning exactly, nothing is dropped silently.

## 0. Save a restore point

Run `kb.py snapshot --label "ingest <what>"` first, so `/kb-undo` can bring the vault back if this ingest goes wrong.

## 1. Save the originals

**No argument (the inbox):** run `kb.py capture`. It stores every inbox item in `sources/` as the Source files section of the conventions describes (Markdown when nothing is lost, else the original file kept as is), checks it, empties the inbox and adds the new sources to the pending list. Never copy inbox content by hand.

**One source given as an argument:**

| Input | How to save it |
|---|---|
| A local file path | `kb.py capture --file "<path>"` (copied byte for byte, the original stays where it is) |
| Plain text | Write it verbatim to `sources/notes/YYYY-MM-DD-slug.md` with the source frontmatter. |
| A pasted transcript, or `meeting ...` | A pasted transcript is written verbatim to `sources/meetings/`. For `meeting ...`, try the meetings tool the session has (e.g. Claude Meetings `list_meetings`, `get_meeting_transcript`); if none can read it, ask the user to paste the transcript. Ask for the date and attendees only if they are not in it. |
| A link (Confluence, Jira, any URL) | `kb.py link --url "<url>" --note "<what the user said with it, verbatim>"`. Do not open it. Only when the user explicitly asks to read the page into the KB ("nạp nội dung trang này"): open it as the vault settings say (default: Chrome), write its text to `sources/confluence/` (or `files/`) with each diagram described in words under `## Diagrams`, without saving screenshots. |
| An image the user pasted | `kb.py capture --file "<the path shown with the image>"` |

A source you wrote yourself: read it back and check it matches word for word. For a re-ingest of the same Confluence page or file, save a new source dated today; the old one stays as history.

Then run `kb.py pending`: these are the sources to process now (it also lists sources left over from an earlier ingest that did not finish; process them too).
- A captured file gets its date from the file and its name as title. When its content says better, correct the frontmatter only, never the body: `title`, `date` (when the content was produced, e.g. the meeting day) and `kind` (`meeting` for a transcript, `confluence` for an exported Confluence page).
- An item with `needs` is an original kept as is: open it (read the PDF, look at the image, read the spreadsheet or data with a short script if needed), and under the link in its `.md` companion write a few lines on what it covers. Do not copy its content into the companion; extract facts from the original itself in the steps below, citing the companion.

## 2. Make sense of the notes

Hand notes are raw: fragments with no context, half sentences, pronouns ("anh ấy", "cái đó"), reminders, pasted chunks, long files that cover many topics.

- read fragments in time order; a fragment often continues or refers to the one before it
- resolve names, pronouns and abbreviations from neighboring fragments and from `kb/` (`people/`, `systems/`, `glossary.md`)
- group fragments by subject; several fragments about one system or meeting are extracted together
- a reminder or question to self ("hỏi lại Bình về X", "check xem Y") becomes an action; a fragment saying something was done ("đã hỏi Bình rồi") ticks the matching action
- a pasted image belongs with the note text that names its file
- a link in a note is not opened: it goes onto the page it is about as `- [<what it is>](<url>) (src: ...)`, with what the note says about it
- a long file covering many topics is worked through section by section

## 3. Extract

Sort everything in the sources onto the project map (see Project map in the conventions). For each item, decide its aspect and the page it belongs to:
- **Context**: goals, customers, key numbers, history, constraints
- **Domain**: business concepts and flows
- **Systems**: services, repos, data stores, infrastructure, integrations
- **People**: who someone is, what they do, own, know or decide
- **Processes**: how work gets done (dev, review, release, on-call, meetings)
- **Decisions**: what was decided, why, by whom, when
- **Issues**: risks, tech debt, bottlenecks, incidents, problems; each issue gets `status` and `severity`
- any extra aspect listed under `## Extra aspects` in the vault `CLAUDE.md`

When a group of knowledge fits none of these and will make several pages, add an aspect for it as Extra aspects in the conventions describes, and file it there.

Also pull out:
- **relations** between pages (`owner`, `depends_on`, `part_of`, `affects`, `knows`, `related`), e.g. "An lo phần deploy" gives `owner: [[an]]` on the deploy process page and `knows: [[release-process]]` on An's page
- **actions** for the user: reminders, questions to ask someone, tasks given to the user in a meeting, with a due date when one is said; and actions the source says are done
- **new terms** for the glossary

Every statement in the source either becomes part of a fact, relation, action or term, or goes on the "not placed" list for the report (small talk included). A fact restates what the source says and nothing else: same numbers, names, dates and qualifiers, and who said it when the source says; a plan, opinion or proposal stays a plan, opinion or proposal ("Minh đề xuất ...", "dự kiến ...").

## 4. Merge into kb/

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

## 5. Ask only what cannot be understood

The user's notes are facts: take them as written and do not ask to confirm them. Most ingests need no questions.

Ask only when a statement cannot be understood or placed without the user: a name, pronoun or abbreviation that fits more than one person or thing, or a fragment whose meaning is unclear. Do not ask to fill gaps: a vague date stays as the source says it ("tháng 9/2026"), a consequence or value the source does not state is simply not written, and a newer fact replacing an older one is listed in the report, not asked about.

When something does need asking, ask with AskUserQuestion: one call, up to four questions, each with the likely answers as options, the one you would pick first, e.g. "\"cậu ấy\" trong note 14:05 là ai?" with options "Minh", "Bình". Apply the answers to the pages.

## 6. Verify against the sources

Launch the `kb-verifier` agent of this plugin (Agent tool, subagent type `kb:kb-verifier`) with the vault folder and the plugin root in the prompt, and nothing about what you wrote or why. It checks every line citing this ingest's sources against them, and every statement in the sources for a place in the KB, and returns what is wrong and what is missing.

- **Sai / Wrong**: fix each line so it says exactly what the source says (restore the number, the qualifier, the attribution; turn it back into a plan or proposal; remove what was added; cite the right source).
- **Thiếu / Missing**: place each statement as section 4 does, or, if it does not belong in the KB (small talk, a pointer to another note), put it on the "not placed" list of the report.

Run the agent once more if you changed more than a few lines. If a finding is mistaken (the cited source does say it, word for word), keep the line.

## 7. Validate

Run `kb.py done`. It checks every page, link, relation, source and action against the conventions and, when all pass, clears the pending list. On errors, fix each one (without changing meaning) and run it again until it passes. Warnings are list lines without a source: give them one if they are facts.

## 8. Report

Report only the result, in the vault's language, with no questions. Do not restate, summarize or explain what the notes say; the user wrote them. Only:
- pages created and pages updated, as page links grouped by aspect, no description of their content
- aspects added to the project map, with what they hold
- facts replaced by newer information, old and new, one short line each
- actions added and actions done, as counts with the action lines
- not placed in the KB: each statement left out, quoted briefly
- the check against the sources: one line, how many lines were corrected and how many missing statements were added

Leave out any part that is empty.
