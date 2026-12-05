---
name: cerebro-holiday-check
description: Shared detection step — determines whether [USER] is on holiday today or returning today, by checking the Barcelona public-holiday reference list, [USER]'s own calendar, and the leadership calendar shared mailbox (colleague@company.com) via calendarOwnerEmail. Consulted by daily-prep, lunch-check, and session-review (local and cloud) at Phase 0, before their normal pipeline runs.
version: 1.1.0
tags: [cerebro, holiday, calendar, shared]
---

# Cerebro Holiday Check

> **Microsoft 365 approval timeout → Composio:** if any Microsoft 365 MCP call (mail, drafts, calendar, Teams, SharePoint, OneDrive) times out waiting for approval, or the MCP fails, redo it with the Composio CLI. An explicit denial is never routed around, and anything that reaches other people still needs [USER]'s approval in chat first. Details: `Claude System/References/outlook-mcp.md` → "Approval timeout → Composio".

Not directly invocable — a shared Phase 0 procedure other skills run inline before their own pipeline. Produces `PUBLIC_HOLIDAY_TODAY`, `HOLIDAY_TODAY`, `RETURNING_TODAY`, and the holiday window (`HOLIDAY_START` / `HOLIDAY_LAST_DAY`) for the caller to branch on.

## Procedure

Requires DATE and YESTERDAY already set (from the caller's own date detection).

0. **Public holiday check (added 2026-10-13).** Read `Claude System/References/public-holidays.md`. If DATE appears in its upcoming-holidays table with "Triggers skip = Yes", set `PUBLIC_HOLIDAY_TODAY = true` and `PUBLIC_HOLIDAY_NAME` to the holiday. No calendar call needed. The file is verified against the official BOE, DOGC and Ajuntament sources and refreshed monthly by the `cerebro-holiday-refresh` routine (`Claude System/Skills/cerebro-holiday-refresh/SKILL.md`); rows marked `No (provisional)` do not trigger a skip. Then still run steps 1 to 5, because a personal holiday can sit on the same day or extend around it (12 Oct 2026 was both).

1. Search the **leadership calendar** — a shared mailbox (`leadership-calendar@company.com`), not a named calendar folder in [USER]'s own mailbox — for holiday-type events near today:
   ```
   mcp__claude_ai_Microsoft_365__outlook_calendar_search
     calendarOwnerEmail: "colleague@company.com"
     query: "*"
     afterDateTime: "31 days ago"
     beforeDateTime: "tomorrow"
     order: "oldest"
     limit: 25
   ```
   > **Do not use `calendarName` for this** — verified 2026-07-14 that `calendarName: "Leadership Calendar"` (or any variant) returns nothing; the correct parameter is `calendarOwnerEmail`. If the call errors or the mailbox becomes inaccessible, fall back to searching [USER]'s own default calendar with the same query/filters, and note the fallback in output.

1b. **Also search [USER]'s own default calendar** for the same window, with the same leave keywords (`holiday`, `leave`, `OOO`, `out of office`, `vacation`, `PTO`, `AL`), keeping any all-day event he organises or is invited to. Added 2026-10-13: on 12 Oct 2026 the leadership-calendar search returned nothing in the routine runs while [USER]'s own calendar held an all-day "Holiday" event. Verified 2026-10-13 via Composio that this was a correct empty result, not a connector fault: the mailbox held no events between 26 Sep and 14 Oct, so the old 14-day window had nothing to find, and [USER]'s 12 Oct day off was only ever on his own calendar. ([USER]'s "Annual Leave" on 15–16 Oct is on the leadership mailbox.) An empty result from `outlook_calendar_search` arrives as "completed with no output", not as an error, so it cannot by itself prove the mailbox is unreachable. The window above was widened from 14 to 31 days so a long leave that started earlier is still caught. Treat a match here as authoritative. Merge it with any step 1 result.

   **Connector authentication check.** If `ToolSearch` cannot find `mcp__Microsoft-365__outlook_calendar_search` (only `authenticate` / `complete_authentication` tools exist for that server), the Microsoft 365 connector has lost authentication, which is different from an empty calendar. Observed 2026-10-13 at about 10:00 UTC, both in a local session and in a fresh cloud run. Do not report "clear" in that case: report `Holiday check: UNKNOWN (Microsoft 365 connector not authenticated)`, rely on the public-holiday list only, and send [USER] a Slack DM saying the connector needs re-authorising at claude.ai connector settings.

2. This calendar holds everyone's leave, not just [USER]'s — colleagues book their own leave and invite the shared mailbox (organizer is either the shared mailbox itself or the colleague, e.g. `"[SLT1] on AL"`, `"[SLT2] annual leave"`, `"[USER] Holiday"`). So there's no organizer/attendee filter to apply — just keep events whose subject or body:
   - mentions "[USER]" (case-insensitive), AND
   - matches a leave-type keyword (case-insensitive): `holiday`, `on leave`, `leave`, `annual leave`, `AL`, `OOO`, `out of office`, `vacation`, `PTO`.

3. For each matching event, read start/end date. **Graph all-day events use an exclusive end date** — the real last day off is `end date − 1 day`. Compute each event's `[start, last-day]` range.

4. Merge overlapping/adjacent ranges into a single holiday window if more than one matching event is found (e.g. back-to-back bookings). Set:
   - `HOLIDAY_START` = earliest start date in the merged window
   - `HOLIDAY_LAST_DAY` = latest last-day in the merged window

5. Compute the two flags:
   - `HOLIDAY_TODAY` = true if `HOLIDAY_START <= DATE <= HOLIDAY_LAST_DAY`
   - `RETURNING_TODAY` = true if `HOLIDAY_LAST_DAY == YESTERDAY` and `HOLIDAY_TODAY` is false

6. Report one line to the caller's output: `Holiday check: [public holiday PUBLIC_HOLIDAY_NAME / on holiday HOLIDAY_START–HOLIDAY_LAST_DAY / returning today from HOLIDAY_START–HOLIDAY_LAST_DAY / clear]`.

7. **Skip log (cloud routines only, when `PUBLIC_HOLIDAY_TODAY` or `HOLIDAY_TODAY` is true).** After Holiday Mode returns, append one line to `Claude System/Skills/cerebro-holiday-check/skip-log.md`: `DATE | DAY | routine | reason` (routine is `morning prep`, `lunch check` or `session review`; reason names the public holiday and/or personal holiday window). Skip the append if a line for the same DATE and routine already exists. Then `git add` only that file, commit as `cerebro-cloud: skip log DATE (routine)`, `git pull --rebase`, push. On a rebase conflict retry once, then leave it uncommitted. This is the only vault write permitted on a skipped day, and it replaces silent absence with a visible trace. Local runs do not write the log.

If neither flag is set, the caller proceeds with its own normal pipeline, unmodified.

## Contract for callers

- `PUBLIC_HOLIDAY_TODAY = true` or `HOLIDAY_TODAY = true` → do not run the normal pipeline. Route to `cerebro-holiday-mode` instead (see that skill).
- On a public holiday only (no personal leave), `RETURNING_TODAY` stays false and no "While You Were Out" digest is needed; the next working day's daily prep runs the catch-up rule instead (see `cerebro-daily-prep-cloud`).
- `RETURNING_TODAY = true` → run the normal pipeline in full, but include the "While You Were Out" digest (defined in `cerebro-daily-prep/SKILL.md`, Return Day section) if it isn't already present in today's daily note.
- Neither flag set → normal pipeline, no changes.
- Leave later in the week (or a Monday off) shifts the weekday-anchored jobs. If today is the week's first or last working day, offer or run the Monday-type or Friday-type jobs per `Claude System/Rules and Conventions.md` → Weekday-anchored routines when leave falls in the week. Never move `cerebro-open-surgery`.
