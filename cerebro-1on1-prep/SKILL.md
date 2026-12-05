---
name: cerebro-1on1-prep
description: Use when [USER] asks to prepare 1:1 notes for today, or before a block of 1:1 meetings. Creates agenda-ready session entries in Work/1on1s/ for each upcoming 1:1, linked from the daily note.
---

# Cerebro 1:1 Prep

**Template gaps:** if a document this skill writes is missing a section it needs, add the section and log the gap (`Claude System/References/skill-boilerplate.md` → Template Gaps). Never change a shared template unprompted.

> **Microsoft 365 approval timeout → Composio:** if any Microsoft 365 MCP call (mail, drafts, calendar, Teams, SharePoint, OneDrive) times out waiting for approval, or the MCP fails, redo it with the Composio CLI. An explicit denial is never routed around, and anything that reaches other people still needs [USER]'s approval in chat first. Details: `Claude System/References/outlook-mcp.md` → "Approval timeout → Composio".

Scans calendar for 1:1s. Gathers context from meetings, Slack, vault, email. Prepares session entry in each person's 1:1 file.

**work-machine only** — requires Outlook & Slack.

## Usage

```
/cerebro-1on1-prep
```

Or for a specific date:
```
/cerebro-1on1-prep 2026-02-17
```

---

## Phase 0 — Identify Today's 1:1s

Fetch today's calendar using the **Anthropic Outlook MCP** (preferred on work-machine):

```
mcp__claude_ai_Microsoft_365__outlook_calendar_search  query:"*"  afterDateTime:"DATE"  beforeDateTime:"DATE"  order:"oldest"  limit:25
```
> ⚠️ **MCP returns UTC. Always convert to Barcelona time before using any time:**
> - Summer CEST (Apr–Oct): UTC **+2h** → e.g. `09:30 UTC` = `11:30 BCN`
> - Winter CET (Nov–Mar): UTC **+1h**
> Never write or display an MCP time without converting first.

Fallback if MCP unavailable:
```bash
node "Claude System/Skills/cerebro-calendar/calendar.js" [DATE] --format human
```
> calendar.js already returns Europe/Madrid local time — use as-is, never re-convert.

Filter for 1:1 meetings using these patterns (any match):
- Subject contains: `1:1`, `1 on 1`, `one-on-one`, `[USER] & [Name]`, `[Name] & [USER]`
- Exactly 1 non-[USER] attendee (required, not optional)
- Known recurring 1:1 subjects: `[USER] & [DR1]`, `[USER] & [DR2]`, `1:1 [USER] ↔ [DR3]`, `Weekly Catch Up with [USER]`, `Catch up — [Name]`

Skip: cancelled events (`isCancelled: true`), focus time, all-day events.

For each 1:1 found, note the person's **full name**, **email**, and **meeting time**.

If no 1:1s found: report and stop.

---

## Phase 1 — Per-Person Agents (parallel)

Spawn one agent per person simultaneously. Use `subagent_type: cerebro-1on1-agent`, `model: opus`: the entry is what [USER] reads going into the meeting, and Haiku produced wrong attendees and dates here (5 Oct 2026). Revised 2026-10-22. Each agent is fully self-contained — pass all necessary context in the prompt.

**Agent prompt template (customise per person):**

Before spawning, read `Claude System/Skills/cerebro-1on1-prep/references/agent-prompt-template.md` (the full per-person prompt: Step 1 vault, Granola, Pocket, people-file and email context, the [Manager] override, Step 2 session entry format and header, the Agenda, Prep and Clear and concise check rules, and the return format), customise it per person, and pass it as the agent's prompt.

---

### Shareable agendas, the day before (standing rule from 26 Nov 2026)

Every direct report gets their 1:1 agenda in advance, **the day before the meeting, and never without [USER]'s sign-off.** Coaching commitment from sessions 2 and 3 (an external coach): started with [DR1], extended to all direct reports on 26 Nov.

When prep runs for tomorrow's 1:1s (session review, or daily prep looking at the next day), for each direct report with a 1:1 tomorrow:

1. Draft a short shareable agenda: topics only, a few lines, in [USER]'s voice. Nothing private or confidential: no pay, retention, performance concerns, held-back items or anything from a private `Prep` note. If a topic cannot be shared, leave it out of the draft.
2. Put the draft in the daily note (tomorrow's, or today's if that is where [USER] is looking) under a heading such as `### 1:1 agendas to share (draft, awaiting sign-off)`, one block per person, marked **Draft, not sent**.
3. **Send only after [USER]'s explicit approval in chat.** Then send as a Slack DM via Composio (`SLACK_SEND_MESSAGE` with `markdown_text`, never the Slack MCP, never with a Claude byline), and collapse the draft in the note to one line with the time sent. Routines and unattended runs only draft; they never send.
4. If [USER] has not approved by the time of the meeting, do not send; note it in the daily note.

Candidate-pool people ([Manager]) follow their own rule below: [USER] owns [Manager]'s agenda, so no agenda goes to [Manager] without [USER] picking the topics and approving it.

---

### Candidate-pool people

Some people (currently: **[Manager]**) use a running-agenda candidate pool (`Work/1on1s/[Person] - Running Agenda.md`) instead of ad-hoc topic discovery each session. For these people:

- Never auto-select topics or write the full session entry unattended — not from a local run, not from a cloud routine.
- The per-person agent's job is only to surface the pending candidate list (see Step 1 override above).
- **Selection is always interactive:** present the candidates to [USER] (conversationally or via AskUserQuestion if the list is long), let him pick the 3–4 to raise, then write the session entry (Agenda + Prep, same structure as Step 2) only after he's chosen.
- If this runs unattended (e.g. the cloud daily-prep routine) and [USER] isn't there to pick: don't guess. Write a reminder line in the daily note instead — e.g. "[Manager] 1:1 today — N candidates pending in [[[Manager] - Running Agenda]], review and pick before the meeting" — and leave `Work/1on1s/[Manager].md` untouched until an interactive session prepares it.

### Person-specific instructions files

| Person | Instructions file | Notes |
|--------|-------------------|-------|
| [Manager] | none — use `Work/1on1s/[Manager] - Running Agenda.md` ([USER] picks the topics) | no instructions file exists (checked 13 Nov 2026) |
| [DR1] | `Claude System/Skills/cerebro-1on1-prep/people/dr1.md` | |
| [DR2] | `Claude System/Skills/cerebro-1on1-prep/people/dr2.md` | |
| [DR3] | `Claude System/Skills/cerebro-1on1-prep/people/dr3.md` | |
| [DR4] | `Claude System/Skills/cerebro-1on1-prep/people/dr4.md` | Teams preferred — check before Slack |
| [DR5] | `Claude System/Skills/cerebro-1on1-prep/people/dr5.md` | Teams preferred — check before Slack |
| [DR6] | `Claude System/Skills/cerebro-1on1-prep/people/dr6.md` | Teams preferred — check before Slack |

**Unknown person (ad hoc 1:1):** Universal steps are sufficient. Also search Slack DMs: `from:[firstname.lastname] after:[2-weeks-ago]` and try their name in public channels if no DMs found.

**Monday / Tuesday only:** Check if a [Manager]/[USER]/[DR1] or [Manager]/[DR2]/[USER] meeting happened yesterday — those are rich sources of agenda items for [DR1] and [DR2] 1:1s that week.

---

## Phase 2 — Wrap-Up (sequential, after all agents return)

### Link in Daily Note

Find today's daily note at `Daily/[YYYY-MM-DD].md`. For each 1:1, find the meeting block and add the link if not already there:

```markdown
- 👥 [Name] — [[Work/1on1s/[Name]|→ 1:1 notes & agenda]]
```

If the meeting block doesn't exist in the daily note, add a brief entry at the top of the timeline section.

### Summary

```
## 1:1 Prep Complete — [Date]

- **[Time] — [Person]**: [2–3 key agenda items]
- **[Time] — [Person]**: [2–3 key agenda items]
...

All files updated in Work/1on1s/. Links added to daily note.
```

---

## Notes

- People files in `people/` add sources on top of the universal steps — they don't replace them.
- The Composio `acct` variable: use `getConnectedAccount(client, 'outlook')` to retrieve it before Graph API calls.
