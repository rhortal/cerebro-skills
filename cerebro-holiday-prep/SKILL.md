---
name: cerebro-holiday-prep
description: Prepare [USER]'s calendar, colleagues, and inbox before he goes on holiday — find meeting conflicts in the leave window, draft reschedule/delegation notices, set the out-of-office auto-reply. Work machine (work-machine) only. Use whenever [USER] says he's going on holiday/leave and wants to get everything set up before he goes.
version: 1.0.0
tags: [cerebro, holiday, calendar, outlook, work]
---

# cerebro-holiday-prep

> **Microsoft 365 approval timeout → Composio:** if any Microsoft 365 MCP call (mail, drafts, calendar, Teams, SharePoint, OneDrive) times out waiting for approval, or the MCP fails, redo it with the Composio CLI. An explicit denial is never routed around, and anything that reaches other people still needs [USER]'s approval in chat first. Details: `Claude System/References/outlook-mcp.md` → "Approval timeout → Composio".

Outbound prep for a holiday, run once before [USER] leaves. This is the mirror image of [[cerebro-holiday-check]]/[[cerebro-holiday-mode]] (which govern how the *daily routines* behave once he's away) — this skill is about getting his calendar and colleagues squared away beforehand.

## When to use

[USER] says something like "I'm on holiday from X to Y", "make sure everything's set up before I go", "check my calendar for the time I'm away". Not auto-triggered — invoke explicitly.

## Inputs needed

Ask if not given:
- Holiday start date and last day (inclusive)
- Return-to-work date
- Whether any part of the window is a company-wide day off (doesn't change the workflow, just context)

## Workflow

### 1. Confirm today + tomorrow (or remaining work days before leave)

Spawn `cerebro-calendar` for the days [USER] is still in the office, so he has visibility on what's left before he goes. Not the focus of this skill, but cheap context to surface up front.

### 2. Scan the full holiday window for conflicts

Search [USER]'s own calendar (`mcp__claude_ai_Microsoft_365__outlook_calendar_search`, `afterDateTime`/`beforeDateTime` spanning the whole window, `order: "oldest"`, `limit: 25`, paginate with `offset` if `totalResultCount` exceeds one page) for every event. Filter out:
- All-day holiday/leave blocks (his own, e.g. "[USER] Holiday", "<leave code> - Annual Leave")
- Personal admin/self-blocks with no other attendees (Viva Insights "Focus time"/"Lunch", "Week Notes", "WFH? Tell <assistant>", "Review tasks…", etc.) — these are noise, not real meetings

For everything left, classify each event:
- **Organiser** (`isOrganizer: true`, real attendees) — meeting keeps running without him; needs a deputy/chair, not a reschedule
- **Attendee, high-stakes** (large groups, external/regional deals, exec reviews) — needs an explicit heads-up so it isn't silently missed
- **Attendee, 1:1 or small/casual** — simple reschedule note
- **All-staff/social** (distribution-list attendees, kitchen/office-wide) — usually skippable, flag rather than draft by default
- **External** (non-`@company.com` attendee, e.g. bookings-page meetings) — needs explicit reschedule via whatever channel they used to book (booking link, direct email)

Report the classified list back to [USER] before drafting anything — don't assume.

### 3. Clarify decisions with [USER]

For each organiser meeting: ask who deputises/chairs, or whether to cancel instead. For any meeting he attends without a driving role (e.g. an all-hands demo): ask whether he wants it left alone, delegated, or rescheduled — don't assume delegation is wanted just because he's away. Any replacement time you propose must sit inside [USER]'s working hours (09:30–13:30 and 14:30–17:30 Barcelona time; see CLAUDE.md).

### 4. Draft the notices

Hand off to [[cerebro-outlook-draft]] for every notice that needs sending — never send directly, always via Outlook Drafts for [USER] to review. Group multiple asks to the same recipient into one email rather than sending several. Verify names/emails against `Work/People/` and `Claude System/Name Spellings.md` first.

### 5. Check the far end of the window too

Don't stop at the first few days — search the *entire* window through to (and including) the last day. Conflicts near the end are easy to miss (see: Friday-of-the-week gap found on 2026-08-10 prep after the first pass only covered the first three days).

### 6. Set the out-of-office auto-reply

Use `mcp__claude_ai_Microsoft_365__outlook_set_vacation`:
- `status: "scheduled"`
- `startDateTime`/`endDateTime` in UTC — convert from Barcelona local midnight per [[feedback_calendar_scheduling_timezone]] (subtract 2h in summer/CEST, 1h in winter/CET)
- `externalAudience: "none"` by default — see [[feedback_ooo_message_format]] for why; only widen if [USER] explicitly asks for a given trip
- `internalReplyMessage` — use [USER]'s standard template from [[feedback_ooo_message_format]], substituting the actual dates. Do not invent new wording or add commitments to review missed messages.

### 7. Confirm the holiday-mode detection will fire

Check the shared leadership calendar (`calendarOwnerEmail: "leadership-calendar@company.com"`) has a matching leave entry covering the full window, per the [[cerebro-holiday-check]] procedure. If [USER]'s leave was booked through the normal annual-leave process this is usually already there (it syncs automatically) — just verify, don't create it manually unless it's genuinely missing. This is what makes daily-prep/lunch-check/session-review switch to holiday mode while he's away.

### 8. Final RSVP checklist

Once notices are sent (by [USER], this skill never sends), re-check the calendar for which invites still show as accepted/tentative vs. which have dropped off (declined) or been moved. Present a short table: what's resolved, what's still waiting on the other party, what still needs [USER]'s own action. Re-run this check on request as things get resolved — don't assume a notice being drafted means the RSVP is updated; [USER] updates those himself in Outlook.

## Explicitly out of scope

- Actually sending any email — always drafts, always [[cerebro-outlook-draft]]
- Declining/accepting calendar invites on [USER]'s behalf unless he explicitly asks for it in the moment
- Creating the leadership-calendar leave entry from scratch (that's the annual-leave booking system's job — flag if missing, don't fabricate it)
