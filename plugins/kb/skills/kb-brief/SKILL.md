---
name: kb-brief
description: Write today's brief for a KB vault - top priorities, who to ask about what, what to read next, connections worth noticing, open actions. Use when the user runs /kb-brief or, inside a KB vault, asks what to do today, for today's suggestions or for a morning summary.
---

# Brief

Read `conventions.md` in the plugin root (two directories above this skill's base directory) and the vault's `CLAUDE.md` first. If the current folder has no `kb/index.md`, it is not a vault: say so and stop.

The brief turns what the KB holds into what the user should do today while onboarding onto the project. Every suggestion must come from something concrete in the KB; never pad it with generic advice.

## 1. Read

1. `kb/index.md`, and the coverage from `python "<plugin root>/scripts/kb.py" stats` (pages and facts per aspect, systems and processes with no owner, thin pages, open issues nobody owns or knows).
2. `kb/actions.md`: open actions, overdue or due soon first.
3. All `issues/` pages with `status: open`, and the pages they `affects`.
4. All `people/` pages and their `owner` and `knows` relations.
5. Pages and sources added or updated in the last 3 days.
6. The most recent earlier brief in `kb/briefs/`, so today's does not repeat it word for word.

## 2. Think

- **Gaps**: aspects with no or very few pages (e.g. nothing under Processes means the user does not know how release works); systems with no `owner`; issues nobody `knows`; important pages with few facts.
- **Who to ask**: match each gap or open issue to the person whose `owner` or `knows` relations are closest to it. If nobody fits, say whom the user should find out about.
- **Connections**: facts on different pages that together point to something the user should notice (a risk, a dependency, a contradiction between what two people said).
- **Priorities**: pick the three things that most move the onboarding forward today, from overdue actions, high severity issues, the biggest gaps and the strongest connections.

## 3. Write

Write `kb/briefs/YYYY-MM-DD.md` (today; overwrite if it exists), frontmatter `type: brief` and `date`, with these sections, headings in the vault language, each item one or two lines with `[[links]]` to the pages involved:

1. **Top 3 today**: numbered, each with why it matters
2. **Who to ask**: person, topic, the question to ask
3. **Read or explore next**: pages, sources or systems to look into
4. **Worth noticing**: connections, risks, contradictions
5. **Coverage**: the aspects still empty or thin and the most important pages with no owner, each with the one question or source that would fill it
6. **Open actions**: overdue and due soon from `kb/actions.md`, plus the count of other open ones

Skip a section that would be empty, except Top 3. Do not repeat the project map counts; the dashboard shows them next to the brief.

## 4. Reply

Reply with the Top 3 only, in a few lines, and say the full brief is on the dashboard (`/kb-dashboard`).
