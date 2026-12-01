# KB conventions

Shared rules for every `kb` skill. A vault is a folder with `kb/index.md`; its own `CLAUDE.md` holds vault settings (language, how to read Confluence, auto push) that take precedence over the defaults here.

## Layout

```
inbox/              unprocessed captures; emptied by ingest
  YYYY-MM-DD.md     notes captured through note, one "## HH:MM" block each
  <any file>        files the user drops in directly (md, txt, pdf, images...)
sources/            originals, never edited after ingest
  notes/            hand notes
  meetings/         meeting transcripts
  confluence/       Confluence pages (text + description of diagrams)
  files/            any other file
kb/                 synthesized knowledge, one page per topic
  index.md          catalog: one line per page, kept in sync on every write
  open-questions.md needs-verification items and unresolved conflicts
  glossary.md       internal terms
  systems/          services, repos, infrastructure
  domain/           business concepts and flows
  people/           team members and stakeholders
  decisions/        architecture and process decisions
  topics/           anything that fits none of the above
private/            never committed; only when the user asks to keep something off git
```

## Source files

Named `YYYY-MM-DD-short-slug.md`, unique across all of `sources/` (add `-HHMM` when needed). Frontmatter:

```yaml
---
kind: note | meeting | confluence | file
title: Arch review - retry and DLQ
date: 2026-12-01          # when the content was produced, not when ingested
origin: <URL, file path, or meeting id>
ingested: 2026-12-01
---
```

The body is the original content, unchanged. A non-text file (PDF, image) is kept next to a `.md` companion of the same name that has the frontmatter and the extracted text. Never edit a source after ingest; corrections go into `kb/`.

## KB pages

File names are kebab-case and unique across all of `kb/` and `sources/`, so `[[name]]` links resolve (Obsidian compatible). Frontmatter:

```yaml
---
type: system | domain | person | decision | topic
summary: One line that says what this page covers; copied into index.md
updated: 2026-12-01
---
```

Body: short prose sections where useful, and every factual statement written as a labeled claim on its own list line, with its source at the end of the line:

```markdown
- [confirmed] Retries 3 times with no backoff. (src: [[2026-11-25-retry-policy]])
- [assumption] Promotion pushes are ~80% of peak load. (src: [[2026-11-26-1on1-an]], said by An, no data yet)
- [needs-verification] Nobody watches the DLQ. (src: [[2026-12-01-arch-review]])
```

Keep this exact shape: the dashboard sync parses it. Link related pages with `[[page-name]]` wherever they are mentioned.

`kb/index.md` lists every page as `- [[page-name]] - summary` under its type heading. `kb/open-questions.md` lists one item per line as `- <question> (src: [[source]], page: [[page]])`.

## Certainty labels

- `confirmed`: read in code, in an official doc or spec, agreed as a decision in a meeting, or stated by the user as fact.
- `assumption`: someone's statement, opinion or estimate without evidence, or an inference Claude made.
- `needs-verification`: an open question, a gap, or two sources that disagree.

When a newer confirmed source supports an assumption, upgrade it and add the new source. Never downgrade or remove a confirmed claim silently.

## Rules

- Every claim in `kb/` cites at least one file in `sources/`. No source, no claim.
- When new information contradicts an existing claim, do not overwrite it. Show both to the user and ask which holds; if the user does not decide, keep both, mark them `needs-verification`, and add an entry to `kb/open-questions.md`.
- Keep `kb/index.md` in sync on every create, rename or delete of a page.
- Write KB pages and replies in the vault's language; keep technical terms, identifiers and names in their original form.
- Do not send vault content to external services beyond reading the sources the user points to.
- Do not use the em dash character anywhere; use `-`.

## Committing

When the vault is a git repository, every skill that writes to `kb/` or `sources/` ends by committing exactly what it changed: `git add -A inbox sources kb` then `git commit -m "<skill>: <short summary>"` (for example `ingest: 2026-12-01 notes, 5 pages updated`). Push only when the vault settings say auto push is on. The `note` skill does not commit; captures are committed by the ingest that processes them.
