# kb plugin

Claude Code plugin that turns a folder of Markdown into a personal knowledge base: capture anything during the day, let Claude process it into topic pages with sources and certainty labels, then ask questions against it.

## Install

```
/plugin marketplace add <git URL of this repo, or a local path to it>
/plugin install kb@personal-kb
```

Update after pulling new versions: `/plugin marketplace update personal-kb`.

## Use

| Command | What it does |
|---|---|
| `/kb:init` | Create a new vault in the current folder |
| `/kb:note <anything>` | Capture into `inbox/` instantly (plain statements in a vault are captured too) |
| `/kb:ingest` | Process the inbox into `kb/`; or `/kb:ingest <URL, file, meeting "...">` for one source |
| `/kb:ask <question>` | Answer from the KB with sources and certainty (plain questions in a vault work too) |
| `/kb:check` | Audit the KB: conflicts, stale assumptions, broken links, index drift |

Rules shared by all skills are in `plugins/kb/conventions.md`.
