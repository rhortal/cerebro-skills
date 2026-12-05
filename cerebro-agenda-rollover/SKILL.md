---
name: cerebro-agenda-rollover
description: Wednesday content pre-fill phase drafts [USER]'s own sections (PTLT Metrics pulse callout, TMM AOB list) directly into next-day's already-created Notion pages, one day ahead. Thursday morning phase surfaces candidate topics from the Running Agenda trackers into the daily note ahead of the Technology Management Meeting (10:00) and Product & Tech Leadership Team (11:00). Thursday post-meeting phase creates next week's Notion agenda pages, carrying forward unresolved items and open actions, and notifies the relevant Slack channel. Minutes and actions for the day are written by cerebro-thursday-minutes, which runs first.
version: 1.5.0
tags: [cerebro, meetings, agenda, minutes, notion, wednesday, thursday]
model: sonnet  # judgement work: decides what carries forward and drafts agenda content
---

# Cerebro Agenda Rollover

**Template gaps:** if a document this skill writes is missing a section it needs, add the section and log the gap (`Claude System/References/skill-boilerplate.md` → Template Gaps). Never change a shared template unprompted.

Four phases, called from different parent ceremonies. **Check the day of week first** (`date +%A`) — skip entirely if it doesn't match the phase.

## Content Pre-fill Phase (called from `cerebro-lunch-check` / `-cloud`, Wednesday only)

Next Thursday's Notion pages already exist (created a week ago by the Rollover Phase below) but [USER]'s own sections in them sit empty or stale until he fills them live in the room. This phase pre-fills them a day ahead, same cadence as the Main Topic Candidates step right next to it, so he walks in with a draft already there instead of writing it live.

**Scope — only [USER]'s own content, never anyone else's:**
- **Product & Tech Leadership Team page** (`notion:` URL in `Work/Meetings/Running Agendas/Product and Tech Leadership - Running Agenda.md`): the blue 👑 "Metrics pulse" callout mentioning [USER] (`user://<ID>`) — draft a one-line pulse from this week's strongest item in that tracker's Ongoing Initiatives/Pending Candidates (same selection the Main Topic step already makes — reuse it, don't re-derive separately).
- **Technology Management Meeting page** (`notion:` URL in `Work/Meetings/Running Agendas/Technology Management Meeting - Running Agenda.md`): the AOB list, which [USER] owns as chair — refresh it against that tracker's Pending Candidates: drop items already resolved/carried into Decisions, add genuinely new ones from this week's scan (e.g. a fresh incident/crash flagged that morning).

Steps:
1. `notion-fetch` both pages (URLs from the trackers' frontmatter `notion:` field — these point at *next* Thursday's page once the Rollover Phase below has run).
2. Idempotency: if [USER]'s Metrics pulse callout already has non-empty content, or the AOB list already reflects this week's items, skip — don't overwrite something he's already started editing himself.
3. `notion-update-page` (or equivalent) to fill just those two blocks — leave every other person's section, the Main Topic block, Decisions tracker, and Pending items untouched.
4. Note in the daily note (near the existing Main Topic Candidates subsection) that the pre-fill ran, with a one-line summary of what was added, so [USER] sees it without opening Notion.

This is draft content on his own sections — safe to auto-fill since he can edit or ignore it live; it is not a decision or commitment on his behalf.

## Morning Phase (called from `cerebro-daily-prep` / `-cloud`, Thursday only)

1. Read `Work/Meetings/Running Agendas/Technology Management Meeting - Running Agenda.md` and `Work/Meetings/Running Agendas/Product and Tech Leadership - Running Agenda.md`.
2. Select the strongest 2-4 candidates per tracker — same bar as a manual review: would this actually change what gets discussed, not just "is it tech-related."
3. Add to today's daily note under `### 📋 Agenda Watch`, one line per meeting:
   ```
   - [Technology Management Meeting — draft agenda (Notion)](<notion url from tracker frontmatter>) — N candidates surfaced, see [[Work/Meetings/Running Agendas/Technology Management Meeting - Running Agenda]].
   - [Product and Tech Leadership Team — agenda (Notion)](<notion url from tracker frontmatter>) — N candidates surfaced, see [[Work/Meetings/Running Agendas/Product and Tech Leadership - Running Agenda]].
   ```
4. **Main Topic — retired from this phase (2026-08-06).** P&T Leadership's Main Topic is no longer decided live in the room or surfaced here. It's now sourced the day before: `cerebro-lunch-check`'s Wednesday step posts candidate themes to today's (Wednesday's) daily note for [USER] to confirm/amend, then `cerebro-session-review` sends the confirmed list to `#product-and-tech-leadership-team` (`YOUR_CHANNEL_ID`) asking the team to pick one or suggest their own — ahead of Thursday's meeting, not during it. This phase should just check whether that Slack thread produced a clear pick (search Slack for the poll message + replies) and note it in the daily note if so (e.g. "Main Topic for today: [X], picked via Slack poll"). If no clear pick emerged, note that too — don't auto-select.

Do not write into the live Notion agenda pages during this phase — only the daily note. Adding candidates to the actual Notion doc stays a step [USER] (or a same-day interactive session) does deliberately, same as this week's manual pass.

## Rollover Phase (called from `cerebro-thursday-minutes` step 5, Thursday only, after both meetings)

Runs once per meeting (Technology Management Meeting, Product & Tech Leadership Team). For each:

### 1. Idempotency check — do this before anything else

**Data sources (hardcoded — resolved 2026-09-23, don't rediscover each run):**
- Technology Management Meeting → `collection://<ID>` ("Technology Meetings"). Rows aren't filtered by `Type` here (this data source is TMM-only), but note the schema's `Type` value is literally **"Technology Management Meting"** (typo, missing the second "e") — match it verbatim if you ever do filter on it.
- Product and Tech Leadership Team → `collection://<ID>` ("Meeting minutes"). **This data source is shared with at least one other meeting series** (Performance & Financial Review pages live in the same table) — always filter `WHERE "Type" = 'Leadership weekly'`, never assume every row is a PTLT row.
- Query with `notion-query-data-sources` (SQL mode) against these directly — this replaces the old ad hoc `notion-search`/`notion-query-database-view` discovery, which is the most likely reason this phase went silent for a month (2026-08-20 → 2026-09-23, confirmed via `last-run.md` — see the Notes section below for the full incident).

**Do not trust the `Event time` / `Meeting date` property for "has this week already happened" detection.** In practice, a team member sometimes duplicates last week's page as this week's template and updates the title but not that date property — confirmed 2026-09-23: three consecutive "Technology Management Meeting" pages (created 2026-08-20, 2026-09-10, 2026-09-17) all carry the same stale `2026-08-27` date property despite different titles and real week-specific content. Detect by **`Created time` recency** instead:

```sql
SELECT "Name", "Created time", url FROM "<data source>"
WHERE "Type" = '<exact Type value for this meeting>'   -- omit the WHERE entirely for TMM, which has no other series in its table
ORDER BY "Created time" DESC LIMIT 5
```

(TMM's `Type` filter is unnecessary since it's the only series in that table — see above.)

- **Fix 2026-11-05:** when called from `cerebro-thursday-minutes`, the newest row is usually *today's* page (created last Thursday, so within 8 days). The test is therefore **a row whose title contains next week's date** (`'%<D Month YYYY + 7 days>%'`), not Created-time recency. Never adopt the page whose title carries today's date.
- **If a row titled with next week's date exists** (or, for a standalone run on a non-meeting day, the newest row's `Created time` is within the last 8 days and its title is not today's date): someone — automation or a team member — has already handled this week. **Adopt it, don't duplicate:**
  1. Update the tracker's frontmatter `notion:` field to that row's `url`.
  2. Update `last-run.md` to today's date for this meeting.
  3. Skip straight to step 6 (Slack notification) — but only send if this run itself is the one making the adoption newly visible; if `last-run.md` already showed today's date before this check (i.e., truly nothing changed), skip Slack too.
  4. **Never rewrite a page you didn't create.** Don't force this skill's expected structure (AOB list, Decisions table, Metrics pulse callouts) onto a page a team member built by hand — that risks overwriting live content mid-edit. Just note in the daily note that a team-authored page was detected and adopted, and flag if its structure looks materially different (e.g. no Decisions table) so [USER] can sanity-check it once, same as any other exception.
  5. Do not proceed to steps 2-5 below for this meeting this cycle.
- **If nothing was created in the last 8 days:** proceed to step 2 below (the normal fetch → carry-forward → create flow), using the hardcoded data source from above for `notion-create-pages` in step 4. **Do this even if there's no team-authored page to adopt** (PT Leadership's failure mode, not TMM's) — don't wait indefinitely for [USER] to decide whether to create one. One missed cycle can flag-and-wait (genuinely might resolve itself, e.g. a team member creates one later that day). **Two or more consecutive missed cycles (per the watchdog below) means auto-create now** rather than re-flagging again — carry forward whatever the last known page had (even if stale), note in the daily note that this was an overdue auto-create, and let [USER] edit/redirect from there. A page that's slightly wrong and gets corrected live beats no page for five weeks running. (Root cause of the 2026-08-20 → 2026-09-29 PT Leadership gap: the detection logic worked correctly every cycle, but the resolution path required a one-time human decision that never came, so it just re-flagged silently for 6 weeks instead of forcing progress.)
- Either way, check `Claude System/Skills/cerebro-agenda-rollover/last-run.md` first for a `last_run_<meeting>: DATE` entry equal to today — if already today, skip entirely, nothing left to do this cycle.

**Never silently no-op.** Whatever the outcome — adopted an existing page, created a new one, or genuinely failed to resolve/write — write one line to today's daily note under Agenda Watch: `"[Meeting] rollover: adopted existing page <url>" / "created new page <url>" / "FAILED — <reason>, needs manual check"`. A failure must be visible in the note itself, not just logged somewhere [USER] has to go looking for; this is what actually broke silently for a month (see Notes).

### 2. Fetch this week's page
`notion-fetch` the current week's page (URL in the tracker's frontmatter) to get its live structure: Minutes content, Decisions table, Pending items.

### 3. Carry-forward (synthesis, not blind copy)

**Technology Management Meeting:**
- The 7-item Agenda list is a fixed weekly template — carries forward unchanged.
- Etiquette callout (🤝, blue): always **Version A (leadership team)**, copied from the `### Version A` block in [[Work/Teams/PT Leadership Team/Meeting Etiquette|Meeting Etiquette]], placed above `# Pre-read`. Attendees are all [USER]'s direct reports, so it counts as a leadership-only meeting ([USER], 27 Oct). Take the text from the vault note, never from last week's page, so an older version can't carry forward. Matches the Notion templates (updated 2026-10-27).
- Pre-read per-person headers/links (Grafana dashboards, Jira SLA report, etc.) are evergreen references — carry forward as-is.
- Minutes section: clear resolved topics. Pull the tracker's **Ongoing Initiatives** section and write a fresh dated status line for each into the new page's Minutes (e.g. HK CRM migration's latest state).
- Decisions table (`Decisions and Follow-up Actions`, has a `Done` column): rows whose `Done` is not ticked carry forward verbatim into the new table; ticked rows are dropped. Don't infer status from anything else. This table also holds the actions written by `cerebro-thursday-minutes`; open ones carry forward the same way, and the `# Minutes` section is reset to one empty bullet.

**Product & Tech Leadership Team:**
- Metrics pulse callouts (one per person) reset to empty — filled live each week.
- Etiquette callout (🤝, blue, at the bottom of the page): always **Version A (leadership team)**, copied from the `### Version A` block in [[Work/Teams/PT Leadership Team/Meeting Etiquette|Meeting Etiquette]]. Replace whatever etiquette block the source page has (pages before 27 Oct carry the old 🕴🏻 six-norm version). Matches the Notion templates (updated 2026-10-27).
- Shared roadmap (inline database) — untouched, it's a live view, not weekly content.
- Main Topic: use the pick from the Wednesday Slack poll (`#product-and-tech-leadership-team`), if the morning phase's Slack check found a clear one; otherwise leave blank.
- Decisions tracker + Pending items: Decisions tracker columns are Decision · Agreed · Disagree and commit · Done (Done added 2026-11-13). Rows with `Done` not ticked carry forward; ticked rows are dropped. Unchecked Pending items carry forward.
- Minutes and Actions (added 2026-11-05): every new page gets an empty `## Minutes` section (one empty bullet) after the Main topics callouts, and an `## Actions` table (Action · Owner · Due date · Done) after the Decisions tracker. Open actions (Done not ticked) from this week's Actions table carry forward. `cerebro-thursday-minutes` fills both on the day.

**Template change applied 2026-11-13 ([USER] approved):** both Decisions tables now have a `Done` column, and carry-forward uses it (above). The Notion template "Product and Tech Leadership Team" has the Done column, `## Minutes` and `## Actions` built in. No Notion template exists for the Technology Management Meeting; its pages are built by this skill from last week's page. Pages created before 2026-11-13 may lack the column: when carrying forward from such a page, build the new table with the `Done` column and treat all its rows as open.

**Standing closing item (added 26 Nov 2026, [USER]):** every new page for both meetings must end its agenda with "Etiquette round (5 min)" (listed under Standing items in each running-agenda tracker). Check it is present when building the page content in step 3, add it if the source page or template lacks it, and never edit Notion pages other than the new one.

### 4. Create the new page
`notion-create-pages` in the correct data source: title and `mention-date` bumped +7 days, same Attendees, content from step 3.

### 5. Update tracker + last-run
- Update `Claude System/Skills/cerebro-agenda-rollover/last-run.md`: `last_run_<meeting>: DATE`.
- In the vault tracker, move raised Pending Candidates into that week's Archive entry.
- **Keeping the Vault↔Notion link current:** update the tracker's frontmatter `notion:` field to the new page's URL (from step 4's `notion-create-pages` result). The vault tracker is [USER]'s own detailed working view of the room; Notion is the shared team-facing agenda — the frontmatter link is how the vault side always points at *this* week's live page rather than going stale on last week's. Do this for both Technology Management Meeting and Product & Tech Leadership Team (the two trackers this phase creates pages for).

### 6. Slack notification

**When called from `cerebro-thursday-minutes` (the normal Thursday path since 2026-11-05): skip this step entirely.** That skill puts next week's link in its own confirmed follow-up, so the channel gets one message.

**Hard gate — verify before sending:** only post if step 4 actually succeeded and you have the *newly created* page's URL from that `notion-create-pages` result. Never reuse today's/this-week's existing page URL as a stand-in — a message saying "next week's agenda is up" linking to the page for the meeting that just happened is actively misleading, not merely incomplete. If step 4 failed, was skipped, or you're not certain the URL is the new page (e.g. Notion data-source/database IDs couldn't be resolved), **stop and flag it in the daily note for [USER] instead of sending anything.** (This happened for real on 2026-08-20 — a background agent sent "agenda is up" to both #technology-management and #product-and-tech-leadership-team pointing at today's already-concluded meeting pages, because page creation silently didn't complete. No Slack message delete/edit tool exists to undo it.)

Business-hours check (Barcelona + Chennai overlap — see `Claude System/References/slack-business-hours-gate.md` for the full algorithm and rationale):

```python
import datetime
from zoneinfo import ZoneInfo
MADRID = ZoneInfo("Europe/Madrid")
CHENNAI = ZoneInfo("Asia/Kolkata")

def overlap_window(d):
    chennai_start = datetime.datetime.combine(d, datetime.time(9, 30), CHENNAI).astimezone(MADRID)
    chennai_end   = datetime.datetime.combine(d, datetime.time(18, 30), CHENNAI).astimezone(MADRID)
    madrid_start  = datetime.datetime.combine(d, datetime.time(9, 0), MADRID)
    madrid_end    = datetime.datetime.combine(d, datetime.time(18, 0), MADRID)
    return max(madrid_start, chennai_start), min(madrid_end, chennai_end)

now = datetime.datetime.now(MADRID)
start, end = overlap_window(now.date())

if now.weekday() < 5 and start <= now <= end:
    print("NOW")
else:
    d = now.date()
    if now.weekday() < 5 and now < start:
        target_date = d
    else:
        d += datetime.timedelta(days=1)
        while d.weekday() >= 5:
            d += datetime.timedelta(days=1)
        target_date = d
    target_start, _ = overlap_window(target_date)
    print(int(target_start.timestamp()))
```

- `NOW` → `mcp__claude_ai_Slack__slack_send_message` immediately.
- integer → `mcp__claude_ai_Slack__slack_schedule_message` with that Unix timestamp.

**Channel routing:**
- Technology Management Meeting rollover → `YOUR_CHANNEL_ID` (#technology-management)
- Product & Tech Leadership Team rollover → `YOUR_CHANNEL_ID` (#product-and-tech-leadership-team)

Message format: `"Next week's [Meeting Name] agenda is up: <Notion URL>"`.

## Minutes Phase — retired 2026-11-05

Replaced by the standalone skill `cerebro-thursday-minutes`, which writes minutes and actions into **the day's agenda page** (not separate minutes databases) and drafts a Slack follow-up tagging attendees, posted only after [USER] confirms. Lunch check and session review call it directly. The old minutes databases (`collection://<ID>`, `collection://<ID>`) are history only: never write to them.

## Notes

- **2026-10-07:** Minutes Phase added at [USER]'s request (a Thursday counterpart to the Performance Tracker's post-meeting notes). [USER] chose separate minutes pages in his own databases over moving agenda pages or appending to existing ones.
- This skill never runs on any day but Thursday — both phases open with a day-of-week check and exit immediately otherwise.
- If the rollover phase runs but the Granola transcript for main-topic detection genuinely doesn't exist, don't treat that as a failure — it's a known gap (happened for the 9 Jul meeting), just proceed with the "suggest candidates" fallback.
- **Watchdog — check this every time the Rollover Phase runs (Thursdays), regardless of which branch (adopt/create/fail) is taken:** if `last-run.md`'s date for either meeting was *already* more than 8 days old **before today's update** (i.e., a whole prior cycle was missed with no adoption happening either), that's not routine — flag it explicitly in the daily note as an automation-health issue, the same way a genuine failure is flagged. One missed week reads as normal lag; more than one is the failure mode that let this go unnoticed for a month.
- **2026-08-20 → 2026-09-29 PT Leadership no-decision incident:** the 2026-09-23 fix (below) correctly detected that PT Leadership had no page to adopt, but the SKILL.md at that time told the agent to *flag and wait for [USER]'s decision* rather than create one anyway. That decision never came across three further cycles (24 Sept, and the gap sat unresolved until [USER] asked directly on 29 Sept about a missing agenda item). Fixed 2026-09-29: the "nothing to adopt" branch now auto-creates after one flagged-and-waited cycle instead of re-flagging indefinitely — see the bullet above. Manually resolved by creating the 1 Oct page on 2026-09-29; see `last-run.md` for the specific page created.
- **2026-08-20 → 2026-09-23 silent-failure incident:** the Rollover Phase stopped executing (or stopped succeeding) after 2026-08-20 for both meetings — `last-run.md` sat unchanged for a month with no visible flag. Root cause not fully confirmed (likely the old ad hoc Notion discovery step silently returning nothing), but the practical effect: PTLT got no new page at all for 4 weeks (room presumably ran the meeting without a fresh Notion page, or minutes live elsewhere untracked by this skill); TMM got by because a team member manually duplicated the page each week from a template, without updating its date property — which is exactly the case the fixed idempotency logic above (Created-time-based, not date-property-based) is designed to detect and adopt rather than duplicate or ignore. Fixed 2026-09-23: hardcoded data source IDs, adopt-existing-page detection, and the watchdog line above. If this recurs, suspect the hardcoded data source IDs have gone stale (e.g. a Notion workspace restructure) before suspecting the detection logic itself.
