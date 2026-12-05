---
name: cerebro-workload
description: >
  Reconstruct and review how [USER]'s working time was actually spent across his
  strategic initiatives, and produce an Excel timesheet that allocates ~40 hours per
  week to specific projects. Use this skill whenever [USER] wants a workload review,
  a time-allocation breakdown, an "effort by project" view, to figure out "where my time
  went", to allocate/justify hours (e.g. for CapEx or board reporting), or to build a
  weekly timesheet. Pulls from Outlook calendar (MCP), Granola meeting notes, Pocket
  recordings, Teams, Slack, and Claude Code logs. Always separates work time from
  personal time.
---

# Cerebro Workload Review

> **Microsoft 365 approval timeout → Composio:** if any Microsoft 365 MCP call (mail, drafts, calendar, Teams, SharePoint, OneDrive) times out waiting for approval, or the MCP fails, redo it with the Composio CLI. An explicit denial is never routed around, and anything that reaches other people still needs [USER]'s approval in chat first. Details: `Claude System/References/outlook-mcp.md` → "Approval timeout → Composio".

Reconstruct where [USER]'s working hours went across his strategic initiatives and deliver
an Excel timesheet (hours per initiative per week, with totals and % of time).

**Work machine only (work-machine).** Verify before proceeding:
```bash
scutil --get LocalHostName 2>/dev/null || hostname
```

The core idea: **meeting time is factual** (read it from the calendar), while **focus /
deep-work time is estimated** from Granola, Pocket, Teams, Slack, and Claude Code signals,
then **reconciled** so each week totals a realistic number of worked hours. This avoids
double-counting when agent work or builds run concurrently with meetings.

## Clarification phase

Before gathering data, confirm with [USER] (one quick round):

1. **Period** — which weeks? (e.g. last 4 weeks, a specific month, since last quarter). Note
   holidays or travel (conferences, trips abroad, etc.).
2. **Deliverable** — Excel timesheet (default), or a chat summary.
3. **Initiative taxonomy** — see below for how to load and present it.
4. **Weekly target** — default 40h; [USER] can override (e.g. 45h for crunch periods).
5. **Personal time handling** — exclude entirely (default). Only surface personal items if
   [USER] specifically asks; keep them on a clearly separate line, never blended into work.

## Initiative taxonomy

The taxonomy lives in **`.claude/skills/cerebro-workload/data/taxonomy.md`** and is updated
after each run. Never use a hardcoded list.

### Loading the taxonomy and OKRs

Load both in parallel: `cat ".claude/skills/cerebro-workload/data/taxonomy.md"` and [USER]'s OKRs section. Hold OKRs in context (Step 5 alignment); do not present unless asked. Ask [USER]: (a) Use as-is, (b) Edit inline, or (c) Re-infer from sources. If file missing, treat as (c). After confirmation, write final table back to `data/taxonomy.md` with updated timestamps and a row in the Re-inference log.

---

## Taxonomy inference procedure (option c)

Run when [USER] asks or `data/taxonomy.md` doesn't exist. Discover recurring commitments across 5 sources (vault folders, calendar recurring meetings, Slack channels, Notion, Granola clusters). See **Inference Checklist** below for the full procedure. Synthesise into 6–10 initiative lines with merging rules (consolidate related items, keep overhead as one line, drop archived unless period overlaps, always include "Other/Admin"), then present to [USER] for confirmation.

### Inference Checklist

Read `Claude System/Skills/cerebro-workload/references/taxonomy-inference-checklist.md` (the five-source checklist, then writing to `data/taxonomy.md` and confirming with [USER] before data gathering) and follow it.

## Step 1 — Gather time signals (parallel where possible)

### Calendar (meeting hours — factual)

Use **Anthropic Outlook MCP** (preferred on work-machine):
```
mcp__claude_ai_Microsoft_365__outlook_calendar_search
  query: "*"
  afterDateTime: "START_DATE"
  beforeDateTime: "END_DATE"
  order: "oldest"
  limit: 100
```
⚠️ MCP returns UTC. Summer CEST (Apr–Oct): UTC+2. Winter CET (Nov–Mar): UTC+1.
Convert every time before classifying. Fallback:
```bash
node "Claude System/Skills/cerebro-calendar/calendar.js" --date DATE --format json
```
(calendar.js returns Europe/Madrid local time — use as-is.)

Classify each event: work or personal. Exclude: Focus Time blocks, "WFH? Tell <assistant>",
"Review tasks", Lunch (Viva Insights), personal appointments. Mark leave/travel days —
reduce that week's target accordingly.

### Granola (meeting content + action items)

Primary source for what was actually discussed and decided. Scope to the review period:
```bash
START=YYYY-MM-DD
END=YYYY-MM-DD
ls Work/Granola/ | grep -v transcript | while read f; do
  fdate=$(echo "$f" | cut -c1-10)
  [[ "$fdate" >= "$START" && "$fdate" <= "$END" ]] && echo "$f"
done
```
Read each file. Extract initiative signals (what projects were touched, decisions made,
actions assigned). Use as weighting signal for focus allocation — not countable hours.

Respect the 3-month lookback limit: do not go further back than 3 months unless [USER]
explicitly asks.

### Pocket (recorded meetings — same date range as Granola)

```bash
find Work/Pocket/Conversations -mindepth 1 -maxdepth 1 -type d | while read d; do
  ddate=$(basename "$d")
  [[ "$ddate" >= "$START" && "$ddate" <= "$END" ]] && ls "$d"
done
```
For each recording: read `summary.md` and `action-items.md` (skip `transcript.md`).
Same signal purpose as Granola.

### Teams (effort signal)

Use Anthropic Microsoft 365 MCP:
```
mcp__claude_ai_Microsoft_365__chat_message_search
  query: "*"
  afterDateTime: "START_DATE"
  limit: 50
```
Filter out messages from [USER]. Topics and thread counts → initiative weighting.
Fallback: `node "Claude System/Skills/cerebro-composio/teams.js" --since START_DATE --format human`

### Slack (effort signal)

```
slack_search_public_and_private  query:"from:<@YOUR_SLACK_USER_ID> after:START_DATE"  limit:25
```
Topics [USER] posted about → initiative weighting.

### Claude Code logs (measured build time)

Read `Claude System/Skills/cerebro-workload/references/claude-code-logs.md` (where the logs are, how to sum and bucket session time, how to classify sessions by `role: "user"` content, and why the result is only a floor) and follow it.

## Step 2 — Define initiative lines

Use the confirmed taxonomy from `data/taxonomy.md` (loaded and agreed in the clarification
phase). ~6–10 lines. Each meeting gets assigned to exactly one line using the "Typical
signals" column as the classification guide.

## Step 3 — Build two matrices (initiative × week)

- **Meeting hours** — summed from calendar (factual, exclusive)
- **Focus / deep-work hours** — estimated from Granola/Pocket/Teams/Slack signals, floored by
  Claude Code measured time where available

## Step 4 — Concurrency reconciliation

1. Compute each week's meeting total (fixed)
2. `room = weekly_target - meeting_total`
3. Scale that week's focus column: `new_focus = focus × (room / sum_focus_that_week)`
4. Result: weeks total ≈ target, relative initiative shares preserved

The bundled `scripts/build_timesheet.py` does this automatically when
`scale_focus_to_target: true` (the default).

## Step 5 — OKR alignment analysis

Before building the Excel, produce a concise OKR alignment section to present in chat.

### Load [USER]'s OKRs

Read the [ROLE] section only (stop at the first direct-report heading):

```bash
# Extract [USER]'s section (lines 1 through first "## [[Work/People" heading)
awk '/^## \[\[Work\/People/{ exit } { print }' \
  "Work/Goals/2026/OKRs 2026 — [USER] and Direct Reports.md"
```

[USER] has **5 objectives** (O1–O5). Each has 3–4 key results with a target quarter.

### Map initiatives → OKRs

Use the **Primary OKRs** column in `data/taxonomy.md` to assign each initiative's total
hours (meeting + focus) to one or more OKRs. When an initiative maps to two OKRs, split
the hours 50/50 unless the period's Granola content suggests a different weighting.

### Produce the alignment table

Before presenting the alignment in chat, read `Claude System/Skills/cerebro-workload/references/okr-alignment-output.md` (the table, the Signal logic and the 3–5 observations) and follow it.

---

## Step 6 — Produce the Excel timesheet

Build the config.json from the matrices, then run:

Read `Claude System/Skills/cerebro-workload/references/excel-build.md` (the venv and `build_timesheet.py` commands, the output path and the four sheets) and run it.

## Step 7 — Offer weekly auto-refresh (optional)

If [USER] wants this to stay current: offer to create a scheduled task that rebuilds the
trailing 8-week window each Monday morning. The scheduled prompt must be self-contained
(list sources, initiatives, reconciliation rule, output path, build steps). Confirm before
creating any trigger.

## Step 8 — Compliance system (optional)

Not currently applicable. Skip unless [USER] asks.

## Guardrails

- Only [USER]'s own time data — never aggregate colleagues' personal data
- Personal items never count as work hours — exclude by default; only surface if asked
- When reading email/chat, use subjects/topics as a weighting signal only — never quote or
  store message bodies
- Focus-hour splits are **informed estimates**, not tracked time — say so in the output
- Meeting hours are factual — make the distinction visible in the workbook
- Methodology sheet must document sources and caveats so numbers can be audited

See `references/methodology.md` for calendar-parsing, Claude Code timestamp, and
reconciliation details.
