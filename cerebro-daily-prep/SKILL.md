---
name: cerebro-daily-prep
description: "Daily prep: analyzes calendar, identifies prep needs, decisions, context. Run night before or morning of."
version: 2.0.0
tags: [cerebro, daily, calendar, preparation, analysis, outlook]
---

# Cerebro Daily Prep

**Template gaps:** if a document this skill writes is missing a section it needs, add the section and log the gap (`Claude System/References/skill-boilerplate.md` → Template Gaps). Never change a shared template unprompted.

> **Microsoft 365 approval timeout → Composio:** if any Microsoft 365 MCP call (mail, drafts, calendar, Teams, SharePoint, OneDrive) times out waiting for approval, or the MCP fails, redo it with the Composio CLI. An explicit denial is never routed around, and anything that reaches other people still needs [USER]'s approval in chat first. Details: `Claude System/References/outlook-mcp.md` → "Approval timeout → Composio".

## Usage
```
/daily-prep [optional: YYYY-MM-DD]
```

---

## Architecture

**Two-phase pipeline:** Phase 1 runs 3 specialised agents in parallel. Phase 2 synthesises outputs.

```
Phase 0: Initialise (<5s)
    ↓
Phase 1: [Calendar Agent] [Comms Agent] [Vault Agent] ← parallel
    ↓
Phase 2: [Manager] Scan → Daily Note → Open Surgery (Mon/Fri) → Commit
```

---

## Phase 0: Initialise

**Git pull first — always, before anything else.** Races `cerebro-daily-prep-cloud` (07:00 Europe/Madrid Mon-Fri). See `Claude System/References/skill-boilerplate.md#git-pull-first` for why and the commands.

Set DATE (today, YYYY-MM-DD format) and YESTERDAY (date -v-1d "+%Y-%m-%d" on Mac).

### Holiday Check

Run the `cerebro-holiday-check` procedure now (see that skill file) to compute `HOLIDAY_TODAY` / `RETURNING_TODAY` / the holiday window.

- **`HOLIDAY_TODAY = true`** → do not proceed with the rest of Phase 0 or the pipeline below. Run `cerebro-holiday-mode` instead and stop there for this session.
- **`RETURNING_TODAY = true`** → continue with the normal pipeline below, but include the Return Day digest (see Phase 2, "Return Day: While You Were Out") in today's daily note.
- Neither flag → continue normally, no change.

### Idempotency Check — already ran today?

Check `Daily/DATE.md` for an existing `## 🎯 Daily Prep` heading (races `cerebro-daily-prep-cloud`, 07:00 Europe/Madrid Mon-Fri). See `Claude System/References/skill-boilerplate.md#idempotency-check--already-ran-today` for the general pattern.

Daily-prep-specific gap even when the cloud version already ran: Monday/Friday extras that need local review before an irreversible action (Slack posts) — e.g. the Product Digest review loop, Open Surgery — treat cloud-drafted content for these as a draft awaiting [USER]'s approval, not as done.

### Cloud Routine Health Check

Verify that today's cloud routines completed successfully:
```bash
git log --since="3 days ago" --format='%ad %s' --date=short | grep -E "cerebro-cloud: (daily prep|lunch check)" | head -4
```
If both routines appear in the last 10 commits with today's date (or yesterday's if running early morning), proceed normally. If either routine is missing or dated more than 2 days ago, flag for investigation — the cloud routine may have failed silently.

### Connection Health Check (work machine only, work-machine)

> **Microsoft 365 itself down?** If Outlook and the Composio fallback both fail, follow `Claude System/References/skill-boilerplate.md#degraded-mode-microsoft-365-down` (calendar from Granola, skip mail and Teams agents, record the window start).

Before spawning Phase 1 agents, run one lightweight live call per tool this pipeline actually depends on, so a broken connection is caught up front instead of causing a silent partial failure mid-agent. Lighter than the weekly full **Hot Cache Health Check** (all 11 rows, Monday Extras below) — this only covers the tools Phase 1 agents call every day:

Before running the checks, read `Claude System/Skills/cerebro-daily-prep/references/connection-health-check.md` (the call to make for each tool: Outlook/O365, SharePoint, Slack, Notion, Granola, Teams, Composio) and run every call it lists.

On success: bump that row's `Last verified` in `Claude System/Connections.md` to DATE.
On failure (after the SharePoint retry, if applicable): don't block the pipeline — add `- [ ] [Tool] connection failing — see Connections.md` to today's reminders, and tell the affected Phase 1 agent in its prompt to go straight to its Composio-CLI fallback rather than trying the MCP first.

### Session Review Recovery Check

After setting DATE and YESTERDAY, check whether the session review ran yesterday:

```bash
LAST_RUN=$(grep "last_run:" "Claude System/Skills/cerebro-session-review/last-run.md" | awk '{print $2}')
YESTERDAY=$(date -v-1d "+%Y-%m-%d")
echo "Last session review: $LAST_RUN | Yesterday: $YESTERDAY"
```

- If `LAST_RUN == YESTERDAY` → proceed normally (session review was run).
- If `LAST_RUN < YESTERDAY` (or file missing) → **run `/cerebro-session-review` for YESTERDAY before Phase 1**. Pass YESTERDAY as the target date. Announce: _"Session review was missed for [YESTERDAY] — running it now before daily prep."_ Complete the session review fully, then continue with daily prep Phase 1.
- Skip on Mondays if YESTERDAY was a Saturday or Sunday (no working session to review).

### Vault Maintenance Overdue Check

```bash
grep "last_run:" "Claude System/Skills/cerebro-vault-optimise/last-run.md"
```

If the date is more than 28 days ago (or the file is missing), add one checkbox to today's reminders: `- [ ] Vault maintenance overdue — run /cerebro-vault-optimise`. Do not run it automatically — it needs [USER]'s approval steps.

---

## Phase 1: Parallel Agents

Spawn all three agents in a single message. Each is independent — pass DATE, YESTERDAY, and machine in every prompt. Use `model: sonnet` for every agent: all three triage, extract action items, attribute wins or reason about dates, and their output is written into the daily note (Vault Agent overrides `cerebro-obsidian-cli`'s Haiku default for this reason). Revised 2026-10-22.

---

### Agent A — Calendar Agent (`subagent_type: cerebro-calendar`)

**Input:** DATE, YESTERDAY, machine
**Output:** meetings, 1:1 status, agenda gaps, conflicts

**Steps:**

1. **Calendar fetch** — use the **Anthropic Outlook MCP** (preferred on work-machine):
   ```
   mcp__claude_ai_Microsoft_365__outlook_calendar_search
     query: "*"
     afterDateTime: "DATE"        # e.g. "2026-05-26"
     beforeDateTime: "DATE"       # same day — MCP treats this as end-of-day
     order: "oldest"
     limit: 25
   ```
   > ⚠️ **MCP returns UTC — always convert.** See `Claude System/References/date-handling.md#mcp-calendar-times-are-utc--always-convert` for the conversion rule, required output format, and sanity check.

   If the MCP is unavailable, fall back to:
   ```bash
   node "Claude System/Skills/cerebro-calendar/calendar.js" --date DATE --format json
   ```
   > calendar.js already returns Europe/Madrid local time — use as-is, never re-convert.
   Skip: Focus Time blocks, "WFH? Tell <assistant>", "Review tasks for the day / week", Lunch (Viva Insights).

2. **1:1 Readiness** — see `Claude System/References/skill-boilerplate.md#1-1-identification-patterns` for pattern-matching and readiness-confirmation logic. Flag "ready" or "missing" in output.

3. **Agenda Watch (today only)** — for each collaborative meeting today with no real agenda (empty or Teams boilerplate only):
   - **Ways of Working** ([SLT4]'s meeting with [Manager], [SLT1], [SLT2], [SLT3]) → skip entirely. It runs from a standing running agenda, so an empty invite is normal; never flag it or suggest asking [SLT4] for an agenda ([USER], 10 Nov 2026).
   - Meeting has a known running-agenda tracker [USER] curates himself (e.g. [Manager]'s weekly 1:1 → `Work/1on1s/[Manager] - Running Agenda.md`) → flag "agenda: pull candidates from [tracker], ask [USER] which to include" — never "ask [organiser]", even if the calendar organiser field is the other person or their EA. [USER] owns the agenda for this meeting regardless of who technically organised the calendar invite.
   - [USER] is organiser (and no such tracker applies) → draft a 3–5 item suggested agenda
   - [USER] is attendee (and no such tracker applies) → flag "ask [organiser name] for agenda"
   Skip: Focus Time, solo entries, WFH/Review reminders, Lunch.

4. **[Manager] team notes** — if today has a "Share my notes from [Manager]'s 1:1" / "Send [Manager]'s notes to team" block, and no `Work/Communications/YYYY-MM-DD [Manager] Catch-up - Management Team Notes.md` exists for the latest [Manager] 1:1, add a reminder: "Run `/cerebro-manager-team-notes` before [block time]". Don't draft it unattended.

**Output (max 8 lines — omit blank lines):**
```
CALENDAR AGENT RESULTS:
- Meetings: [with times]
- 1:1 status: [person: ready/missing]
- Agenda gaps: [issue]
- Conflicts: [if any]
```

---

### Agent B — Comms Agent (`subagent_type: cerebro-comms`)

**Input:** DATE, YESTERDAY, machine
**Output:** inbox, Teams, Slack, Claude inbox tasks

**Steps:**

1. **Inbox review** (work machine only) — use the **Anthropic Outlook MCP** (preferred on work-machine):
   ```
   mcp__claude_ai_Microsoft_365__outlook_email_search
     afterDateTime: "YESTERDAY"
     order: "newest"
     limit: 10
   ```
   Categorise: needs reply / follow-up / can wait. If MCP unavailable, fall back to:
   ```bash
   node "Claude System/Skills/cerebro-lunch-check/inbox.js" --since YESTERDAY --format human
   ```
   **Sent Items check:** before reporting anything as unsent, "in Drafts" or awaiting [USER]'s send, search Sent Items (`outlook_email_search` with `folderName: "Sent Items"`, by subject or recipient, `afterDateTime` = the draft's creation date). If it is there, drop the reminder or mark it sent with the send time. (Added 2026-12-01: a draft sent on 30 Nov was reported as still in Drafts.)

2. **Claude Inbox** — run immediately after inbox using the **Anthropic Outlook MCP**:
   ```
   mcp__claude_ai_Microsoft_365__outlook_email_search
     mailboxOwnerEmail: "claude-inbox@company.com"
     afterDateTime: [lastProcessed from Claude System/Skills/cerebro-claude-inbox/.tracker.json]
     order: "oldest"
     limit: 20
   ```
   Execute any task instructions found. Update `.tracker.json` with `receivedDateTime` of last message + 1ms. Report what was done. Fallback: `node "Claude System/Skills/cerebro-claude-inbox/check.js"`

3. **Teams check** — use the **Anthropic Microsoft 365 MCP**:
   ```
   mcp__claude_ai_Microsoft_365__chat_message_search
     query: "*"
     afterDateTime: "YESTERDAY"
     limit: 25
   ```
   Filter out messages from [USER] himself. Surface only: DMs awaiting reply, group chats with decisions/requests. Fallback: `node "Claude System/Skills/cerebro-composio/teams.js" --since YESTERDAY --format human`

4. **Slack check** — run both searches in parallel:
   ```
   slack_search_public_and_private  query:"to:me after:YESTERDAY"  limit:10  response_format:concise  include_bots:false
   slack_search_public_and_private  query:"from:<@YOUR_SLACK_USER_ID> after:YESTERDAY"  limit:10  response_format:concise  include_bots:false
   ```
   If both return nothing actionable → Slack is clear. Only read starred channels if a search result references one.

   Starred channels: see `Claude System/References/slack-mcp.md` "Known channel IDs" (single source of truth).

   **Monday only — channel discovery:** Mondays only: read `Claude System/Skills/cerebro-daily-prep/references/monday.md` (Slack channel discovery) and follow it. Skip on other days.

5. **Slack Reading List scan** (after step 4, only if starred channels were read):
   While reading starred channels, flag any message where someone explicitly shares a link as "worth reading", "interesting read", "useful resource", or similar signal. Do not capture incidental link mentions, and do not scan channels solely for this purpose. Append candidates per `Claude System/References/skill-boilerplate.md#reading-list-append-format` (source tag: `Slack #channel, DATE`).

6. **Stuff.md processing:**
   Read `Stuff.md` at the vault root. For each item:
   - `[x]` marked → delete it
   - Actionable work item → flag for today's daily note reminders
   Report what was routed or removed. Skip silently if Stuff.md is empty.

Surface at most 3 inbox items. Stop there.

**Output (max 8 lines — omit blank):**
```
COMMS AGENT RESULTS:
- Inbox: [≤3 items]
- Claude inbox: [tasks / clear]
- Teams: [actions / clear]
- Slack: [signals / clear]
- Stuff.md: [routed / clear]
```

---

### Agent C — Vault Agent (`subagent_type: cerebro-obsidian-cli`)

**Input:** DATE, YESTERDAY
**Output:** @Cerebro actions, watchlist alerts, Granola items, [Manager] candidates, wins

**Steps:**

1. **@Cerebro scan:**
   ```bash
   grep -rn "@[Cc]erebro" . --include="*.md" \
     --exclude-dir=".git" --exclude-dir="Claude System"
   ```
   For each match: action it, then **delete the entire line** — never leave ✅ markers.

2. **Watchlist check** — read `Claude System/Watchlist.md`. For each active item: run its check.
   If found → flag 🔔, add to today's reminders, move to Resolved. If not found → skip silently.

2b. **Persistent reminders** — read `Claude System/Persistent Reminders.md`. Surface any unchecked `[ ]` items tagged `[work]` or `[all]` in today's daily note under `## 📌`. Skip items marked `[x]`, tagged `[home]`, or tagged `[auto]` (auto items are executed directly, not surfaced — see Friday Extras for the People CRM auto-update). If an item has a `Surface from: YYYY-MM-DD` date, skip it silently until DATE reaches that value — don't surface a reminder every single day for something months out.

2c. **Work Tasks scan** — standalone task notes in `Work/Tasks/*.md` are a second, separate source of open commitments (distinct from Persistent Reminders, which is for recurring/standing items). They were being missed entirely before 2026-07-06 because nothing scanned them. Fix:
   ```bash
   grep -l "^status: *active" "Work/Tasks/"*.md 2>/dev/null
   ```
   For each match (exclude `Tasks Index.md` — it's the index, not a task): read the file's `priority` field and its `## Next Action` section. Surface one line per active task under `## 📌` as a checkbox:
   ```
   - [ ] [[Task Name]] (priority) — [Next Action, one line]
   ```
   Skip a task only if it's already been checked off `[x]` in today's note (don't duplicate). Do not skip based on how long it's been active — that's the whole point of resurfacing it daily, same as Persistent Reminders, until [USER] marks `status: done` in the task file itself. If a task file has an empty or missing `status` field (ambiguous — neither `active` nor `done`), don't surface it, but flag it once under `### ✅ Pre-Day Checklist` or Processed as "needs status triage" so it doesn't fall through permanently uncounted either.

   **Dates, recurring tasks and the `biweekly-monday` pattern:** before surfacing the tasks, read `Claude System/Skills/cerebro-daily-prep/references/work-tasks-scan.md` (the `review_by` / ⚠️ review due rule, `recurrence:` patterns, `biweekly-monday`) and apply it to every active task.

3. **Granola scan:**

   **Non-Friday (scan yesterday only):**
   ```bash
   YESTERDAY=$(date -v-1d "+%Y-%m-%d")
   ls Work/Granola/ | grep "$YESTERDAY" | grep -v transcript
   ```

   **Friday (scan full week Mon–Thu):** Fridays only: read `Claude System/Skills/cerebro-daily-prep/references/friday.md` (Granola scan, full week) and follow it instead of the yesterday-only scan. Skip on other days.

   If none: skip. Read all files returned — never transcript files.

   **Name resolution (mandatory before wikilinking):** see `Claude System/References/skill-boilerplate.md#name-resolution-mandatory-before-wikilinking`.

   From each note extract:
   - **Action items** ([USER]-owned) → append to today's daily note reminders
   - **[Manager] agenda candidates** → collect for Phase 2 [Manager] scan
   - **Wins (first Friday of the month only)** → first Friday of the month only: read `Claude System/Skills/cerebro-daily-prep/references/friday.md` (Wins are monthly; Wins collection, Granola) and follow it. Skip on every other day, including other Fridays.

4. **Pocket scan (same date range as Granola above):**

   **Non-Friday (scan yesterday only):**
   ```bash
   ls Work/Pocket/Conversations/$YESTERDAY/ 2>/dev/null | while read title; do
     echo "Work/Pocket/Conversations/$YESTERDAY/$title"
   done
   ```

   **Friday (scan full week Mon–Thu):** Fridays only: read `Claude System/Skills/cerebro-daily-prep/references/friday.md` (Pocket scan, full week) and follow it instead of the yesterday-only scan. Skip on other days.

   If none: skip. For each recording folder found: read `summary.md` and `action-items.md` (skip `transcript.md`).

   Apply the same **name resolution** rule as the Granola scan above — check Name Spellings.md and existing People/1on1 notes before wikilinking; never invent a surname.

   From each extract the same outputs as Granola:
   - **Action items** ([USER]-owned) → append to today's daily note reminders
   - **[Manager] agenda candidates** → collect for Phase 2 [Manager] scan
   - **Wins (first Friday of the month only)** → first Friday of the month only: read `Claude System/Skills/cerebro-daily-prep/references/friday.md` (Wins are monthly; Wins collection, Pocket) and follow it. Skip on every other day, including other Fridays.

5. **Cross-check Granola/Pocket pairs** — see `Claude System/References/skill-boilerplate.md#granolapocket-cross-check-same-meeting-both-recorded`.

**Output (max 8 lines — omit blank):**
```
VAULT AGENT RESULTS:
- @Cerebro: [actions / none]
- Watchlist: [alerts / clear]
- Granola: [items / candidates / wins / none]
```

---

## Phase 2: Synthesise (Sequential)

Run these steps after all Phase 1 agents complete.

### Return Day: While You Were Out

**Only when `RETURNING_TODAY = true`** (from the Holiday Check above). Skip entirely otherwise. When it is true, read `Claude System/Skills/cerebro-daily-prep/references/return-day.md` (steps, format and line-cap extension) and follow it.

### Standing reminders

**Standing reminders (added 2026-12-03):** read `Claude System/References/Standing reminders.md` and follow its "How it works" steps: sync yesterday's ticks back to each source, then copy every open item into today's 📌 under `### 🔁 Standing: <title>`. These stay in every daily note until [USER] ticks them; never drop or tick them yourself.

### [Manager] Agenda Scan

See `Claude System/References/skill-boilerplate.md#manager-agenda-scan`. Source tag for this skill: `daily prep`.

---

### Meeting Candidates Scan

See `Claude System/References/skill-boilerplate.md#meeting-candidates-scan`.

**Thursday only — Agenda Rollover, morning phase:** Thursdays only: read `Claude System/Skills/cerebro-daily-prep/references/thursday.md` and follow it. Skip on other days.

**Monday only — Performance Tracker, pre-meeting phase:** Mondays only: read `Claude System/Skills/cerebro-daily-prep/references/monday.md` and follow it. Skip on other days.

**Wednesday only — Performance Tracker, post-meeting phase:** Wednesdays only: read `Claude System/Skills/cerebro-daily-prep/references/wednesday.md` and follow it. Skip on other days.

---

### MD Engagement Scan

See `Claude System/References/skill-boilerplate.md#md-engagement-scan`.

---

### 1:1 Prep Check

If Calendar Agent flagged any 1:1 today as missing a session entry: run `/cerebro-1on1-prep` now, before writing the daily note. Do not skip this — prepared 1:1 notes are mandatory. Pass the specific person name(s) flagged.

---

### Write Daily Note

**Meeting minutes (added 2026-11-06):** run `cerebro-meeting-minutes` in local mode (see its "Modes"). Move every `vault-drafted` run (written by a cloud routine) into Outlook and Slack drafts. Retry yesterday's `no-note` meetings, which may have synced overnight. Add one Pre-Day Checklist line per pending review: `- [ ] Review the <Meeting> minutes of <date> (drafts in Outlook/Slack) and tick the boxes in <daily note link>`. Never sends.

**Pending Thursday follow-ups (added 2026-11-05):** read `Claude System/Skills/cerebro-thursday-minutes/state.md`. For each run with `slack: drafted` (not sent, declined or expired), add a Pre-Day Checklist line: `- [ ] Review the [Meeting] minutes of <date> and tick the boxes in <daily note link>` and process any ticks already there per that skill's "Deferred review" section (cloud: never post).


**Reminders format rule:** every item appended to `## 📌 Claude's Reminders` — from persistent reminders, watchlist alerts, inbox/Teams/Slack/Stuff.md items, Granola/Pocket action items, or calendar conflicts flagged for [USER]'s attention — must use `- [ ]` checkboxes, per the rule already in `Templates/Daily Note.md`. Plain bullets (`-`) are reserved for pure context/FYI items with no action needed. When in doubt, use a checkbox.

**Draft reminders:** before adding any "review/send the draft" reminder (or asking about a draft), run the Live State Check in `Claude System/References/skill-boilerplate.md`. Drop the reminder if the message has already been sent.

Write daily brief to `Daily/DATE.md`. Merge Phase 1 outputs:

Before writing the Daily Prep section, read `Claude System/Skills/cerebro-daily-prep/references/daily-note-template.md` (the section list with each section's omit rule) and merge into it.

**Reading Queue (Wednesdays and Fridays only):** Wednesdays and Fridays only: read `Claude System/Skills/cerebro-daily-prep/references/wednesday.md` (Reading Queue) and follow it. Skip on other days.

**Focus Work Queue (only when a focus block exists in calendar):** Read `Work/Focus Work Queue.md` and extract the top 1–2 unchecked `- [ ]` items from the Backlog. Include them under `### 🧠 Focus Work Queue` as a plain checkbox list. Omit the section entirely on days with no focus blocks.

**Wins (first Friday of the month only, or the next working day if that Friday was a holiday or leave):** run the catch-up check in `references/friday.md` → "First Friday missed" on any weekday from day 2 to 14. First Friday of the month only: read `Claude System/Skills/cerebro-daily-prep/references/friday.md` (Wins are monthly; Wins to celebrate: table format, Wins selection criteria, Post? column, Post to \#general) and follow it. Skip on every other day, including other Fridays.

Skip Focus Time & personal reminders. People: meeting attendees only. **Omit empty sections — no blank headers.**

**Hard cap:** `## 🎯 Daily Prep` must be max 35 lines (Mon/Tue/Thu), max 40 (Wed + reading queue), max 40 (other Fridays + queue), max 45 (first Friday of the month + queue + wins). Add 10 lines to whichever cap applies on a return day (While You Were Out section). Trim lowest-priority content to fit.

---

## Monday Extras — Mondays only: read `Claude System/Skills/cerebro-daily-prep/references/monday.md` and follow it. Skip on other days.

## Friday Extras — Fridays only: read `Claude System/Skills/cerebro-daily-prep/references/friday.md` and follow it. Skip on other days.
