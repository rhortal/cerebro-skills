---
name: cerebro-weekly-review
description: Use when the user asks to generate the weekly review, Actions & Insights, or Urgent Tasks documents. Runs on Fridays only.
version: 2.0.0
tags: [cerebro, weekly, review, granola]
---

# Cerebro Weekly Review

**Template gaps:** if a document this skill writes is missing a section it needs, add the section and log the gap (`Claude System/References/skill-boilerplate.md` → Template Gaps). Never change a shared template unprompted.

## Usage
```
/cerebro-weekly-review
```

Runs on **Fridays only** (or with explicit override from [USER]).

---

## Architecture: Parallel Phases

The weekly review runs in **four phases**. Phase 1 gathers all source material in parallel. Phase 2 synthesises the two primary documents. Phase 3 produces parallel deliverables from the synthesis. Phase 4 wraps up.

```
Phase 0: Initialise (sequential — day check, week numbers, prerequisites)
    ↓
Phase 1: [Meetings Agent] [Context Agent]  ← parallel
    ↓
Phase 2: Actions & Insights (WXX) + Urgent Tasks (WXX+1)  (sequential — synthesis)
    ↓
Phase 3: [Narrative Agent] [Newsletter Agent]  ← parallel
    ↓
Phase 4: Content Harvest → Index → Commit  (sequential)
```

---

## Phase 0: Initialise

### Day Check

```bash
date "+%A"
```

If not Friday: confirm with [USER] before proceeding. Log the override.

### Week Numbers

```bash
date "+%Y-W%V"                    # current week (WXX)
date -v+7d "+%Y-W%V"              # next week (WXX+1)
date "+%Y"                        # year for index
```

Zero-pad all week numbers: W06 not W6.

### Determine Date Range

See `Claude System/References/date-handling.md#canonical-mondayfriday-of-week` for the BSD-`date`-safe computation (`$MONDAY` / `$FRIDAY`).

### Check Prerequisites

Before spawning Phase 1 agents, verify (reuse `$MONDAY`/`$FRIDAY` from above — don't recompute):

```bash
command ls Work/Granola/ | grep -v transcript | awk -v mon="$MONDAY" -v fri="$FRIDAY" 'substr($0,1,10) >= mon && substr($0,1,10) <= fri'
```

Also check that `Work/Weekly Reviews/` exists. If missing files or Granola notes are sparse, note it but continue.

Two more filename-comparison gotchas — see `Claude System/References/date-handling.md#comparing-filenames-against-a-date-range`.

---

## Phase 1: Parallel Agents

Spawn all three agents simultaneously. Use `model: sonnet` for every agent: they extract action items, wins and carry-overs across the whole week. Revised 2026-10-22.

---

### Agent A — Meetings Agent

**Returns:** all Granola + Pocket notes from this week, extracted action items, [Manager] candidates, wins, reading list links

**Granola and Pocket are equivalent sources. Always check both.**

**Steps:**

1. Find all Granola notes from this week (Mon–Fri) — reuse `$MONDAY`/`$FRIDAY` from Phase 0 if already computed this run; otherwise compute per Phase 0's "Determine Date Range" gotcha (BSD `date` can't chain two `-v` offsets):
   ```bash
   command ls Work/Granola/ | grep -v transcript | \
     awk -v mon="$MONDAY" -v fri="$FRIDAY" 'substr($0,1,10) >= mon && substr($0,1,10) <= fri'
   ```
   Read **all** returned files (notes only — never `-transcript.md` files).

2. Find all Pocket recordings from this week:
   ```bash
   find Work/Pocket/Conversations -mindepth 1 -maxdepth 1 -type d | while read d; do
     ddate=$(basename "$d")
     [[ "$ddate" >= "$MONDAY" && "$ddate" <= "$FRIDAY" ]] && ls "$d" | while read title; do
       echo "$d/$title"
     done
   done
   ```
   For each folder: read `summary.md` and `action-items.md`. Skip `transcript.md`.

3. From each Granola note and Pocket recording extract:
   - **Decisions made** — explicit and implied
   - **Action items** — owner, what, by when
   - **[Manager] agenda candidates** — strategic, cross-functional, resource requests, risks
   - **Wins** — specific people + achievements
   - **Key metrics/numbers** mentioned
   - **Reading list candidates** — articles, papers, books, or URLs referenced as worth reading. Only include genuinely substantive items — not incidental mentions.

4. **Append reading list candidates** per `Claude System/References/skill-boilerplate.md#reading-list-append-format` (source tag: `Granola/Pocket, DATE`).

**Output:**
```
MEETINGS AGENT:
- Granola notes read: [count]
- Pocket recordings read: [count]
- Decisions: [list]
- Action items: [list with owners]
- [Manager] candidates: [list / none]
- Wins: [list / none]
- Metrics: [numbers mentioned]
- Reading list: [N items added / none]
```

---

### Agent B — Context Agent

**Returns:** previous Urgent Tasks (carry-overs), last week's A&I, previous weekly review link

**Steps:**

1. Read `Work/Weekly Reviews/Urgent Tasks (WXX-1).md` (last week's Urgent Tasks):
   - Extract all unchecked `[ ]` items — these are carry-overs
   - Note items marked done `[x]`

2. Read `Work/Weekly Reviews/Actions & Insights (WXX-1).md` if it exists — context for this week's synthesis.

3. Read `Work/Weekly Reviews/Weekly Reviews Index.md` — identify last entry for correct links.

**Output:**
```
CONTEXT AGENT:
- Previous UT carry-overs: [list of unchecked items]
- Previous UT completed: [list]
- Previous A&I themes: [brief summary]
- Last index entry: [week + date]
```

---


## Phase 2: Synthesis (Sequential)

Run after all Phase 1 agents complete. Use Meetings Agent + Context Agent outputs.

### Generate Actions & Insights (WXX)

File: `Work/Weekly Reviews/Actions & Insights (WXX).md`

Before writing the file, read `Claude System/Skills/cerebro-weekly-review/references/actions-insights-template.md` (the frontmatter and section layout) and write to it.

**Rules:** Under 40 lines. One-liners only in Key Insights. No paragraphs. No sub-headings inside sections.

### Generate Urgent Tasks (WXX+1)

File: `Work/Weekly Reviews/Urgent Tasks (WXX+1).md`

Before writing the file, read `Claude System/Skills/cerebro-weekly-review/references/urgent-tasks-template.md` (the frontmatter and section layout) and write to it.

**Rules:** Every item has a named owner. Vague items ("follow up on X") are forbidden — who, what, by when. Carry-overs explicitly marked.

---

## Phase 3: Parallel Deliverables

Spawn three agents simultaneously after Phase 2 completes. Agent E (Narrative) uses `model: opus`: it writes the long-form review [USER] reads and shares. The others use `model: sonnet` (summarising). Revised 2026-10-22.

---

### Agent E — Narrative Agent

**Returns:** full narrative review document

**File:** `Work/Weekly Reviews/YYYY-WXX (Mon-Fri).md`

Before writing the narrative, read `Claude System/Skills/cerebro-weekly-review/references/narrative-template.md` (the full document layout, including the People CRM Sweep steps that run before the document is written, the Wins & Celebrations table and the Related links) and write to it.

**Rules:** Executive Summary written last. Insights = analysis, not summary. Tone: direct, analytical. Not a press release.

---

### Agent F — Newsletter Agent (Work + Friday only)

Invoke `cerebro-newsletter-summary`. It reads `newsletters@company.com` since last run (max 7 days) and writes to `Work/Newsletters/YYYY-WXX.md`.

Surface as: `📰 Newsletters: X newsletters summarised → Work/Newsletters/YYYY-WXX.md`

Skip silently if already run today or nothing new found.

---


## Phase 4: Sequential Wrap-Up

Run after Phase 3 completes.

### Backlog Nudge

Quick weekly check on two running queues — flag stale items for [USER]'s attention, no auto-changes.

1. **Focus Work Queue** (`Work/Focus Work Queue.md`) — read all unchecked `[ ]` items in the Backlog. Flag any that have been there for 2+ weeks (no date = assume stale if below the most recent datable item). Surface as: _"Focus queue: X items — oldest: [item]. Still relevant?"_

2. **Reading List** (`Work/Reading List.md`) — read all unchecked `[ ]` items in the Queue section. Flag any that have been there since before last week's review. Surface as: _"Reading list: X unchecked items. Want to drop any before next week?"_

Include both in the weekly review summary output. If both are clear, skip silently.

---

### Content Harvest

Seed cerebro-writing's Content Queue with insights from this week's work.

1. **Pick best LinkedIn atom** from A&I Key Insights — counter-intuitive, grounded, 3 sentences. Format: hook → evidence → implication.

2. **Scan Narrative Insights & Wins** for additional seeds. Good candidates: decisions against conventional wisdom, interesting wins, frameworks tested in practice.

3. **Append seeds to** cerebro-writing `Writing/Thought Challenger/Content Queue.md` as a new `## 🟡 Needs Shaping (WXX harvest — YYYY-MM-DD)` section, placed above the previous week's harvest section. One bullet per seed: angle + source note.

---

### Tracked Submodules Freshness Check

Check each tracked git submodule in `cerebro-work/Claude System/Skills/` for updates: `cerebro-composio` ([USER]'s own private repo), `frontend-slides`, `humanizer` and `openrouter-skills`. (`cerebro-writing/Claude System/Skills/humanizer` is a symlink to the cerebro-work copy, not a submodule; skip it. The mock-tests video submodule is not initialised; skip it.) Cross-check the list against `.gitmodules` at the monorepo root and flag any submodule there that this list misses.

For each submodule:

1. Fetch the latest from origin: `cd "[vault]/Claude System/Skills/[submodule]" && git fetch origin main`. For `cerebro-composio`, first make sure it is on `main` (`git checkout main`), since an update can leave it on a detached HEAD (`Rules and Conventions.md` → Editing the `cerebro-composio` skill).

2. Compare local HEAD to `origin/main`:
   - **If up to date:** surface _"[submodule] submodule: up to date."_ — continue to next.
   - **If behind:** report how many commits behind (`git rev-list --count HEAD..origin/main`), summarise changes in one line (`git log --oneline HEAD..origin/main | head -1`), then fast-forward: `git merge --ff-only origin/main`. Stage the updated gitlink in the parent repo: `git add "Claude System/Skills/[submodule]"` from the vault root.
   - **If ahead or diverged** (local commits not on origin, likely only `cerebro-composio`): don't merge. Surface _"[submodule] has unpushed local commits"_ for [USER] to push from inside the submodule first.

3. All updates will be included in the normal end-of-review commit via `/cerebro-commit` — do not make separate commits.

---

### Update Weekly Reviews Index

Read `Work/Weekly Reviews/Weekly Reviews Index.md`. Prepend at top of current year's section:

Before prepending the entry, read `Claude System/Skills/cerebro-weekly-review/references/index-entry-template.md` (the entry layout) and use it.

If no current year section: add `## YYYY` above previous year.

---

### Vault Evolution weekly fold

Files: `Claude System/Vault Evolution.md` (summary, in the vault) and `../Archives/cerebro-work/Claude System/Vault Evolution - log.md` (verbatim log, outside the vault; path from the vault root).

1. **Move entries.** Cut every dated entry under `## This week` and insert them verbatim at the top of the log, directly above its newest entry (keep their order, newest first). Do not edit their text. Check each moved heading now appears in the log (`/usr/bin/grep -F` per heading).
2. **Fold lessons.** For each moved entry, decide whether it changes how the vault works or holds a durable lesson:
   - system change → update the matching `## Current shape` bullet (keep pointers to the authoritative file, don't restate rules);
   - durable lesson → one line under the right `## Standing lessons` theme: lesson, origin date in brackets, pointer if it lives elsewhere. Merge with an existing bullet rather than adding a near-duplicate; if it reverses an older lesson, rewrite that bullet to the current truth;
   - something started or flagged but not finished → one line under `## Open threads` with date and file.
3. **Close threads.** Check each `## Open threads` line against live state (the note it points to, `Persistent Reminders.md`, `Watchlist.md`, `Work/Tasks/` `status: active`); remove resolved ones. Don't list items already tracked there, except in the single "tracked elsewhere" line.
4. **Empty `## This week`**, leaving only its one-line explainer.
5. Keep the summary under 25 KB (`wc -c`). Surface a one-line result: entries moved, lessons added or updated, threads opened or closed.

---

## Verification Checklist

- [ ] Day check passed (or [USER] confirmed override)
- [ ] Week numbers zero-padded (W06 not W6)
- [ ] All Granola notes for the week read (notes only — no transcripts)
- [ ] Previous Urgent Tasks carry-overs included in new UT
- [ ] `Work/Weekly Reviews/Actions & Insights (WXX).md` — punchy, under 40 lines
- [ ] `Work/Weekly Reviews/Urgent Tasks (WXX+1).md` — specific, named owners, by-when dates
- [ ] `Work/Weekly Reviews/YYYY-WXX (Mon-Fri).md` — full narrative with Wins & Celebrations
- [ ] All files have correct frontmatter and cross-links
- [ ] Content seeds added to cerebro-writing Content Queue
- [ ] Newsletter summary complete (or skipped)
- [ ] `Weekly Reviews Index.md` updated — new entry at top
- [ ] Vault Evolution weekly fold done: `## This week` entries moved verbatim to the top of `Vault Evolution - log.md` (headings grep-checked), lessons folded into Current shape / Standing lessons / Open threads, resolved threads closed, `## This week` empty, summary under 25 KB

---

## Common Mistakes

- **A&I too long** — strip to one-liners; move analysis depth to narrative
- **Urgent Tasks vague** — always include who, what, by when; carry-overs required
- **Insights vs summaries** — insights = analysis (what does it mean), not what happened
- **Phase 3 timing** — narrative, newsletter, WordPress run in parallel
