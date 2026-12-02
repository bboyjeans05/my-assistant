# kb plugin

Claude Code plugin for onboarding onto a project: capture what you pick up from meetings, documents, people and your own digging, let Claude organize it into a project map (context, domain, systems, people, processes, decisions, issues) linked by named relations, ask it for answers and suggestions, and start each day with a brief. Each KB is a plain local folder; `/kb-dashboard` shows it in a local web page that reads the files directly.

```
any local folder (KB "shophelp-onboarding")      /kb-dashboard -> http://127.0.0.1:8765
  inbox/ sources/ kb/                             Overview: today's brief, actions, project map, open issues, new sources
                                                  Knowledge: pages that expand to their facts and relations
                                                  Graph: relations between pages, with a preview panel
```

## Install

```
/plugin marketplace add <git URL of this repo, or a local path to it>
/plugin install kb@personal-kb
```

Update after pulling new versions: `/plugin marketplace update personal-kb`, then restart Claude Code.

The plugin needs Python 3.9 or later (standard library only) for its helper script and the dashboard.

## Use

Open Claude Code in any folder.

| Command | What it does |
|---|---|
| `/kb-init` | Make the current folder a KB: asks for the KB name and language, creates the layout |
| `/kb-note <anything>` | Capture into `inbox/` instantly (plain statements in a KB folder are captured too) |
| `/kb-ingest` | Process the inbox onto the project map, with relations and actions; or `/kb-ingest <file, link, pasted transcript>` for one source. Notes and Markdown are stored as Markdown, text-only HTML and Word documents are converted, anything else (PDF, images, spreadsheets, slides, data) is kept as the original file. Links are saved without opening them; `/kb-ask` reads them when a question needs them |
| `/kb-ask <question>` | Answer from the KB by following relations, with next-step suggestions; ask for the source when you want it (plain questions in a KB folder work too) |
| `/kb-brief` | Start the day: top 3, who to ask about what, what to read next, things worth noticing, open actions |
| `/kb-dashboard` | Open the local dashboard for this KB |
| `/kb-check` | Audit the KB: contradictions, duplicates, misfiled pages, broken relations, missing owners, stale actions |
| `/kb-undo` | Go back to how the KB was before the last ingest or clean (each run goes one step further back) |
| `/kb-clean` | Delete the whole KB (inbox, sources, pages) and start over; asks you to type the KB name |

Opening Claude Code in a KB folder shows a status line: unprocessed inbox items, overdue actions, whether today's brief exists. Actions can be ticked on the dashboard.

Rules shared by all skills are in `plugins/kb/conventions.md`; the exact steps (verbatim capture, validation, restore points) are in `plugins/kb/scripts/kb.py`.

## Test

`python tests/run_nimbus.py` builds a vault from the fake Nimbus Mart project in `tests/nimbus/`, runs `/kb-ingest` through `claude -p` with the installed plugin, and checks the result: nothing lost, the vault validates, newer facts replace older ones, actions are added and ticked. It takes several minutes and uses your Claude account.
