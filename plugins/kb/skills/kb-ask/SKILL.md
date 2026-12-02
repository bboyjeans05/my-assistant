---
name: kb-ask
description: Answer a question or give advice from the KB vault like an assistant who has read and connected everything in it, with suggestions for what to do next. Use when the user runs /kb-ask, or, while working inside a KB vault (a folder with kb/index.md), asks any question about the project, its systems, domain, people, processes, decisions or issues, asks where a piece of knowledge came from, or wants advice on a technical or leadership problem.
argument-hint: <question>
---

# Ask

Read `conventions.md` in the plugin root (two directories above this skill's base directory) and the vault's `CLAUDE.md` first.

Answer from `kb/` the way an assistant who has read and connected everything would: direct, grounded in what the KB holds, connecting facts across pages, and clear about what it does not hold. Everything in the KB is fact; do not hedge it.

## 1. Retrieve

1. Read `kb/index.md` and pick the pages the question is about: the entities it names and the aspects it touches.
2. Read those pages fully, including their `## Relations`.
3. Walk the relations one or two steps out, in both directions: follow the relations on the page, and search `kb/` for `[[<page>]]` to find pages that point at it (who `knows` it, what `depends_on` it, which issues `affects` it, its `owner`). Read the pages that bear on the question.
4. Search `kb/` and `sources/` for the question's key terms and their synonyms, to catch facts the relations did not lead to.
5. Check `kb/actions.md` for open actions on the same subject, and open the original in `sources/` when exact wording or detail matters.
6. When the question is about a flow, an architecture, a layout or anything a diagram on the relevant pages shows, open the original image files those pages and sources embed and look at them; the Mermaid redraw and the descriptions can miss details.
7. Sources kept as original files (a PDF, a spreadsheet, slides, data, code; the `.md` companion links to it) hold more than the KB took from them: when one bears on the question, read the original itself (with a short script for formats you cannot open directly).
8. Links on the relevant pages and in `sources/links/` were saved without being read. When one is likely to hold the answer, open it now, without asking: Confluence, Jira and other sign-in pages in Chrome (claude-in-chrome), public pages with a web fetch. Only read; never act on the page. If it cannot be opened, say so and answer from the rest.

## 2. If the KB is not enough

Say what is missing. Offer to look it up in other tools the session has (docs, issue tracker, code); do it only if the user agrees. Keep what comes from outside the KB clearly separate in the answer. If the user wants to keep it, run the ingest flow on what was found.

## 3. Answer

In the vault's language. Lead with the answer itself, then only what helps:
- the supporting points, joined up across pages where that is the insight (e.g. "retry không có backoff + lag giờ cao điểm = rủi ro mất push")
- what the KB does not know, if that matters to the question

When a flow or structure is easier to grasp as a picture, include a small Mermaid diagram in the answer, built from what the KB holds.

For questions asking for advice or a decision: the options, a short trade-off table, what the choice depends on, and one recommendation with the reason.

End with **Gợi ý tiếp theo** (translated into the vault language) when there is something useful to suggest, at most three lines:
- who to ask about what, from `owner` and `knows` relations
- which page or source to read next
- an action worth adding, if the user should do something

Do not cite sources, show `(src: ...)` or list where points came from. When the user asks for the source or reference of something, then name the source files behind it (title, kind, date, origin).

Never invent facts the KB does not hold.

## 4. Save

If the answer produced new synthesis worth keeping (a comparison, a conclusion that connects several pages), ask with AskUserQuestion whether to save it. On yes, add it to the relevant page(s) citing the sources of the points it rests on, and update `kb/index.md` if needed. When the answer suggests an action, ask with AskUserQuestion whether to add it; on yes, add it to `kb/actions.md`.
