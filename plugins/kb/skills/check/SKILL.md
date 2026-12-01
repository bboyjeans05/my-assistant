---
name: check
description: Audit a KB vault for conflicts, stale assumptions, unsourced claims, broken links and index drift. Use when the user runs /kb:check or, inside a KB vault, asks to check, clean up or review the health of the KB.
---

# KB check

Read `conventions.md` in the plugin root (two directories above this skill's base directory) and the vault's `CLAUDE.md` first.

Scan all of `kb/` and report. Fix only the mechanical issues; anything that changes meaning goes to the user.

## Checks

1. **Index drift**: pages missing from `kb/index.md`, index entries with no page, summaries that no longer match the page's `summary:`. Fix these directly.
2. **Broken links**: `[[...]]` that resolve to no file in `kb/` or `sources/`. Fix obvious typos directly; list the rest.
3. **Malformed claims**: labeled claims not on their own list line, or not in the exact shape of the conventions, so the dashboard sync would miss them. Fix the shape directly without changing meaning.
4. **Unsourced claims**: labeled claims without `(src: ...)`, or citing a source file that does not exist.
5. **Conflicts**: claims on the same subject across pages that disagree and are not yet marked `needs-verification`.
6. **Stale assumptions**: `assumption` claims whose newest source is older than 14 days.
7. **Open questions**: entries in `kb/open-questions.md` that a later source now answers. Propose resolving them.
8. **Missing pages**: terms, systems or people mentioned on 3 or more pages that have no page of their own and are not in `glossary.md`.
9. **Orphans**: pages no other page links to.

## Report

In the vault's language, grouped by check, most important first (conflicts, unsourced claims, stale assumptions). For each item give the page, the claim, and a suggested action. End with what was fixed automatically, and commit those fixes as the conventions describe. Ask before applying any suggested action that changes a claim.
