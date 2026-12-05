# Daily Prep — Monday-only steps

Loaded from `SKILL.md` on Mondays only. Text moved verbatim from SKILL.md (13 Nov 2026).

## Slack channel discovery (Monday only)

   **Monday only — channel discovery:** Run two searches (`from:<@YOUR_SLACK_USER_ID>` and `to:me` both `after:LAST_MONDAY`, limit 20). Extract active channels and update the table in `Claude System/References/slack-mcp.md`, not a local copy.

## Meeting Candidates Scan — Performance Tracker, pre-meeting phase (Mondays only)

**Monday only — Performance Tracker, pre-meeting phase:** if today is Monday, run `cerebro-performance-tracker`'s Pre-Meeting Phase now — drafts tomorrow's (Tuesday's) Performance & Financial Review agenda in Notion from the running-agenda tracker and posts to Slack asking for content ahead of the call, giving the team a day's notice (same cadence as the Wednesday Main Topic poll ahead of Thursday's meetings). Skip entirely on any other day.

## Monday Extras

**If the cloud routine already ran today** (since 2026-11-01 it does the Monday jobs too): the archive is done, so skip it; for the Hot Cache Health Check verify only the Connections rows the cloud left (QMD, Obsidian, TypeWhisper, Zoho People, GitHub via Composio, Evaluate) and skip the initiative scan if today's note already has it; and finish the drafted `📬 Product Digest` through its skill's "cloud draft" section instead of regenerating them.

- Archive notes older than today — run synchronously (NOT in background) and confirm each move:
  **Before archiving (added 2026-11-09):** if a note being moved holds a draft [USER] hasn't posted or dismissed (e.g. `### 🏆 Wins` marked drafted or not posted), copy that section into today's note first under `### 🏆 Wins (held from <day>)`. Never leave a pending draft only in `Archives/`, which is outside the vault and invisible to [USER].
  ```bash
  ARCHIVE_DIR="~/Documents/Obsidian/Cerebro/Archives/cerebro-work/Daily"
  mkdir -p "$ARCHIVE_DIR"
  for f in ~/Documents/Obsidian/Cerebro/cerebro-work/Daily/*.md; do
    fname=$(basename "$f"); fdate="${fname%.md}"
    if [[ "$fdate" < "DATE" && "$fdate" =~ ^[0-9]{4}-[0-9]{2}-[0-9]{2}$ ]]; then
      mv "$f" "$ARCHIVE_DIR/" && echo "Archived: $fname"
    fi
  done
  echo "Archive complete"
  ```
- Slack channel discovery (see Comms — main thread)
- Run `/cerebro-product-digest` — generate product@ mailbox digest, insert the digest under `### 📬 Product Digest` and the actions under `### 🎯 Product Mailbox Actions`. Wait for approval before posting the digest to \#product-management; actions become Outlook drafts, never Slack.
- Run `/cerebro-open-surgery` — post Monday reminder to #product-barcelona if block exists.
- **Hot Cache Health Check** (added 2026-09-22, closes the parked item from `/cerebro-vault-optimise`'s 2026-08-05 run — see `Claude System/Hot Caches.md`). Runs weekly here rather than only at the monthly vault-optimise pass, since several caches were found silently stale for 4+ weeks between passes:
  1. **Connections verification** — for each row in `Claude System/Connections.md`, do the lightest live call that proves the connection still works (a small search/list/status call via its listed mechanism — MCP first, Composio CLI fallback). Update that row's `Last verified` to today on success; on failure, leave the date and flag it in today's reminders instead (`- [ ] [Tool] connection failing — see Connections.md`). **Zoho People (local Monday run only, added 2026-12-01 — it needs Chrome, so the cloud routine never does it):** open `https://people.zoho.com/yourorg/zp#performance/myreview/goals` in Chrome with the profile recorded for this computer in `Claude System/References/chrome-browser.md` (registry: work-machine → `Profile 12`), never a bare `open`: `open -na "Google Chrome" --args --profile-directory="<Profile dir>" "<url>"`. Then use `mcp__claude-in-chrome__*` (`tabs_context_mcp`, `read_page` or `get_page_text`) to confirm the page loads signed in ([USER]'s Zoho People page, not a sign-in page). On success set row 10's `Last verified` in `Claude System/Connections.md` to today. If Zoho shows a sign-in page, never enter credentials: leave the date and add `- [ ] Zoho People signed out — sign in in Chrome, see Connections.md` to today's reminders. If Chrome or the extension is unavailable, write "not tested" rather than silently passing. Report one line: `Connections: N/11 verified, [any failures].`
  2. **Strategic Initiative staleness scan** — for every canonical initiative doc (`Work/Strategic Initiatives/*/Plan.md`, `*/README.md`, or `*/[Name] - Overview.md` — whichever exists per folder), check `git log -1 --format=%ad --date=short -- "<file>"`. Flag any untouched 21+ days as a checkbox reminder: `- [ ] [[initiative doc]] — no update in [N] days, worth a reconciliation pass?` **Exception:** skip a flag if the doc's own content already states it's deliberately paused/stalled (e.g. "Stalled since kickoff" in AI Strategy in Technology's Plan.md) — that's a status, not a gap. Cap at 3 flagged items to avoid crowding the reminders section; if more than 3 qualify, pick the 3 most likely to have missed real activity (cross-check folder-name keywords against the last 2 weeks of Granola/Daily notes — most keyword hits and stale = highest priority) and note `+N more stale, see Hot Caches audit` for the rest.
