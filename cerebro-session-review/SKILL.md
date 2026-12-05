---
name: cerebro-session-review
description: Use at end of work sessions in Cerebro vault to review learnings, update user profile, rules, conventions, processes, and memory files
version: 2.1.0
---

# Session Review for Cerebro

> **Microsoft 365 approval timeout → Composio:** if any Microsoft 365 MCP call (mail, drafts, calendar, Teams, SharePoint, OneDrive) times out waiting for approval, or the MCP fails, redo it with the Composio CLI. An explicit denial is never routed around, and anything that reaches other people still needs [USER]'s approval in chat first. Details: `Claude System/References/outlook-mcp.md` → "Approval timeout → Composio".
>
> **Microsoft 365 itself down** (Composio fails too): see `Claude System/References/skill-boilerplate.md#degraded-mode-microsoft-365-down`.

> **Note**: This is a **process document**, not an invocable Claude Code skill. Follow this workflow manually as a checklist when conducting session reviews.

## Architecture: Parallel Phases

Session review runs in **two phases**. Phase 1 launches 4 specialised agents simultaneously to gather all external data. Phase 2 synthesises their outputs and updates knowledge files.

```
Phase 0: Initialise (sequential — date + machine)
    ↓
Phase 1: [Scan Agent] [Meetings Agent] [Comms Agent] [Calendar Agent]  ← all parallel
    ↓
Phase 2a: 1:1 file updates + [Manager] Agenda Scan (sequential — depends on Phase 1)
    ↓
Phase 2b: Knowledge file updates — parallel where independent
```

## Phase 0: Initialise

**Git pull first — always, before anything else.** Races `cerebro-session-review-cloud` (20:00 Europe/Madrid Mon-Fri), which also writes `last-run.md` — checking that file before pulling can give a false "not run yet" reading. See `Claude System/References/skill-boilerplate.md#git-pull-first` for why, and `Claude System/References/date-handling.md#common-yesterdaytomorrow-snippets` for the tomorrow-date commands needed below.

**Date override:** If invoked with a specific date (e.g. `/cerebro-session-review 2026-06-29`), use that date as TODAY throughout — including for Granola/Pocket scans, 1:1 file updates, and the last-run tracker update. Tomorrow is then DATE+1d from the override date. Note the recovery context at the top of the session: _"Running session review for [DATE] (missed yesterday — auto-triggered by daily prep)."_

### Holiday Check

Run `cerebro-holiday-check` now.

- **`HOLIDAY_TODAY = true`** → run `cerebro-holiday-mode` instead of the rest of this skill. After it returns, still write today's date to the last-run tracker (see Final Step's command) — this is the exception noted in `cerebro-holiday-mode`: skipping the tracker write on a holiday day would make tomorrow's daily-prep think session review was "missed" and try to auto-run a recovery pass that has nothing real to review. Then stop — do not run Phase 1 onward.
- **`RETURNING_TODAY = true`** → continue normally below. No session-review-specific change; the "While You Were Out" digest is a daily-prep morning concern, not EOD.
- Neither flag → continue normally.

### Friday check — stale-task gate (weekly review, CRM, and the rest) — Fridays only: read `Claude System/Skills/cerebro-session-review/references/friday.md` and follow it, before proceeding further. Skip on other days.

### Idempotency Check — already ran today?

Check `Claude System/Skills/cerebro-session-review/last-run.md` for `last_run: DATE` already matching today. This can happen if `cerebro-session-review-cloud` already ran (20:00 Europe/Madrid, Mon-Fri) before this local session started.

- If found: the cloud variant only ever runs Phase 1 + Phase 2a (comms/calendar/1:1 files/[Manager] scan/tomorrow's reminders) — it never runs Phase 2b (knowledge file updates: User Profile, Rules and Conventions, Vault Evolution, memory), since that requires reviewing *this* conversation, which a routine doesn't have. So don't offer a blunt "regenerate or skip" — instead ask: _"Session review already ran today via the cloud routine (1:1 files, [Manager] scan, tomorrow's reminders are done). Want me to just run Phase 2b — reviewing this session for learnings/knowledge-file updates — instead of redoing everything?"_ Wait for [USER]'s answer; default expectation is Phase 2b only.
- If not found: proceed normally through all phases.

---

## Phase 1: Parallel Agents

Spawn all four agents in a single message. Each returns a structured result block. Use `model: sonnet` for every agent: they extract action items, attendees and dates that are written into 1:1 files and tomorrow's reminders (the two `cerebro-obsidian-cli` agents override its Haiku default for this reason). Revised 2026-10-22. Each agent must output a single compact block — max 6 lines total. One item per line. Skip any category that has nothing to report.

Agent types: Scan → `cerebro-obsidian-cli`, Meetings → `cerebro-obsidian-cli`, Comms → `cerebro-comms`, Calendar → `cerebro-calendar`.

---

### Agent A — Scan Agent

**Returns:** @Cerebro actions taken, watchlist alerts

**Steps:**

1. **@Cerebro scan:**
   ```bash
   grep -rn "@[Cc]erebro" . --include="*.md" \
     --exclude-dir=".git" --exclude-dir="Claude System"
   ```
   For each match: read surrounding context, action it, then **delete the entire `@Cerebro` line**. Do not leave a ✅ marker — processed items accumulate and waste grep tokens on every future scan.

**Output:**
```
SCAN AGENT: @Cerebro [actions taken / none] | Watchlist [alerts / clear]
```

---

### Agent B — Meetings Agent

**Returns:** today's Granola + Pocket action items, [Manager] candidates, wins, 1:1 meeting data, reading list links

**Granola and Pocket are equivalent sources. Always check both.**

**Steps:**

1. **Find today's Granola notes:**
   ```bash
   TODAY=$(date "+%Y-%m-%d")
   # Primary: extract file paths from daily note's Granola Meetings section
   grep -oP '(?<=\[\[)Work/Granola/[^\]|]+' "Daily/${TODAY}.md" 2>/dev/null
   # Fallback: directory listing
   ls Work/Granola/ | grep "$TODAY" | grep -v transcript
   ```
   Combine results (deduplicate). NEVER open transcript files.

1b. If a today-dated meeting genuinely doesn't appear in `Work/Granola/` — check via `mcp__granola__search_meetings` (`from_date`/`to_date` = TODAY) if in doubt — treat it as truly not-yet-synced and use the live-MCP-query fallback below.

1b+. **Recordings without a summary (added 2026-11-13, changed 2026-12-04):** in the main session, run `mcp__granola__search_meetings` for TODAY and look for notes with no summary ("transcript_only"), including meetings reported as cancelled or untitled "New note" recordings. These have no summary, so this step may read the transcript, straight from the Granola MCP (`mcp__granola__get_meeting_transcript`), never the local `*-transcript.md` file. Prefer `mcp__granola__generate_summary` first if available. On 13 Nov the cancelled SLT slot held a 50-minute capitalisation conversation with [Colleague], and a "New note" held [USER]'s dictated instructions; neither reached the vault.

1c. **Live Granola fallback (only for genuinely unsynced same-day meetings):** if 1b confirms the note isn't in Granola's local sync at all yet (rare — most gaps are the 1b filename issue), query live: find it with `mcp__granola__search_meetings` (date range of today), then read it with `mcp__granola__get_meetings` (summary only; never the transcript) to pull decisions/actions/notes directly, citing the source as "Granola — live MCP query, local sync pending." Same-day-only — don't use it to backfill older gaps, since local sync reliably catches up within a day or two.

2. **Find today's Pocket recordings:**
   ```bash
   ls Work/Pocket/Conversations/$TODAY/ 2>/dev/null | while read title; do
     echo "Work/Pocket/Conversations/$TODAY/$title"
   done
   ```
   For each folder found: read `summary.md` and `action-items.md`. Skip `transcript.md`.

3. From each Granola note and Pocket recording extract:
   - **Action items** — bullets with owners, "will", "to do", "next step"
     - [USER]-owned → add to tomorrow's daily note reminders
     - Team member commitments → note for People profile updates
   - **[Manager] agenda candidates** — strategic decisions, blockers, risks, resource requests, wins
   - **Wins and celebrations** — specific people + achievements
   - **Reading list candidates** — any article, paper, book, or URL referenced as worth reading. Only include if genuinely substantive — not incidental mentions.

3b. **On-screen content (Granola images).** For each Granola note from step 1, check `Granola Attachments/<granola_id>/`. If images exist and the summary points to something shown on screen (a tracker, dashboard, slides, figures), follow the cost rules in `Claude System/References/granola.md` → "Image attachments": triage with `mcp__granola__get_meetings` descriptions, open at most 4 per meeting, and add what they show (owners, statuses, figures, dates, decisions) to the step 3 extraction, tagged `(from screen, HH:MM)`. Skip quietly if no folder exists.

4. **Identify today's 1:1s:**
   ```bash
   grep -rl "$(date +%Y-%m-%d)" Work/1on1s/ 2>/dev/null
   ```
   Also check Granola notes and Pocket summaries for meetings with exactly one direct-report attendee. **Identify 1:1s only from each note's `attendees:` frontmatter — never infer the person from the note's content.** A note about someone (e.g. [DR7]'s tasks discussed in [DR5]'s catch-up) is not a 1:1 with that person. Report the attendee names verbatim, and for a title like "Weekly Catch Up" confirm the name against the `attendees:` list. (5 Oct 2026: the agent reported "[DR7] ([DR5] weekly 1:1)" when only [DR5] attended.)

   For each 1:1 found, extract from Granola/Pocket:
   - Decisions — "we agreed", "we'll go with", "decision:", "confirmed"
   - Actions — items with clear owner and action

4a. **Cross-check Granola/Pocket pairs** — see `Claude System/References/skill-boilerplate.md#granolapocket-cross-check-same-meeting-both-recorded`.

5. **Append reading list candidates** per `Claude System/References/skill-boilerplate.md#reading-list-append-format` (source tag: `Granola/Pocket, DATE`).

**Output:**
```
MEETINGS AGENT:
- Action items: [list with owners]
- [Manager] candidates: [list / none]
- Wins: [list / none]
- 1:1s today: [people / none]
- 1:1 decisions+actions: [per person]
- Reading list: [N items added / none]
```

---

### Agent C — Comms Agent (`subagent_type: cerebro-comms`)

**Returns:** unread emails, Teams messages, Claude inbox tasks, items for tomorrow's reminders

**Steps:** Use the agent's own MCP-first, Composio-fallback protocol (defined in `Claude System/agents/cerebro-comms.md`) for each of the following — do not call the Composio CLI scripts directly, that skips MCP entirely:

1. **EOD Inbox review** (work machine / work-machine only — skip on home). Categorise each item: needs reply / follow-up / can wait.

   **Sent Items check:** before reporting anything as unsent, "in Drafts" or awaiting [USER]'s send, search Sent Items (`outlook_email_search` with `folderName: "Sent Items"`, by subject or recipient, `afterDateTime` = the draft's creation date). If it is there, drop the reminder or mark it sent with the send time. (Added 2026-12-01: a draft sent on 30 Nov was reported as still in Drafts.)

2. **Claude Inbox** (REQUIRED — every work email session). Execute any task instructions. Report what was done.

3. **EOD Teams check.** Identify: DMs awaiting reply, group chats requiring follow-through.

**Output:**
```
COMMS AGENT:
- Inbox: [needs-reply items / clear]
- Claude inbox: [tasks done / clear]
- Teams: [actionable items / clear]
- Tomorrow reminders: [list]
```

---

### Agent D — Calendar Agent (`subagent_type: cerebro-calendar`)

**Returns:** tomorrow's meetings, 1:1 prep status per person

> **Skip on Fridays** — tomorrow is the weekend. Return `CALENDAR AGENT: skipped (Friday — weekend tomorrow)`.

**Steps:**

1. **Fetch tomorrow's calendar:**
   ```bash
   node "Claude System/Skills/cerebro-calendar/calendar.js" TOMORROW --format human
   ```

2. **For each 1:1 on tomorrow's calendar:**
   Check if `Work/1on1s/[Person].md` has tomorrow's session entry already.
   - Missing → note it for Phase 2a (will create using cerebro-1on1-prep logic)
   - Already prepared → confirm with one line

**Output:**
```
CALENDAR AGENT:
- Tomorrow meetings: [list]
- 1:1 prep needed: [people / all ready]
```

---

## Verification Gate (between Phase 1 and Phase 2a)

Phase 1 agents ran on Haiku until 2026-10-22 and repeatedly produced confident but wrong output; they are on Sonnet now, but the gate stays (5 Oct 2026: wrong 1:1 attendee; a past meeting cancellation written into tomorrow's 1:1 prep as "cancelled today"; a KR5 item called "outstanding" that had been drafted in August; a surname spelling "<Name>" against Name Spellings.md). Before any agent output is written into a vault file:

1. **Attendees from frontmatter.** For every 1:1 or People-profile update, confirm the people against the Granola note's `attendees:` list, not the agent's summary.
2. **Dates are relative to TODAY.** Any "today", "tomorrow" or "cancelled" claim in an agent result or a 1:1 prep entry must trace to a source dated today. Text copied from an older note keeps its own date ("29 Sept: ..."), never "today".
3. **"Outstanding" or "missing" claims.** Grep the vault for the item (Goals, Strategic Initiatives, People) before writing it as open; it may already be drafted or done.
4. **Names.** Check any person name an agent introduced against `Claude System/Name Spellings.md` before it lands in a file.
5. **After 1:1 prep agents finish**, grep each new entry for `today`, `tomorrow`, `cancel`, `annual leave`, `[COMPANY]`, `this weekend` and any surname, and read the agenda block once. Fix before committing.
6. **Existing entries first.** Open the person's 1:1 file and check whether today's session is already filled (cloud routine or lunch-check may have done it) before writing — read then edit in place; never recreate.
7. **Prep entries are written for a future date (7 Oct 2026: all five agents slipped).** "Today" in the entry means the meeting date, so a deadline earlier that day (e.g. an email due 14:30 for a 17:00 session) is "before this session", and weekend or "tomorrow" wording copied from an older note must be re-dated. Agents also wrote `[COMPANY]` despite the agent file banning it, invented frontmatter (`frequency: weekly (Thu)`) and invented background ("split across too many areas"). Strip any claim you cannot trace to a vault note or an email you have read.
8. **Email-sourced claims: read the thread.** When an agent's prep leans on an email, open the message (`read_resource`) before keeping or dropping the claim. On 7 Oct the [Colleague] prep was right ([USER]'s own 2 Oct email set out the options) and a first "unsupported" verdict from vault greps alone was wrong; a Comms agent also said an invoice "needs routing" that had already gone to its owner.
9. **Direct-report emails and Sent Items: check yourself, never rely on the Comms agent's "clear" (19 Oct 2026).** The Comms agent missed an unread, unanswered personal email from a direct report (received 09:28, 1:1 booked for the next afternoon) and listed [USER]'s 18:06 follow-up to [SLT5] as an unconfirmed draft when Sent Items showed it sent. Before writing tomorrow's 1:1 prep or reminders, run `outlook_email_search` by sender for each person with a 1:1 tomorrow (afterDateTime today) and read anything unread; page Sent Items (`folderName: "Sent Items"`, `limit` max 25, follow `nextOffset`) before calling any draft or reply open. Keep one direct report's private email out of other people's prep entries.

## Phase 2a: Action Phase (Sequential)

Run after all Phase 1 agents complete.

### Update 1:1 Files

For each completed 1:1 today (from Meetings Agent):

Open `Work/1on1s/[Person].md` and find today's session heading. Fill blank sections:
- **Notes** blank → fill from Granola/Pocket notes
- **Decisions** blank → from Meetings Agent extraction
- **Actions** blank → format as `- [ ] [Owner]: [what]`

**Always link the source recording, on every 1:1, no exceptions:**
- Granola note → append a wikilink to the session heading line or straight after Notes: `[[Work/Granola/[filename]|Granola notes]]`
- Pocket recording → same pattern: `[[Work/Pocket/Conversations/DATE/Title/summary|Pocket notes]]`
- Neither synced yet (still processing) → write `_(No Granola/Pocket note synced yet for this session — check back next pass.)_` so it's visibly pending rather than silently blank.
- Neither ever materialises for that meeting → `_(No Granola/Pocket note synced for this session — fill manually if notes were taken elsewhere.)_`

**Sources (use all):**
1. Granola/Pocket notes file (from Meetings Agent) — decisions, actions, and the link above
2. [USER]'s Notes in today's daily note `📝 Your Notes` section
3. [USER]'s Notes written directly into the 1on1 file under `### Notes`

**Update People profiles** — for every person [USER] interacted with today (1:1s, meetings, emails, Slack — not just 1:1 participants):
Open `Work/People/[Name].md` and append a brief log entry:
- Date + context (meeting name or channel)
- Any notable decisions, commitments, or actions involving that person
- Signals about their situation, priorities, or state of mind
- If no profile exists, create a minimal one and link it.

### Create Missing 1:1 Prep for Tomorrow

> **Skip on Fridays** — no 1:1 prep needed when tomorrow is the weekend.

For each person from Calendar Agent marked as "prep needed":
Create tomorrow's session entry using cerebro-1on1-prep skill logic:
- Agenda items from open actions
- Pending carry-forwards from last session
- Slack/inbox context from Comms Agent

**Do NOT prompt [USER] to run `/cerebro-1on1-prep` himself.**

### Add Tomorrow's Reminders to Daily Note

From Comms Agent "needs reply" items:
- Get tomorrow's date from Phase 0 shell output
- Open or create `Daily/[YYYY-MM-DD].md`
- If creating: heading `# [DOW], [D Month YYYY]` (shell values, not inferred)
- Add items under `## 📌 Claude's Reminders`

**Draft reminders:** before adding any "review/send the draft" reminder (or asking about a draft), run the Live State Check in `Claude System/References/skill-boilerplate.md`. Drop the reminder if the message has already been sent.

### [Manager] Agenda Scan

See `Claude System/References/skill-boilerplate.md#manager-agenda-scan`. Source tag for this skill: `session review` (or the more specific origin — e.g. `1:1 with X`, `inbox` — where clearer).

### Meeting Candidates Scan

See `Claude System/References/skill-boilerplate.md#meeting-candidates-scan`.

### MD Engagement Scan

See `Claude System/References/skill-boilerplate.md#md-engagement-scan`.

### P&T Leadership Main Topic — Slack Poll (Wednesdays only, or catching up on a missed Wednesday) — Wednesdays only, or catching up on a missed Wednesday: read `Claude System/Skills/cerebro-session-review/references/wednesday.md` and follow it. Skip on other days.

### Meeting Minutes (every day, added 2026-11-06)

Run `cerebro-meeting-minutes` in local mode:
- Pick up `vault-drafted` runs and create their Outlook and Slack drafts.
- Draft minutes for today's remaining finished meetings that match a profile.
- Carry unticked review blocks to tomorrow's daily note.
- Expire blocks older than seven days.

Never sends.

### Thursday Minutes (Thursdays, and any day a follow-up is still pending) — if today is Thursday, or `Claude System/Skills/cerebro-thursday-minutes/state.md` has a run with `slack: drafted`: read `Claude System/Skills/cerebro-session-review/references/thursday.md` and follow it. Otherwise skip.

### Ad Hoc Stakeholder Comms Scan

Against the same Phase 1 outputs (plus this session's own conversation), look for moments where [USER] communicated something to a stakeholder audience (MDs, project stakeholders, SLT, Service/NSMs) **outside any normal cadence** — unplanned, triggered by something specific happening, not a scheduled touchpoint. Example pattern: today's [DR1]/[Colleague B]/[SLT5] email, or the CRM Service meeting's "set up automated Slack summaries" commitment.

If found: append an entry to `Work/Strategic Initiatives/Stakeholder Communications Engine/Ad Hoc Log.md` (audience, trigger, how handled), then add a one-line reminder to tomorrow's daily note under `## 📌 Claude's Reminders`: `- Ad hoc stakeholder comms logged yesterday ([topic]) — review for the comms-engine playbook.` This is deliberately just logging, not automating a response — the point is to build the playbook from real examples over time (see the initiative's PRD). Skip silently if nothing qualifies.

### Shared Granola Notes Import

Other people occasionally share their own Granola notes directly with [USER] (a "📝 Notes for ..." email from `notifications@mail.granola.ai`), rather than [USER] capturing the meeting himself. Notes shared from outside the [COMPANY] Granola workspace never reach `Work/Granola/` via the sync plugin or the Granola MCP; left alone, they only exist as an email [USER] is unlikely to revisit. **Notes a colleague shares inside the workspace do sync** (confirmed 4 Dec 2026 with [SLT1]'s Uptail note), so for every share email first look for the meeting in `Work/Granola/` (same title and date) and skip it if it is there. Import only what is genuinely missing.

**Idempotency:** check `Claude System/Skills/cerebro-session-review/granola-shared-notes-last-run.md` for `last_run: DATE`. Search only emails received after that date (first run ever: no floor, but see the dead-link risk below — don't let a first run silently stay incomplete for months).

**Steps:** if share emails have arrived since the tracker's last run, read `Claude System/Skills/cerebro-session-review/references/shared-granola-notes-import.md` (find the emails, resolve the link, cross-check for an existing capture, resolve attendees, get the content, write the note, update the tracker) and follow it.

Skip this whole step silently if no `📝 Notes for` emails arrived since last run.

---

## Phase 2b: Knowledge File Updates

These can be done in parallel where independent. Update only what actually changed this session.

### Review the Session

**Check all of today's sessions, not just this conversation window.** /clear and /new start a fresh conversation but not a new day. Find every session touched today: `find ~/.claude-team/projects/[project-dir]/*.jsonl -newermt "$(date +%Y-%m-%d)"`. Read each and fold learnings into the scan below. This catches multiple sessions in a day (morning + afternoon after a /clear) that reviewing a single window would miss.

Scan everything found for:
- User preferences expressed or demonstrated
- Rules established (naming, organization, tagging)
- Conventions agreed upon
- Workflows developed or documented
- Vault changes (folders, structure, templates)
- Problems solved and solutions found

### Update User Profile

File: `Claude System/User Profile.md`
**Only update if** a new preference, working style observation, or personal context was learned this session.

### Update Rules and Conventions

File: `Claude System/Rules and Conventions.md`
**Only update if** a new naming convention, folder rule, or tagging pattern was established this session.

### Update Processes

File: `Claude System/Processes.md`
**Only update if** a workflow was created or meaningfully changed this session.

### Update Vault Evolution

File: `Claude System/Vault Evolution.md`
**Always prepend under `## This week`** (directly below its one-line explainer, above any earlier entries), newest entry first. Never write entries anywhere else in the file: the rest is a distilled summary. Max 3 bullets under "What Changed":
Before writing the entry, read `Claude System/Skills/cerebro-session-review/references/vault-evolution-entry.md` (the entry template) and use it.

Archiving is weekly, not here: every Friday `cerebro-weekly-review` (Phase 4 → Vault Evolution weekly fold) moves the `## This week` entries verbatim to `Archives/cerebro-work/Claude System/Vault Evolution - log.md` and folds their lessons into the summary sections.

### Update Auto Memory

File: `~/.claude-team/projects/-Users-your-username-Documents-Obsidian-Cerebro/memory/MEMORY.md`
**Only update if** a rule, critical preference, or structural change occurred. Keep under 200 lines total.

### Update CLAUDE.md (If Needed)

File: `CLAUDE.md`
Only update if: new plugins configured, structural vault changes, new conventions affecting all future work, changes to Claude System folder structure.

### Verify Section Index Files

Only check and update the index file for a section **if you created a new note in that section this session**:
- People → `People/People Index.md`
- Companies → `Companies/Companies Index.md`
- Tech → `Tech/Tools & Software.md`
- Tasks → `Tasks/Tasks Index.md`
- Travel → `Travel/Travel Index.md`

---

## Friday Extras (Fridays Only) — Fridays only: read `Claude System/Skills/cerebro-session-review/references/friday.md` and follow it (Style Guide Sync, Skill Review, Weekly Review, Template Review, Vault Cleanup). Skip on other days.

---

Before finishing, verify: 1:1 files updated, [Manager] agenda scanned, Vault Evolution entry prepended under `## This week`.

---

## Final Step: Update Last-Run Tracker

**First, check whether this is genuinely the last session review of the day.** The cloud variant (`cerebro-session-review-cloud`, fires 20:00 Europe/Madrid Mon-Fri) checks this same tracker at its Phase 0 and **stops entirely** if `last_run` already equals today — so writing today's date here before 20:00 would cause the evening cloud run to skip, missing anything that happens between now and then (later meetings, inbox items, [Manager]-agenda material, tomorrow's calendar changes).

**Check the invoking prompt first — don't ask if it already answered this.** If [USER]'s own words that triggered this run already signal it's the last session of the day ("final session review", "end of day", "last session", "that's it for today", etc.), treat that as the answer — write the tracker per the second bullet below without asking. Only fall back to asking when the prompt gives no signal either way (e.g. a bare `/cerebro-session-review` with no framing).

Ask [USER] (only if the prompt didn't already make it clear): *"Is this your last session today, or is more coming before the 20:00 cloud run?"*

- **More is coming today** → skip the tracker write entirely. The cloud run will fire normally at 20:00 and redo Phase 1+2a — this is safe and cheap, since those steps are already dedupe-aware ([Manager] agenda checks for duplicates before appending, reading list checks duplicates, 1:1 prep checks if tomorrow's entry already exists). It will still skip Phase 2b since that's a local-only concern, unaffected by this tracker.
- **This is genuinely the last session today, or it's already past 20:00** → write today's date as normal:
  ```bash
  DATE=$(date "+%Y-%m-%d")
  sed -i '' "s/last_run: .*/last_run: $DATE/" "Claude System/Skills/cerebro-session-review/last-run.md"
  ```

This allows `cerebro-daily-prep` to detect a missed session review and run it automatically the next morning.

**If this session already had to push to git before reaching this Final Step** (e.g. resolving a stuck rebase/merge conflict during Phase 0 or elsewhere — see `cerebro-git` agent) — don't write the tracker after that push and leave it for a second, separate push. Once "last session today" is known (from the invoking prompt or [USER]'s answer), write the tracker at that point and fold it into whichever push is already happening, so the whole session's work — vault edits and the tracker — lands in one push, not two. If "last session today" isn't yet known when the earlier push happens, that's fine — just don't let the tracker sit as the sole reason for a follow-up push once it is known.
