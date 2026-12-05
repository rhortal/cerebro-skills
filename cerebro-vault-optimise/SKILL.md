---
name: cerebro-vault-optimise
description: Monthly vault maintenance — trims context costs, archives stale content, audits skills, config, and content health. Includes the 4Cs health audit (Context, Connections, Capabilities, Cadence). Run monthly or when sessions feel slow.
version: 3.0.0
tags: [cerebro, maintenance, optimisation, audit]
---

# Cerebro Vault Optimise

> **Microsoft 365 approval timeout → Composio:** if any Microsoft 365 MCP call (mail, drafts, calendar, Teams, SharePoint, OneDrive) times out waiting for approval, or the MCP fails, redo it with the Composio CLI. An explicit denial is never routed around, and anything that reaches other people still needs [USER]'s approval in chat first. Details: `Claude System/References/outlook-mcp.md` → "Approval timeout → Composio".

## Usage
```
/cerebro-vault-optimise
```

Run **monthly**. Overdue state is flagged by daily-prep via `last-run.md` in this skill's folder.

## Carried Forward From Last Run (2026-08-05)

**Resolved 2026-09-22.** [USER] wanted stale/irrelevant tracker items caught through the regular daily cadence, not only monthly here — implemented as a weekly **Hot Cache Health Check** in `cerebro-daily-prep`'s Monday Extras (`Claude System/Skills/cerebro-daily-prep/references/monday.md`): live-verifies every `Claude System/Connections.md` row and flags `Work/Strategic Initiatives/*` docs untouched 21+ days (unless self-marked paused). See `Claude System/Hot Caches.md`. Agent C/D below now do a deeper monthly confirmation pass rather than first-detection — don't duplicate the weekly flag logic, just check it's still firing (see Agent D step 1).

**Rule:** never change plugins, MCP servers, or skill structure without [USER]'s explicit confirmation. Everything else executes automatically.

---

## Phase 1: Parallel Agents

Spawn all four simultaneously. `model: haiku` for all four. C and D moved to Sonnet on 2026-10-02 (the earlier Haiku gave false findings); retested 2026-10-08 on Haiku 5.5 vs Sonnet 5.5 and Haiku matched or beat it, so they are back on Haiku (reviewed again 2026-10-22 and kept on Haiku, as the retest showed no quality gain from Sonnet) — rule 8 (verify before acting) still applies. They are `cerebro-obsidian-cli` agents, which are built for note operations, not auditing — so the rules below are mandatory and go into every agent prompt.

**Audit rules (paste into each agent prompt).** Added 2026-10-02 after a run where four agents returned false findings (a "54-day-old" weekly review that was 1 day old, folders with 400+ notes reported as near-empty, skill sections that do not exist):
1. **Evidence or it did not happen.** Every finding states the exact command run and its raw numeric output. No command and number, no finding. Say "not checked" rather than inferring.
2. **File counts are recursive** (`find <dir> -name '*.md' | wc -l`), never `ls | wc -l` on a folder that has subfolders.
3. **Dates come from git or frontmatter, never mtime** (Syncthing touches files): `git log -1 --format=%ad --date=short -- <path>`. "Newest" means `ls -t`, never alphabetical order — vault filenames mix date-first and word-first names.
4. **Quote what you cite.** A skill section finding must give the exact heading and the `grep -n` line it came from; check the section exists in *that* file (`grep -n '^## ' <file>`), do not carry a finding over from a sibling skill.
5. **Recurring tasks sit at `status: done` between cycles.** Any task with a `recurrence:` field is never an archive candidate.
6. **Gitignored is not a hygiene problem.** Run `git check-ignore -v <path>` before flagging `node_modules/` or build output.
7. **Session transcripts are huge (up to 14MB).** List with `ls -t`, never read whole; stream with `python3`, user turns only, truncated.
8. **The controller verifies before acting.** Spot-check at least the top claim in each report with one command of its own before it reaches Phase 2 or the approval list.

### Agent A — Skills & Config

1. `wc -l "Claude System/Skills"/cerebro-*/SKILL.md | sort -rn` — flag skills over 250 lines; for each, list removable sections (illustrative examples, prose restating self-evident commands, duplicated Output/Tips sections).
2. Every SKILL.md must have frontmatter with a real `description` (not just the skill name). Flag violations.
3. Check `.claude/settings.json` (vault) and `~/.claude/settings.json` (global): plugins enabled but unused, `false` entries removable, local/global conflicts. **Report only.**
4. Capabilities cross-check: skills listed in CLAUDE.md but missing from `Claude System/Skills/`, and vice versa.

### Agent B — File Sizes & Index

1. `wc -c "Claude System/Vault Evolution.md"` — over 25 KB, or `## This week` holding entries older than the last Friday → the weekly fold was missed; run the "Vault Evolution weekly fold" step from `cerebro-weekly-review` Phase 4.
2. Daily notes older than 90 days not yet in `../Archives/cerebro-work/Daily/` — list them.
3. `wc -l ~/.claude-team/projects/-Users-your-username-Documents-Obsidian-Cerebro/memory/MEMORY.md` — over 80 → identify stale/mergeable memory entries (resolved bugs, past events, entries duplicating CLAUDE.md).
4. `wc -l CLAUDE.md` — over 250 → flag sections for consolidation (report only).
5. `Work/Work Index.md`: every major `Work/` subfolder has a query; no orphan queries for deleted folders.
6. **Vault hygiene:** flag any `node_modules/`, app builds, or non-note code directories inside the vault (code belongs in `~/Development/`), and any `Work/` folder with ≤2 files as a merge candidate.

### Agent C — Content Health

Report only; include last-modified date and recommended action per item.

- `Work/People/` profiles with no entry in 30+ days
- 1:1 running agendas: Pending items 60+ days old (raise or drop — [USER] decides)
- `Work/Tasks/`: active tasks untouched 60+ days; done tasks not archived
- `Work/Projects/` and `Work/Strategic Initiatives/`: no activity in 90+ days → archive candidates
- `Work/Teams/` stale 30+ days; `Work/Vendors/` stale 180+ days
- `Claude System/Watchlist.md` items with no update in 90+ days
- `Claude System/User Profile.md` and `Connections.md` — flag if stale (30/90 days)
- `Work/Reading List.md`: unchecked items 60+ days old → auto-archive candidates

### Agent D — Cadence & Connections (4Cs health)

1. **Connections:** read `Claude System/Connections.md`; flag tools last verified 8+ days ago (the weekly Monday check should keep every row inside a week — a gap past that means the Monday step didn't run or a tool is actually failing, not just informational staleness). On work-machine, Outlook MCP should be primary — flag if recorded as unavailable.
2. **Cadence:** last daily note (today/yesterday = healthy); last weekly review (within 8 days); newest `Work/Granola/` file (≤3 days); unprocessed `@Cerebro` markers (`grep -rn "@[Cc]erebro" . --include="*.md" --exclude-dir=".git" --exclude-dir="Claude System"`); pending items in `Stuff.md`.
3. **Sessions:** read the 5 most recent transcripts under `~/.claude-team/projects/-Users-your-username-Documents-Obsidian-Cerebro/` — surface repeated friction, failed skills, corrections [USER] had to repeat, and memory gaps.

---

## Phase 2: Automated Fixes (no confirmation)

Report each change made.

- **Trim flagged skills** — remove identified sections only; never restructure workflow steps.
- **Vault Evolution over 25 KB or a missed weekly fold** — run the weekly fold (`cerebro-weekly-review` Phase 4); tighten Standing lessons and Open threads rather than archiving them.
- **Archive old daily notes** — move to `../Archives/cerebro-work/Daily/`.
- **Memory trim** — remove/merge duplicates, superseded entries, resolved one-offs; update MEMORY.md index.
- **Reading List** — move 60+ day unchecked items to an `## Archive` section.
- **Session-derived auto-fixes** — memory gaps → new memory entries; stale facts in skill files → correct in place.

---

## Phase 3: Changes Requiring Approval

Present one consolidated checklist: config changes, skill restructures, new skill candidates, content-health decisions (archive/update/drop per item), Work Index changes, folder merges.

Reply format: "yes all", "yes [item]", or "skip [item]". Apply only what is confirmed.

---

## Phase 4: Wrap Up

1. Update `Claude System/Skills/cerebro-vault-optimise/last-run.md`: `last_run: YYYY-MM-DD`.
2. Add a Vault Evolution entry under `## This week` (caveman style — short).
3. Check each tracked submodule (`cerebro-work/Claude System/Skills/frontend-slides`, `cerebro-work/Claude System/Skills/humanizer`, `cerebro-writing/Claude System/Skills/humanizer`) for freshness: `cd` into each, `git fetch origin main`, compare HEAD vs `origin/main`. If behind: report commits behind and one-line summary, fast-forward with `git merge --ff-only origin/main`, stage the updated gitlink from parent repo. Include all updates in the normal commit.
4. Commit via `/cerebro-commit`.
