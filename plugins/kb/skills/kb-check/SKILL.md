---
name: kb-check
description: Audit a KB vault for contradictions, duplicates, misfiled pages, broken relations, unsourced facts and index drift. Use when the user runs /kb-check or, inside a KB vault, asks to check, clean up or review the health of the KB.
---

# KB check

Read `conventions.md` in the plugin root (two directories above this skill's base directory) and the vault's `CLAUDE.md` first.

First run `python "<plugin root>/scripts/kb.py" validate` in the vault folder: it finds the mechanical problems of checks 1, 3, 4 and 5 (index, links, relation names, image embeds, line shapes, sources). Fix what it reports, then scan all of `kb/` for the rest and report. Fix only the mechanical issues; anything that changes meaning goes to the user.

## Checks

1. **Index drift**: pages missing from `kb/index.md` or under the wrong aspect heading, index entries with no page, summaries that no longer match the page's `summary:`. Fix these directly.
2. **Misfiled pages**: a page whose `type` does not match its folder or its content (a process written up as a system, an issue inside a decision page). Propose the move.
3. **Broken links and relations**: `[[...]]` or relation targets that resolve to no file in `kb/` or `sources/`, image embeds whose file does not exist, and relation names outside the conventions. Fix obvious typos directly; list the rest.
4. **Malformed lines**: facts, relations or actions not in the exact shape of the conventions, so the dashboard would miss them. Fix the shape directly without changing meaning.
5. **Unsourced facts**: facts without `(src: ...)`, or citing a source file that does not exist.
6. **Contradictions**: facts on different pages that disagree. Propose keeping the one from the newer source.
7. **Duplicates**: the same fact repeated across pages, or pages covering the same entity. Propose merging.
8. **Missing relations**: systems and processes without an `owner`; people without any `knows` or `owner`; issues without `affects`. List them as gaps, do not invent relations.
9. **Stale actions**: open actions the KB shows are already done, or past their due date. Propose ticking or keeping them.
10. **Missing pages**: entities mentioned on 3 or more pages that have no page of their own and are not in `glossary.md`.

## Report

In the vault's language, grouped by check, most important first (contradictions, misfiled pages, unsourced facts). For each item give the page, the problem, and a suggested action. End with what was fixed automatically. Then ask with AskUserQuestion (multi-select) which of the suggested actions that change a fact to apply, and apply only those.
