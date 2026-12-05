---
name: cerebro-holiday-mode
description: Runs in place of daily-prep/lunch-check/session-review whenever cerebro-holiday-check reports HOLIDAY_TODAY = true. Replaces the normal pipeline with a single urgent-only comms scan, notifying [USER] via Slack DM only if something truly urgent is found. Silent otherwise — no vault writes, no routine Slack pings.
version: 1.0.0
tags: [cerebro, holiday, urgent, slack]
---

# Cerebro Holiday Mode

> **Microsoft 365 approval timeout → Composio:** if any Microsoft 365 MCP call (mail, drafts, calendar, Teams, SharePoint, OneDrive) times out waiting for approval, or the MCP fails, redo it with the Composio CLI. An explicit denial is never routed around, and anything that reaches other people still needs [USER]'s approval in chat first. Details: `Claude System/References/outlook-mcp.md` → "Approval timeout → Composio".

Invoked in place of the normal Phase 1/2 pipeline whenever `cerebro-holiday-check` reports `HOLIDAY_TODAY = true` or `PUBLIC_HOLIDAY_TODAY = true`, from any of daily-prep, lunch-check, or session-review (local or cloud). The point while [USER] is away: total silence except for things that genuinely can't wait.

## Duplicate-run guard

Before scanning, check whether Holiday Mode already ran today — the morning cloud routine, lunch-check cloud routine, and session-review cloud routine all fire on the same holiday day and would each try to scan independently otherwise. Search recent Slack DM history to [USER] (`channel_id: "YOUR_SLACK_USER_ID"`) for a message starting `🏖️ Holiday Mode DATE` sent today. If found, skip the scan entirely — report `Holiday Mode: already ran today, skipped` and stop.

## Urgent-only scan

Spawn one `cerebro-comms` agent (`model: sonnet`, since deciding what is truly urgent is judgement and a miss goes unseen while [USER] is away) scoped to **only** these checks:

1. **Inbox** — flagged High importance, or from [Manager] or a P&T Leadership Team member, or subject/body containing: `urgent`, `asap`, `emergency`, `action required today`, `incident`, `outage`.
2. **Teams** — DMs flagged urgent/important, same keyword bar.
3. **Slack** — a DM to [USER], a message from [Manager], or a channel message matching the same keywords.

Explicitly exclude: routine FYIs, meeting invites, anything that can sit until return, Claude Inbox processing, Stuff.md, Watchlist, Granola/Pocket scans. None of the normal daily-prep/lunch-check machinery runs here.

The bar is: *"would [USER] want to be interrupted on holiday for this specifically?"* Default to no.

## Notify — only if something qualifies

- **Nothing urgent found:** stop here. No Slack message, no vault write. A quiet holiday day should stay quiet.
- **Something urgent found:** send exactly one Slack DM to [USER]:
  ```
  mcp__claude_ai_Slack__slack_send_message
    channel_id: "YOUR_SLACK_USER_ID"
  ```
  Message:
  ```
  🏖️ Holiday Mode DATE — N urgent item(s) while you're out:
  - [item 1 — one line, source + why it's urgent]
  - [item 2]
  ```

## Vault

Do not write to `Daily/DATE.md` (the only permitted write is the one-line skip-log append in `cerebro-holiday-check` step 7, cloud routines only), do not run [Manager] Agenda Scan, Monday/Friday extras, archiving, wins, or update the daily-prep/lunch-check last-run trackers — there's no working day to log.

**Exception — session-review's caller:** when `cerebro-session-review` (local or cloud) is the one invoking Holiday Mode, it must still write today's date to `Claude System/Skills/cerebro-session-review/last-run.md` after this skill returns, so `cerebro-daily-prep`'s "missed session review" recovery check doesn't misfire on the return day. See that skill's own Phase 0 for the exact step — Holiday Mode itself doesn't touch that file.

Any urgent item(s) flagged here are re-surfaced automatically in the return day's "While You Were Out" digest (see `cerebro-daily-prep/SKILL.md`, Return Day section) — this DM is for immediate awareness, not the permanent record.

## Cloud-variant note

When invoked from a `-cloud` skill, this replaces that skill's own Phase 4 standard summary DM entirely — do not also send the routine "Morning Prep DATE: ..." / "Lunch Check DATE: ..." / "Session Review DATE: ..." message. Holiday days get either one urgent DM or total silence, never both a routine ping and an urgent one.

## Return value to caller

Report back: `Holiday Mode: [N urgent items sent via Slack / clear, no action]`.
