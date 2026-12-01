---
name: ask
description: Answer a question from the KB vault, citing sources and showing how certain each point is. Use when the user runs /kb:ask, or, while working inside a KB vault (a folder with kb/index.md), asks any question about the team, systems, domain, people or decisions, or wants advice on a technical or leadership problem.
argument-hint: <question>
---

# Ask

Read `conventions.md` in the plugin root (two directories above this skill's base directory) and the vault's `CLAUDE.md` first.

Answer from `kb/` the way a careful assistant who has read everything would: grounded, cited, and honest about what is not known.

## 1. Retrieve

1. Read `kb/index.md` and pick the pages relevant to the question.
2. Read those pages fully. Follow `[[links]]` to related pages when they bear on the question. Usually 3 to 6 pages are enough.
3. Search `kb/` and `sources/` for the question's key terms and their synonyms, to catch points spread across pages the index did not suggest.
4. Open the original in `sources/` when a key point is an `assumption`, when sources disagree, or when exact wording matters.
5. Check `kb/open-questions.md` for anything already known to be unresolved on this topic.

## 2. If the KB is not enough

Say what is missing. Offer to look it up in other tools the session has (docs, issue tracker, code); do it only if the user agrees. Keep what comes from outside the KB clearly separate in the answer. If the user wants to keep it, run the ingest flow on what was found.

## 3. Answer

In the vault's language, in this shape (translate the headings; drop sections that are empty):

- **Answer**: the direct answer first, then the supporting points. Each point ends with its label and source, e.g. `[confirmed] (src: [[2026-11-27-incident-sync]])`.
- **Not certain**: points that rest on assumptions, and what would confirm them.
- **Missing from the KB**: what is not known, and who or where could answer it (use `people/` pages to suggest the right person).
- **Related**: decisions, risks or pages the user should know about even though they did not ask.

For questions asking for advice or a decision, replace the first section with:
- **Options**: the viable options, grounded in what the KB says about the systems and people involved
- **Trade-offs**: a short table comparing the options
- **Blind spots**: assumptions the recommendation depends on
- **Questions to raise**: what to ask stakeholders, and whom
- **Recommendation**: one recommendation and why

Never present an assumption as fact. Never invent a source.

## 4. Save

If the answer produced new synthesis worth keeping (a comparison, a conclusion that connects several pages), offer to save it. On yes, add it to the relevant page(s) with the same labels and sources as the points it rests on, update `kb/index.md` if needed, and commit as the conventions describe.
