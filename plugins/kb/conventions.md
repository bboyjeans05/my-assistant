# KB conventions

Shared rules for every `kb` skill. A vault is any local folder with `kb/index.md`; its `CLAUDE.md` holds the vault settings (KB name, language, how to read Confluence) that take precedence over the defaults here. Vaults are plain folders: no git, nothing is committed or pushed. `/kb-dashboard` shows a vault in a local web page that reads the files directly.

A vault is built for onboarding onto a project: knowledge gathered from meetings, documents, people and the user's own discoveries is organized into a fixed project map, linked by named relations, and turned into daily suggestions.

## Layout

```
CLAUDE.md           vault settings
inbox/              unprocessed captures; emptied by ingest
  YYYY-MM-DD.md     notes captured through note, one "## HH:MM" block each
  <any file>        files the user drops in directly (md, txt, pdf, images...)
sources/            originals, never edited after ingest
  notes/            hand notes
  meetings/         meeting transcripts
  confluence/       Confluence pages (text + description of diagrams)
  files/            documents and files: Markdown, or the original file kept as is next to a .md companion
  links/            links the user gave, saved without opening them
kb/                 synthesized knowledge
  index.md          catalog: one line per page under its aspect, kept in sync on every write
  context/          the project map, one folder per aspect (see Project map)
  domain/
  systems/
  people/
  processes/
  decisions/
  issues/
  <other>/          extra aspects the vault added (see Project map)
  glossary.md       internal terms
  actions.md        the user's to-do list
  briefs/           daily briefs, YYYY-MM-DD.md
private/            the user's own notes; never read by skills unless asked, never shown on the dashboard
.kb/                tool state: restore points and sources not yet merged; never edited by hand
```

## Tools

`scripts/kb.py` in the plugin root does the steps that must be exact, so they never depend on retyping. Run it in the vault folder with `python`, `python3` or `py`, whichever exists:

| Command | Does |
|---|---|
| `init --name <n> --lang vi\|en` | create the vault layout |
| `snapshot --label <why>` | save a restore point of `inbox/`, `sources/` and `kb/` (the last 10 are kept) |
| `undo [--dry-run]` | go back to the latest restore point, keeping notes captured since |
| `capture [--file <path>]` | put the inbox (or one file) into `sources/` as Source files below describes, verify, empty the inbox, add to the pending list |
| `link --url <url> [--note <text>]` | save a link as a source without opening it |
| `pending` | sources captured but not yet merged into `kb/` |
| `review` | every `kb/` line citing each pending source, for the `kb-verifier` agent that checks them against the sources |
| `validate` | check every rule below that a script can check: index, links, relations, sources, line shapes, actions |
| `done` | `validate`, then clear the pending list |
| `stats` | coverage of the project map |
| `reset` | save a restore point, then wipe `inbox/`, `sources/` and `kb/` back to an empty vault |

A session opened in a vault starts with a short status line (inbox items, overdue actions, missing brief) from the plugin's hook.

## Project map

Every KB page belongs to exactly one aspect. The aspect sets the page's `type` and folder.

| Aspect | type | folder | Holds |
|---|---|---|---|
| Context | `context` | `context/` | goals, customers, key numbers, history, constraints of the project |
| Domain | `domain` | `domain/` | business concepts and business flows |
| Systems | `system` | `systems/` | services, repos, data stores, infrastructure, integrations |
| People | `person` | `people/` | who does what, who knows what, who decides what |
| Processes | `process` | `processes/` | how work is done: dev, review, release, on-call, rituals |
| Decisions | `decision` | `decisions/` | what was decided, why, and when |
| Issues | `issue` | `issues/` | risks, tech debt, bottlenecks, incidents, open problems |

`glossary.md` and `actions.md` have `type: reference`; briefs have `type: brief`.

### Extra aspects

The seven aspects are the default map, not a limit. When ingest meets knowledge that fits none of them and that will grow into several pages (for example environments and access, vendors and partners, customers, metrics and dashboards, tools), it adds an aspect:

1. A folder `kb/<folder>/`, kebab-case and plural (`environments`, `vendors`).
2. A line under `## Extra aspects` in the vault `CLAUDE.md`: `- <folder>: <label in the vault language> - <what it holds>`, e.g. `- environments: Môi trường - dev, staging, production và cách truy cập`. Add the heading if the file has none.
3. A heading with the label in `kb/index.md`, after the seven.

Pages in it have `type: <folder>`. Prefer an existing aspect whenever the knowledge fits one reasonably (a vendor's API is a system; an outage is an issue); never add an aspect for a single page.

## Source files

Named `YYYY-MM-DD-short-slug.md`, unique across all of `sources/` (add `-HHMM` when needed). Frontmatter:

```yaml
---
kind: note | meeting | confluence | file | link
title: Arch review - retry and DLQ
date: 2026-12-01
origin: <URL, file path, or meeting id>
ingested: 2026-12-01
---
```

`date` is when the content was produced, `ingested` when it entered the vault. Never edit a source's body after ingest; corrections go into `kb/`.

A source is stored as Markdown only when that loses nothing; otherwise the original file is kept so it can be read in full when a question needs it:

| Input | Stored as |
|---|---|
| A note, a pasted transcript, a `.md` or `.txt` file | Markdown: the content verbatim under the frontmatter |
| An `.html` or `.docx` document with only text, lists, tables and links | Markdown converted by `kb.py capture` (never by retyping) |
| Anything else: PDF, image, spreadsheet, slides, CSV, JSON, code, a document with images | the original file, byte for byte, next to a `.md` companion of the same name |
| A link | `sources/links/`: the URL and what the user said about it; the page is not opened |

A companion holds the frontmatter, a link to the original (an embed for an image) and a short summary of what the original covers, so the index, the dashboard and search find it. The summary is a pointer, not a copy: the original stays the source, and facts taken from it cite the companion.

### Images

Image files are kept only when the user gives them: an image pasted into the conversation or dropped into `inbox/`. Diagrams seen on Confluence pages or elsewhere are described in words, not saved.

### Links

A link the user gives (on its own or inside a note) is kept as written and not opened while ingesting. On KB pages it goes where it belongs as a fact line, `- [<what it is>](<url>) (src: [[...]])`, with what the user said about it. `/kb-ask` opens it when a question needs what it holds: Confluence, Jira and other sign-in pages in Chrome (claude-in-chrome), public pages with a web fetch.

## KB pages

File names are kebab-case and unique across all of `kb/` and `sources/`, so `[[name]]` links resolve (Obsidian compatible). Frontmatter:

```yaml
---
type: context | domain | system | person | process | decision | issue | <extra aspect folder>
summary: One line that says what this page covers; copied into index.md
updated: 2026-12-01
status: open | resolved          # issue pages only
severity: high | medium | low    # issue pages only
---
```

Body, in this order:

1. A short prose overview where useful, and the page's diagrams (see Diagrams on KB pages).
2. Facts, each on its own list line with its source at the end:
   ```markdown
   - Retries 3 times with no backoff. (src: [[2026-11-25-retry-policy]])
   - Promotion pushes are about 80% of peak load. (src: [[2026-11-26-1on1-an]])
   ```
3. A `## Relations` section, one relation per line, naming other KB pages:
   ```markdown
   ## Relations
   - owner: [[an]]
   - depends_on: [[kafka]], [[cms-db]]
   - part_of: [[checkout-flow]]
   ```

Relations, always written from the page that holds them:

| Relation | Meaning |
|---|---|
| `owner` | the person responsible for this |
| `depends_on` | this needs that to work |
| `part_of` | this is a piece of that |
| `affects` | this (usually an issue or decision) has an impact on that |
| `knows` | on a person page: this person knows that well and can be asked about it |
| `related` | linked in some other way worth following |

Keep these exact shapes and keep parentheses out of the `(src: ...)` part: the dashboard parses them. Also link pages with `[[page-name]]` inside facts and prose wherever they are mentioned.

`kb/index.md` lists every page as `- [[page-name]] - summary` under its aspect heading.

## Diagrams on KB pages

When a source has a diagram (a kept image, or one described in words) that explains something a page is about (a flow, an architecture, a sequence, a state machine, a data model), the page gets:

1. The diagram redrawn as Mermaid, showing only what the original shows, under a heading such as `## Sơ đồ` (in the vault language):
   ````markdown
   ```mermaid
   sequenceDiagram
     App->>checkout-api: create order
     checkout-api->>Kafka: payment.requested
   ```
   ````
2. Below it, when the image was kept, the original embedded with a path relative to the page, and its source:
   ```markdown
   ![Checkout sequence](../../sources/files/2026-12-01-checkout-sequence.png) (src: [[2026-12-01-checkout-sequence]])
   ```

Redraw only diagram kinds Mermaid expresses well (flowchart, sequence, state, class, ER); for anything else (screenshots, mockups, charts, freehand sketches) embed the image alone. The facts a diagram carries are also written as normal fact lines, so they can be found like any other fact.

## Actions

`kb/actions.md` is the user's to-do list, one item per line:

```markdown
- [ ] Ask An for the DLQ numbers of the last 30 days (src: [[2026-12-01-notes]], page: [[notification-worker]], due: 2026-12-05)
- [x] Read the release runbook (src: [[2026-11-28-notes]], page: [[release-process]], done: 2026-12-02)
```

`page` and `due` are optional. The user can also tick an action on the dashboard, which writes the same `[x]` and `done:` into the line. An action comes only from the user's own words (a reminder, a question to ask someone, a task given to the user in a meeting); never invent actions. When a later source says an action is done, tick it and add `done:` with that date.

## Briefs

`kb/briefs/YYYY-MM-DD.md`, written by `/kb-brief`, frontmatter `type: brief` and `date`. It is a snapshot for that day and is never edited later.

## Fidelity

The user's words are never changed in meaning. This holds everywhere content is written:

- **Copies** (inbox captures, source files): verbatim, or the original file kept byte for byte. Same words, numbers, names, order, line breaks, typos and language. No fixing, rewording, summarizing, translating, merging or dropping, not even small talk.
- **Facts** in `kb/`: may be reworded only so they read on their own (a pronoun replaced by the name it refers to, a fragment made a sentence). They keep every number, name, date and qualifier ("có thể", "tạm thời", "khoảng", "chưa duyệt") and who said it when the source says. Never add anything the source does not say; never turn an opinion, plan or proposal into a settled fact. When a reference cannot be resolved with certainty, keep the original wording and ask.
- **Nothing is dropped silently.** Whatever ingest does not place in `kb/` is listed in its report.

## Rules

- Everything the user feeds in is fact. Do not label, grade or hedge claims beyond what the source itself says.
- Every fact in `kb/` cites at least one file in `sources/`, so its origin can be shown when the user asks. No source, no fact.
- When new information contradicts an existing fact, the newer source wins: replace the fact, cite the new source, and list the change in the reply so the user can object.
- Keep `kb/index.md` in sync on every create, rename or delete of a page.
- Write KB pages and replies in the vault's language; keep technical terms, identifiers, names and relation names in their original form.
- Do not send vault content to external services beyond reading the sources the user points to.
- Replies talk about the knowledge, not the plugin's machinery. Do not mention parsers, servers, ports, MCP servers, file formats, the plugin README or setup steps unless the user asks about them or something failed and the user has to act.
- Questions to the user go through the AskUserQuestion tool: each question stands on its own, two to four options with the recommended one first, up to four questions per call (more calls when there are more). Questions with an open answer (a name, a date) still offer the likely answers as options; the user can type another. The one exception is the typed confirmation of `/kb-clean`.
- Do not use the em dash character anywhere; use `-`.
