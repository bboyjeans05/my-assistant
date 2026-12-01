---
name: kb-dashboard
description: Open the local dashboard for the KB vault in the browser - today's brief, actions, the project map, knowledge, the relation graph, pages and sources. Use when the user runs /kb-dashboard or, inside a KB vault, asks to open, show or view the dashboard.
---

# Dashboard

The dashboard is a small local web server bundled with the plugin (`dashboard/server.py` in the plugin root, two directories above this skill's base directory). It reads the vault on every page load, so it always shows the files as they are; nothing is synced or uploaded. It needs Python 3.9 or later and nothing else.

1. If the current folder has no `kb/index.md`, it is not a vault: say so and stop.
2. Find a port, starting at 8765: request `http://127.0.0.1:<port>/api/ping` (e.g. `curl -s`). No answer means the port is free. An answer whose `vault` is this folder means the dashboard is already running: skip to step 4. An answer for another vault means the port is taken: try the next port.
3. Start the server in the background so it keeps running (Bash with `run_in_background`), using `python`, `python3` or `py`, whichever exists:
   ```
   python "<plugin root>/dashboard/server.py" --vault "<this folder>" --port <port> --open
   ```
   On Windows give both paths in Windows form. `--open` opens the browser.
4. Reply with one line in the vault's language: the URL, and that the page reloads its data when the window gets focus. If the server stops (for example when this Claude Code session ends), `/kb-dashboard` starts it again.
