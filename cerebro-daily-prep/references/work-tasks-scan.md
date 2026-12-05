# Daily Prep — Work Tasks scan: dates and recurrence

Loaded from `SKILL.md` by the Vault Agent at step 2c (Work Tasks scan). Text moved verbatim from SKILL.md (1 Dec 2026).

   **Dates (added 2026-11-13, [USER]):** every active task without `due` or `recurrence` carries `review_by: YYYY-MM-DD`. Mark the reminder line ` ⚠️ review due` when TODAY is on or after `review_by` (or `due`), or when the file is untouched for 21+ days (`git log -1 --format=%ad --date=short -- <file>`). On Fridays, list those tasks for [USER] to keep (new `review_by`), close (`status: done`) or reclassify (`status: reference`, which never surfaces). A new task gets `review_by` two weeks out unless it has a real `due`.

   **Recurring tasks (`recurrence:` field):** tasks with a `recurrence:` field resurface on a cadence (patterns: `monthly-first-monday`, `quarterly-first-monday`). Check if TODAY matches the pattern; if yes and `status: done`, flip to `active` and surface as a reminder. If no, follow normal active/done handling. Mid-cycle completion leaves `status: done` — next trigger reactivates it.

   **`biweekly-monday` pattern (date-tracked, not calendar-fixed):** used when a fixed weekday-of-month pattern doesn't fit an "every ~2 weeks" cadence. These tasks also carry a `last_checked:` field. On a Monday, if `last_checked` is ≥13 days ago (or missing), the task is due: run its check, then update `last_checked:` to today regardless of outcome. Currently only `Work/Tasks/Check Granola Local Access Alternatives.md` uses this pattern — see Monday Extras.
