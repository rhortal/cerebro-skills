---
name: cerebro-granola-archiver
description: Archives Granola transcripts, meeting notes, summaries to local vault as permanent backup. Prevents data loss.
version: 0.7.0
---

# Granola Archiver Skill

> **⚠️ Largely superseded.** The `granola-sync` Obsidian plugin (back in use since 2026-08-10, after a 2026-08-06→2026-08-10 stopgap on `granola-api-sync`) auto-syncs both notes and transcripts directly into `Work/Granola/` on every sync — the "extract before it's lost" premise below no longer applies to anything the plugin already covers. Transcripts are archived by copying the file granola-sync already wrote (Step 3c, `scripts/granola-copy-transcript.sh`); the old `granola-append-transcript.sh` local-cache script is retired. `scripts/rename-granola-notes.py` was only needed during the `granola-api-sync` window and isn't run by any skill anymore. Only reach for this skill now for genuinely stale gaps not covered by the vault sync; check `Work/Granola/` directly first. See `Claude System/References/granola.md` for full context.
>
> **Images (2 Nov 2026):** `granola-sync` 3.0.2 also downloads meeting screenshots and photos into `Granola Attachments/<granola_id>/`, committed to git. No archiving step is needed for them; see `Claude System/References/granola.md` → "Image attachments".

## Purpose

Backup Granola summaries, notes, transcripts to Obsidian vault.

**How it works:**
- MCP: metadata & AI summaries only (low cost)
- Transcripts: copied with `cp` from the synced `Work/Granola/*-transcript.md` file, never read (summaries-only rule, 4 Dec 2026). Only if there is no local file, fetch it with the Granola MCP
- No subagents

**Tools:**
- `mcp__claude_ai_Granola__list_meetings` — date range queries
- `mcp__claude_ai_Granola__get_meetings` — summary, attendees, notes
- `scripts/granola-copy-transcript.sh <granola-id> <dest>` — finds the synced note by `granola_id`, copies its `-transcript.md` with `cp`. Exit 0 copied, exit 2 no local transcript
- `get_meeting_transcript` (Granola MCP: `mcp__granola__*` locally, `mcp__claude_ai_Granola__*` in cloud) — **fallback only**, when the script exits 2
- `scripts/granola-append-transcript.sh` — retired (read the encrypted local cache; never use)

---

## Step 1: Identify the Date Range

Determine the week or range to archive:
- **This week / last week**: Use Monday–Friday ISO dates (e.g., 2026-02-23 to 2026-02-27)
- **Custom range**: Any YYYY-MM-DD start/end
- **Limit**: Never archive more than 5 days at a time to protect context window
- **Lookback cap**: Default to no more than 3 months back from today unless [USER] explicitly requests an older date range.

---

## Step 2: Gap Analysis

Call `mcp__claude_ai_Granola__list_meetings` with:
```
time_range: "custom"
custom_start: "<start_date>"
custom_end: "<end_date>"
```

Then check which meetings are already archived:
```bash
ls Work/Meetings/meeting-*.md | sed 's/.*meeting-//' | sed 's/\.md//'
```

Compare the two lists. Identify meetings from Granola **not** present in the vault.

Present the gap report:
Present the gap report in the layout in `Claude System/Skills/cerebro-granola-archiver/references/output-templates.md` → Gap report (Step 2) (totals for the range, already archived, missing, then each missing meeting with ID and date).

Stop here and review with the user if more than 10 are missing. Ask which to prioritise.

---

## Step 3: Archive Missing Meetings

**For each missing meeting** (process in the main context — no subagents needed):

### 3a. Fetch summary and metadata via MCP

Call `mcp__claude_ai_Granola__get_meetings` with the meeting ID to get: title, date, participants, AI summary, and private notes.

### 3a-ii. Detect and recover poor metadata (late-start meetings)

Granola sometimes fails to properly start a recording when a meeting begins late. Symptoms:
- Title is empty, "Untitled", "New Meeting", or a raw timestamp
- Participants list is empty or contains only [USER]

**If any symptom is present, enrich from the calendar:**

Read `Claude System/Skills/cerebro-granola-archiver/references/late-start-metadata-recovery.md` (the calendar lookup, the ±15 min match, the note to add under `## Notes` and the `⚠️ metadata-incomplete` fallback) and follow it.

### 3b. Write the meeting file

Use the Write tool to create `Work/Meetings/meeting-<id>.md`:

Write the file in the layout in `Claude System/Skills/cerebro-granola-archiver/references/output-templates.md` → Meeting file (Step 3b) (frontmatter, title, date, participants, AI Summary verbatim, Notes omitted if empty).

Do NOT include a transcript section. Add a line under the summary: `Transcript: [[meeting-<id>-transcript]]`.

### 3c. Copy the transcript (never read it)

Run (never `cat`, `grep`, `head` or Read the transcript; only copy or move it):

```bash
bash "$CLAUDE_PROJECT_DIR/Claude System/Skills/cerebro-granola-archiver/scripts/granola-copy-transcript.sh" "<granola-id>" "$CLAUDE_PROJECT_DIR/Work/Meetings/meeting-<id>-transcript.md"
```

- **Exit 0:** copied; the script prints only the destination and byte count.
- **Exit 2 (no local note or transcript):** this is the only case where the transcript is fetched: `get_meeting_transcript` through the Granola MCP, written straight to `Work/Meetings/meeting-<id>-transcript.md` without summarising or quoting it.

### 3d. Confirm

```bash
ls -lh "$CLAUDE_PROJECT_DIR/Work/Meetings/meeting-<id>.md" "$CLAUDE_PROJECT_DIR/Work/Meetings/meeting-<id>-transcript.md"
```

Report: `Archived: <title> → meeting-<id>.md`

---

### Batching

You can call `get_meetings` for all meetings in a batch **before** writing any files — this fetches all summaries in one pass. Then write files and run the copy script for each in sequence. Typical batch of 5–7 meetings is fine in a single context.

---

## Step 4: Create Weekly Index

After archiving all meetings for a week, create `Work/Meetings/YYYY-WNN-meetings-index.md`.

**Always verify ISO week number with:**
```bash
node -e "const d=new Date('<YYYY-MM-DD>'); const thu=new Date(d); thu.setDate(d.getDate()+4-(d.getDay()||7)); const y=new Date(thu.getFullYear(),0,1); console.log('W'+Math.ceil(((thu-y)/86400000+1)/7))"
```

Write the index in the layout in `Claude System/Skills/cerebro-granola-archiver/references/output-templates.md` → Weekly index (Step 4) (frontmatter, meetings table, Key Themes, Decisions Made, Open Actions).

---

## Token Efficiency Rules

- **Gap analysis first** — always list before fetching anything
- **Transcripts: copy, never read.** `cp`/`mv` the synced `Work/Granola/*-transcript.md` via `granola-copy-transcript.sh`; never `cat`, `grep` or Read it (summaries-only rule, 4 Dec 2026). Granola MCP `get_meeting_transcript` only when no local file exists
- **No subagents** — summaries are small enough to process in the main context
- **≤5 days per run** — if the gap is larger, ask the user which tranche to do first
- **No double-fetching** — skip meetings already in the vault
- **Copy script for transcripts** — check the exit code and byte count only

---

## Vault Integration

### File Organisation
```
Work/
└── Meetings/
    ├── meeting-<id>.md          # Individual meeting archives
    └── YYYY-WNN-meetings-index.md  # Weekly index
```

### Cross-Referencing
- Link meetings from People profiles: `[[meeting-<id>|<Title>]]`
- Reference in project notes when relevant
- Git auto-backup via cerebro-session-review

### Earliest Available Granola Data
Granola history starts **Jan 19, 2026** (first confirmed meeting).

---

## Troubleshooting

Read `Claude System/Skills/cerebro-granola-archiver/references/troubleshooting.md` (MCP errors and the green-tick re-authentication step; the transcript script failing) and follow it.
