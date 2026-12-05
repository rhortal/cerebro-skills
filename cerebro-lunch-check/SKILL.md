---
name: cerebro-lunch-check
description: Midday check-in — recap morning meetings, archive Granola, refresh afternoon calendar, review inbox, update afternoon priorities. Run at lunch or between morning and afternoon blocks.
version: 2.0.0
tags: [cerebro, daily, lunch, midday, meetings, inbox, priorities, outlook]
---

# Cerebro Lunch Check

> **Microsoft 365 approval timeout → Composio:** if any Microsoft 365 MCP call (mail, drafts, calendar, Teams, SharePoint, OneDrive) times out waiting for approval, or the MCP fails, redo it with the Composio CLI. An explicit denial is never routed around, and anything that reaches other people still needs [USER]'s approval in chat first. Details: `Claude System/References/outlook-mcp.md` → "Approval timeout → Composio".
>
> **Microsoft 365 itself down** (Composio fails too): see `Claude System/References/skill-boilerplate.md#degraded-mode-microsoft-365-down`.

Midday reset. Bridges morning and afternoon. Surfaces what happened vs. planned, inbox arrivals, updated afternoon priorities.

**Work machine only** (work-machine) — requires Outlook access and Granola MCP.

## Usage

```
/lunch-check
```

Or specify a date (defaults to today):
```
/lunch-check 2026-02-18
```

---

## Architecture

```
Phase 0: Initialise (<5s)
    ↓
Phase 1: [Meetings Agent] [Vault Agent] [Calendar Agent] [Comms Agent]  ← parallel
    ↓
Phase 2: [Manager] Scan → Priority Update → Daily Note → Commit
```

---

## Phase 0: Initialise

**Git pull first — always, before anything else.** Races `cerebro-lunch-check-cloud` (14:00 Europe/Madrid Mon-Fri; moved from 14:30 on 2026-11-18, earlier from 13:45 on 2026-10-07 so this morning's notes are synced first). See `Claude System/References/skill-boilerplate.md#git-pull-first` for why and the commands.

Set DATE (YYYY-MM-DD). Confirm work-machine before proceeding.

### Holiday Check

Run `cerebro-holiday-check` now (needs YESTERDAY too — compute it if not already set: `date -v-1d "+%Y-%m-%d"`).

- **`HOLIDAY_TODAY = true`** → skip the rest of this skill entirely. Run `cerebro-holiday-mode` instead and stop.
- **`RETURNING_TODAY = true`** → continue normally below. Before writing the Midday Check-in, check whether today's daily note already has a `### 🏖️ While You Were Out` section (the morning daily-prep usually adds it). If missing — e.g. this is the first session of the return day — run that digest logic now (copy from `Claude System/Skills/cerebro-daily-prep/references/return-day.md`, the Phase 2 "Return Day: While You Were Out" steps) and insert it near the top of the note before continuing.
- Neither flag → continue normally, no change.

### Idempotency Check — already ran today?

Check `Daily/DATE.md` for an existing `## 🕐 Midday Check-in` heading (races `cerebro-lunch-check-cloud`, 14:00 Europe/Madrid Mon-Fri). See `Claude System/References/skill-boilerplate.md#idempotency-check--already-ran-today` for the general pattern.

---

## Phase 1: Parallel Agents

Spawn all four agents in a single message. Each is independent — pass all necessary context in the prompt. Use `model: sonnet` for every agent: each one summarises, triages or acts on @Cerebro instructions, and the output goes into the daily note (the two `cerebro-obsidian-cli` agents override its Haiku default for this reason). Revised 2026-10-22.

Agent types: Meetings → `cerebro-obsidian-cli`, Vault → `cerebro-obsidian-cli`, Calendar → `cerebro-calendar`, Comms → `cerebro-comms`.

---

### Agent A — Meetings Agent

**Input:** DATE
**Output:** morning recap, 1:1 notes status, [Manager] candidates, wins

**Steps:**

**1. Morning Recap (Granola):**

Find today's morning notes (never transcripts):
```bash
TODAY=DATE
ls Work/Granola/ | grep "$TODAY" | grep -v transcript
```
Filter to files with hour < 12 in filename (`YYYY-MM-DD-HH-...`). If none: skip silently.

Read each notes file:
```bash
obsidian read file="Work/Granola/[filename-without-extension]"
```

If a meeting's summary refers to something shown on screen, check `Granola Attachments/<granola_id>/` and pull the relevant facts from up to 4 images, per the cost rules in `Claude System/References/granola.md` → "Image attachments". Tag them `(from screen, HH:MM)`.

Extract from each:
- **Key outcomes** — decisions made, things shipped, blockers surfaced
- **Action items** ([USER]-owned) → append to today's daily note:
  ```bash
  obsidian daily:append content="- **[Reminder]** [what] — from [Meeting Title]"
  ```
- **[Manager] agenda candidates** — strategic decisions, blockers, risks, wins, resource questions. Read `Work/1on1s/[Manager] - Running Agenda` first to deduplicate, then append under `## Pending`:
  ```bash
  obsidian append file="Work/1on1s/[Manager] - Running Agenda" content="- **[DATE] [topic]** — [context]. _(Source: Granola — [Meeting Title])_"
  ```
- **Wins** — specific people + achievements. Surface in output. **On Fridays: always include wins explicitly in Phase 2 synthesis and in the midday check-in write-up** — they feed the weekly review and must not be silently held. (This is the weekly capture. The Slack wins post is monthly: first Friday of the month only, for the previous month; see Friday Wins Surface.)

**1b. Morning Recap (Pocket):**

Find today's morning recordings:
```bash
ls Work/Pocket/Conversations/$TODAY/ 2>/dev/null | while read title; do
  echo "Work/Pocket/Conversations/$TODAY/$title"
done
```

For each recording: read `summary.md` and `action-items.md` (skip `transcript.md`).

Extract from each:
- **Key outcomes** — decisions made, things shipped, blockers surfaced
- **Action items** ([USER]-owned) → append to today's daily note
- **[Manager] agenda candidates** — dedup against `Work/1on1s/[Manager] - Running Agenda`, then append
- **Wins** — specific people + achievements

If none: skip silently.

**1c. Cross-check Granola/Pocket pairs** — see `Claude System/References/skill-boilerplate.md#granolapocket-cross-check-same-meeting-both-recorded`.

**2. Process Completed Morning 1:1s:**

From Granola notes above, identify meetings where `attendees:` lists exactly one direct report — these are 1:1s.

For each completed morning 1:1:
1. Open `Work/1on1s/[Person].md`
2. **Always link the source recording, regardless of what else gets filled** — append a wikilink to the session heading or straight after Notes: `[[Work/Granola/[filename]|Granola notes]]` or `[[Work/Pocket/Conversations/DATE/Title/summary|Pocket notes]]`. Not synced yet → `_(No Granola/Pocket note synced yet for this session — check back next pass.)_`
3. Check if Notes, Decisions, Actions under today's session heading are blank
4. If blank: leave blank, note it in output (the link from step 2 still gets added either way)
5. If [USER] left notes in daily note `📝 Your Notes` tagged with person's name: incorporate them
6. Update `Work/People/[Name].md` if new context emerged (role changes, priorities, personal context)

If no morning 1:1s: skip silently.

**Output (max 8 lines):**
```
MEETINGS AGENT:
- Meetings completed: [titles / none]
- Key outcomes: [3 bullets max]
- [Manager] candidates added: [topics / none]
- Wins: [names + achievements / none]
- 1:1 notes: [person: updated/blank / none]
```

---

### Agent B — Vault Agent

**Input:** DATE
**Output:** @Cerebro actions, watchlist alerts

**Steps:**

**1. @Cerebro Scan:**
```bash
grep -rn "@[Cc]erebro" . --include="*.md" \
  --exclude-dir=".git" --exclude-dir="Claude System"
```
For each match: read context, action it, **delete the entire line** — never leave ✅ markers. If ambiguous: surface for clarification in output.

**2. Watchlist Check:**

Read `Claude System/Watchlist.md`. For each active item: run its check.
- Found → flag 🔔 in output, append reminder to today's daily note under 📌, move item to Resolved with today's date
- Not found → skip silently

**Output (max 4 lines):**
```
VAULT AGENT:
- @Cerebro: [actions taken / none]
- Watchlist: [alerts / clear]
```

---

### Agent C — Calendar Agent (`subagent_type: cerebro-calendar`)

**Input:** DATE, morning plan
**Output:** afternoon calendar changes, 1:1 readiness

**Steps:**

**1. Calendar Refresh:**

Fetch full day schedule using **Anthropic Outlook MCP** (preferred on work-machine) — see `Claude System/References/date-handling.md#mcp-calendar-times-are-utc--always-convert` for MCP-to-Barcelona time conversion. Fallback: `node "Claude System/Skills/cerebro-calendar/calendar.js" DATE --format human` (already returns local time).

Compare against the morning plan passed in the prompt. Flag:
- New meetings added (prep needed?)
- Meetings cancelled (time freed)
- Time changes (knock-on effects)
- New conflicts (accepted-vs-accepted only; ignore anything tentative)

If unchanged: one-liner "Afternoon schedule unchanged".

**2. Afternoon 1:1 Readiness:**

See `Claude System/References/skill-boilerplate.md#1-1-identification-patterns` for pattern-matching and readiness-confirmation logic.
- No match → flag for Phase 2 (will trigger `/cerebro-1on1-prep`)
- Match found → note "ready"

If a 1:1 is within 2 hours: flag prominently.

**Output (max 6 lines):**
```
CALENDAR AGENT:
- Calendar changes: [changes / unchanged]
- Afternoon 1:1s: [person: ready/needs prep / none]
```

---

### Agent D — Comms Agent (`subagent_type: cerebro-comms`)

**Input:** DATE
**Output:** inbox, Teams, Slack

**Steps:**

**1. Inbox Review:**

Fetch using **Anthropic Outlook MCP** (preferred on work-machine):
```
mcp__claude_ai_Microsoft_365__outlook_email_search  afterDateTime:"6 hours ago"  order:"newest"  limit:10
```
Fallback:
```bash
node "Claude System/Skills/cerebro-lunch-check/inbox.js" --hours 6 --format human
```

Surface at most 3 items, categorised: action required / urgent / FYI. If clean: one line.

**Sent Items check:** before reporting anything as unsent, "in Drafts" or awaiting [USER]'s send, search Sent Items (`outlook_email_search` with `folderName: "Sent Items"`, by subject or recipient, `afterDateTime` = the draft's creation date). If it is there, drop the reminder or mark it sent with the send time. (Added 2026-12-01: a draft sent on 30 Nov was reported as still in Drafts.)

Shared inbox check (only if expecting activity — skip silently otherwise):
```bash
node "Claude System/Skills/cerebro-lunch-check/inbox.js" --hours 6 --shared --format human
```
Shared inboxes (list yours): e.g. `product@` (customer/stakeholder inbox — flag recurring issues and stakeholder feedback/ideas for [USER]; routine support tickets not for him don't need surfacing here — see `cerebro-product-digest` for the weekly Monday roll-up).

**2. Claude Inbox:**
```bash
node "Claude System/Skills/cerebro-claude-inbox/check.js"
```
Execute any task instructions found. Report what was done.

**3. Teams Check:**
```bash
node "Claude System/Skills/cerebro-composio/teams.js" --hours 6 --format human
```
Surface: DMs needing reply, group chat decisions/requests. Skip social chatter. If nothing: "Teams clear."

**4. Slack Check** (run both in parallel):
```
slack_search_public_and_private  query:"to:me after:DATE"  limit:10  sort:timestamp  sort_dir:desc  response_format:concise  include_bots:false
slack_search_public_and_private  query:"from:<@YOUR_SLACK_USER_ID> after:DATE"  limit:10  sort:timestamp  sort_dir:desc  response_format:concise  include_bots:false
```
Surface only what needs action before end of day. If nothing: "Slack clear."

**Output (max 8 lines):**
```
COMMS AGENT:
- Inbox: [≤3 items / clear]
- Claude inbox: [tasks / clear]
- Shared: [notable / clear]
- Teams: [actions / clear]
- Slack: [signals / clear]
```

---

## Phase 2: Synthesise (Sequential)

Run after all Phase 1 agents complete.

### Trigger 1:1 Prep if Needed

If the Calendar Agent flagged any afternoon 1:1 as unprepared: run `/cerebro-1on1-prep` now before continuing.

### [Manager] Agenda Scan

See `Claude System/References/skill-boilerplate.md#manager-agenda-scan`. Source tag for this skill: `lunch check`.

### Meeting Candidates Scan

See `Claude System/References/skill-boilerplate.md#meeting-candidates-scan`.

**Thursday only — Minutes and actions (run first, replaced 2026-11-05):** if today is Thursday, run `cerebro-thursday-minutes` now, before the doc-creation phase below. It fills the Minutes and Actions sections of today's Technology Management Meeting and Product and Tech Leadership Team pages from Granola/Pocket, creates next week's pages, moves anything not discussed to them, drafts the Slack follow-up to each channel, and asks [USER] to confirm before posting. Idempotent; session review calls it again to catch anything that wasn't ready at lunch. Skip entirely on any other day.

**Meeting minutes, every day (added 2026-11-06):** after the Thursday step above (if any), run `cerebro-meeting-minutes` in local mode:
- Pick up any `vault-drafted` runs from the cloud routine and create their Outlook and Slack drafts.
- Draft minutes for this morning's finished meetings that match a profile (SLT, the AI community, MD chats, team 1:1s, [Manager] trilaterals, peer catch-ups) and have no state entry yet.
- Run its two checks if [USER] is in the session; otherwise leave the review blocks.

Never sends.

**Thursday only — next week's pages:** no separate step. `cerebro-thursday-minutes` (above) runs `cerebro-agenda-rollover`'s Rollover Phase itself, after writing today's minutes and before tidying today's page, and folds next week's link into its confirmed Slack follow-up (changed 2026-11-05).

### MD Engagement Scan

See `Claude System/References/skill-boilerplate.md#md-engagement-scan`.

### P&T Leadership Main Topic — Candidate Themes (Wednesdays only)

**Check day of week first** (`date +%A`) — skip entirely on any other day.

Wednesdays only: read `Claude System/Skills/cerebro-lunch-check/references/wednesday.md` (Main Topic sourcing, the candidates subsection template and the no-Slack-post rule) and follow it.

### Agenda Content Pre-fill (Wednesdays only)

**Check day of week first** (`date +%A`) — skip entirely on any other day.

Run `cerebro-agenda-rollover`'s Content Pre-fill Phase now, right after the Main Topic step above — drafts [USER]'s own sections (PTLT Metrics pulse callout, TMM AOB list) directly into next Thursday's already-created Notion pages, one day ahead, so he isn't writing them live in the room.

### Friday Wins Surface

Fridays only: read `Claude System/Skills/cerebro-lunch-check/references/friday.md` (monthly Slack wins post note, the weekly wins list and the scheduled-posts check) and follow it. Skip on other days.

### Priority Update

Synthesise all inputs into updated afternoon priorities:

**Draft items:** before adding any "review/send the draft" reminder (or asking about a draft), run the Live State Check in `Claude System/References/skill-boilerplate.md`. Drop the reminder if the message has already been sent.
- What changed from the morning plan
- What moved up based on morning meetings
- What can be deferred
- What prep is still needed for afternoon meetings

### Write Daily Note

Add `## 🕐 Midday Check-in` to today's daily note, immediately before `## 📝 Your Notes`. Format revised 2026-11-02: grouped by when [USER] acts, not by source.

Before writing the block, read `Claude System/Skills/cerebro-lunch-check/references/midday-checkin-template.md` (the block layout, Wins table and table rule) and write to it.

**Rules:**
- **Hard cap: 20 lines** for the whole block; aim for 12–16. No empty sections, no `###` headings except Wins.
- **Mention each item once.** Inbox, Teams and Slack items that need action go into the numbered priorities (with who and where from); everything else goes in Tomorrow or FYI. No separate Inbox / Teams / Slack / Schedule sections.
- **Max 4 priorities.** Line 4 can bundle quick tasks.
- **Morning lines ≤30 words**, with the detail left in the linked 1:1 or Granola note.
- **Filling gaps after another run** (local after cloud, or a second pass): merge into the existing lines and priorities, and add the time to the heading (`— 15:05 (cloud) · 15:40 (local)`). Never append an "Added locally" block.

### Commit and push — immediately after writing the note (added 2026-10-07)

As soon as the `## 🕐 Midday Check-in` block is written (and any vault files this run touched), commit and push — do not leave it for the auto-sync or `/cerebro-session-review`. `cerebro-lunch-check-cloud` fires at 14:00 Europe/Madrid, clones from GitHub, and exits immediately if it finds a Midday Check-in heading in today's note; it can only see this one if it has been pushed. An unpushed local check-in means the cloud run does the whole job a second time (and may clobber this section).

1. Delegate to the `cerebro-git` agent (never run git directly; same as `/cerebro-commit`). It does `gh auth switch --user your-username`, `git pull --rebase`, then commits and pushes to `main`.
2. Commit message: `cerebro: lunch check DATE`. No co-author line or any other trailer (CLAUDE.md, no attribution).
3. Confirm the push succeeded before reporting the lunch check as done. If the push fails, say so explicitly and tell [USER] the cloud routine will duplicate the check-in until it is pushed.

