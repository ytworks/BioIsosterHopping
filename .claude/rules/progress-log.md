# Progress log

Keep [PROGRESS.md](../../PROGRESS.md) in English. Update it when a plan starts,
finishes or is dropped, a significant decision or result changes, or a blocker
appears or clears. Skip routine edits.

Use these three headings in order. The file may contain up to 200 lines.
Blank lines and fenced examples count. Section limits exclude the heading itself.

- `## Product` — State the agreed goals and open decisions in up to 25 lines.
- `## Current Status` — Replace this snapshot as work progresses. In up to
  80 lines, record what works, what was verified, what remains untested and
  any blockers. Keep it consistent with the plans.
- `## Change Log` — Keep up to 10 entries, newest first. Start each with
  `### YYYY-MM-DD — short title`. Summarize what changed and why. Cite a PR
  or a repository path that will still make sense in the archive.

Preserve past entries. Add a new entry to correct an earlier one. When the log
outgrows its budget, keep the five newest entries and prepend the rest verbatim
and in order to `docs/progress/archive/change-log.md`. Create it on first use.
Shorten the snapshots if needed.

Run `python3 scripts/check_progress_size.py` to check the headings and limits.
Claude Code warns at session start. CI fails if the check fails.
