# Methodology details

Read this when you need the specifics of parsing signals and reconciling hours.

## Calendar → meeting hours
- Page through the calendar one week at a time. With the browser, the accessibility tree
  exposes event buttons whose labels include start/end times (e.g. "… 12:30 to 12:45 …").
  Parse those for durations.
- Assign each meeting to one initiative. Recurring standups, leadership meetings, 1:1s,
  status-report prep and team coaching go to a single "Leadership, Reporting & Coordination"
  bucket unless the user wants them split.
- Exclude personal/breaks (lunch, medical, social, travel). Treat Off/Vacation/Holiday as
  leave: those days reduce the week's target (half-day) or drop to zero (full day).
- Meeting hours are *exclusive* — a person can't be in two meetings at once — so they are
  held fixed during reconciliation.

## Chat / project tracker → focus signal
- Search the user's own messages per week and per topic to gauge which initiatives dominate.
  Counts and themes are enough; you're weighting, not measuring.
- Pull weekly status/project pages to enumerate initiatives and what shipped, and to catch
  work that generates little chatter.

## Claude Code logs → measured engaged time
- Logs live under `~/.claude/projects/<encoded-project-path>/*.jsonl`. This path is
  protected; have the user copy the project folder to a readable location and grant access.
- Each `.jsonl` line is an event with a `timestamp`. For each top-level session file (ignore
  `subagents/` — their time overlaps the parent), sort timestamps and sum the gaps between
  consecutive events, **capping each gap at ~20 minutes**. That approximates engaged time
  (long gaps = the person stepped away; the cap prevents idle time inflating the total).
- Bucket each capped gap into the ISO week of the earlier timestamp, so multi-day sessions
  split across weeks correctly. Restrict to the review period.
- Classify each session to an initiative by keyword frequency in its text. Treat the result
  as a **floor** for that initiative's focus hours — you only see the project folders that
  were shared.

## Cowork session history
- Use it to see genuine interactive work. Recurring scheduled jobs (daily refreshes,
  monitors) are automation: count their one-time build effort, not every run.

## Concurrency reconciliation
Measured tool time and focus estimates overlap with meetings and each other (an agent runs
while the person is in a meeting). So:
1. Compute each week's meeting total (fixed).
2. `room = weekly_target - meeting_total`.
3. Scale that week's focus column by `room / sum(focus_that_week)` so meetings + scaled
   focus = target.

This keeps the relative shares the signals revealed while making weekly totals realistic.
Pick targets sensibly: normal full week ≈ 40-45h; reduce for leave/half-days; raise only for
genuine crunch/weekend weeks. The bundled `build_timesheet.py` does this when
`scale_focus_to_target` is true (the default).

## Weekly auto-refresh prompt (template)
A scheduled task starts fresh each run, so its prompt must be self-contained. Include:
- the trailing window (e.g. last 8 ISO weeks),
- which sources to pull and how (calendar via browser/connector; chat search; tracker; Cowork
  history; Claude Code logs if a readable copy exists),
- the initiative line list,
- the reconciliation rule and per-week targets guidance,
- the build + recalc commands and the output path,
- a short closing summary of the split and any week-over-week shift.
Remind the user that scheduled tasks run while the app is open.
