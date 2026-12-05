# Daily Prep — Friday-only steps

Loaded from `SKILL.md` on Fridays only. Text moved verbatim from SKILL.md (13 Nov 2026).

## Wins are monthly (changed 20 Nov 2026)

[USER]'s decision, 20 Nov 2026: "move the wins to monthly now, first week of the month, for the previous month". The wins post to \#general is drafted on the **first Friday of each month** (a Friday whose day of the month is 1 to 7) and covers the **whole previous month** (first Friday of December drafts November's wins). First monthly run: Friday 4 Dec 2026, covering November 2026.

```bash
# First-Friday gate: true only on a Friday that falls on day 1-7
[ "$(date +%u)" = 5 ] && [ "$(date +%d)" -le 7 ] && echo FIRST_FRIDAY
# Previous month, for the sources below (YYYY-MM)
PREV_MONTH=$(date -v-1m "+%Y-%m" 2>/dev/null || date -d "$(date +%Y-%m-01) -1 month" "+%Y-%m")
```

- **First Friday:** run the wins steps below. Sources: the previous month's weekly narrative reviews (`Work/Weekly Reviews/YYYY-WXX (Mon-Fri).md` → "🎉 Wins & Celebrations" tables; for a week that straddles the month boundary, take only wins dated inside the month), the previous month's daily notes' wins tables (`Daily/$PREV_MONTH-*.md`, plus `../Archives/cerebro-work/Daily/$PREV_MONTH-*.md` for notes already archived) and the previous month's Granola notes (`Work/Granola/$PREV_MONTH-*.md`, skipping `*-transcript.md`).
- **Every other Friday:** skip every wins step in this file. Draft no wins table, and surface or remind nothing about the post.
- **First Friday missed ([USER], 20 Nov 2026):** if the first Friday is a public holiday or [USER] is on leave (`cerebro-holiday-check` skipped the run), the monthly wins draft moves to the **next working day**, whatever weekday it is. Catch-up check, run by daily prep on any weekday from day 2 to day 14 of the month: the first Friday has passed, and no daily note this month (`Daily/$(date +%Y-%m)-*.md`) has a `### 🏆 Wins to celebrate` section → run the monthly wins steps today, covering the previous month. Once drafted, the check finds the section and stops.
- The weekly review narrative keeps its own "🎉 Wins & Celebrations" section. It is the record the monthly post draws from.

## Granola scan — full week (Fridays only)

   **Friday (scan full week Mon–Thu):**
   ```bash
   # On Mac, get Mon of current week:
   MONDAY=$(date -v-mon "+%Y-%m-%d" 2>/dev/null || date -d "last monday" "+%Y-%m-%d")
   ls Work/Granola/ | grep -v transcript | while read f; do
     fdate=$(echo "$f" | cut -c1-10)
     [[ "$fdate" >= "$MONDAY" && "$fdate" < "$(date '+%Y-%m-%d')" ]] && echo "$f"
   done
   ```

## Wins collection — Granola scan (first Friday of the month only)

   - **Wins (first Friday of the month only)** → skip entirely unless today is the first Friday of the month (see "Wins are monthly" above). If it is: collect up to 10 wins spanning the whole previous month, drawing on the weekly reviews' "🎉 Wins & Celebrations" tables, the daily notes' wins tables and that month's Granola notes — [USER] will whittle them down before posting. For each win, identify the [COMPANY] value it demonstrates (see `Claude System/References/[COMPANY] Values.md`). Apply the **Wins selection criteria** below when collecting candidates, not just at the final formatting step.

## Pocket scan — full week (Fridays only)

   **Friday (scan full week Mon–Thu):**
   ```bash
   find Work/Pocket/Conversations -mindepth 1 -maxdepth 1 -type d | while read d; do
     ddate=$(basename "$d")
     [[ "$ddate" >= "$MONDAY" && "$ddate" < "$(date '+%Y-%m-%d')" ]] && ls "$d" | while read title; do
       echo "$d/$title"
     done
   done
   ```

## Wins collection — Pocket scan (first Friday of the month only)

   - **Wins (first Friday of the month only)** → skip on every other day. Up to 10 wins from the previous month's Pocket recordings; identify [COMPANY] value (Be Caring / Be Bold / Be Decent / Be Curious). Apply the **Wins selection criteria** below.

## Wins to celebrate (first Friday of the month only)

**Wins (first Friday of the month only, covering the previous month):** Up to 10 rows ([USER] selects final set). Table format with [COMPANY] values:

```markdown
| Person / Team | What they did | Value | Post? |
|---|---|---|---|
| [[Firstname Lastname]] | [Achievement] | 💙 Be Caring | |
```

> **Table rule:** names in table rows are `[[Firstname Lastname]]` — never `[[path|alias]]` (the `|` splits the cell). See `Claude System/References/skill-boilerplate.md#wikilinks-inside-tables-hard-rule-established-2026-10-09`.

Values: 💙 Be Caring · 🔴 Be Bold · 🤝 Be Decent · 🔍 Be Curious

### Wins selection criteria

**Wins selection criteria (apply when collecting candidates, not just at final formatting):**

This is a P&T-wide celebration, not a highlight reel of things only [USER] finds interesting. Filter every candidate against all five:

1. **Wider-audience relevant.** The story must land for someone across P&T who has no context on the specific project — not just [USER] and the one other person in the room. A win that only makes sense with insider context isn't a win for this list, however good the underlying work.
2. **Correct attribution.** Credit the person/team who actually *did* the work, not whoever *reported* or *presented* the result. These are easily conflated in Granola/Pocket notes (a lead often narrates a team's outcome in the first person) — check who executed before naming names. If attribution is unclear, either dig for the right name or drop the candidate — never guess or default to the most visible person.
3. **Team-sized work gets team-sized credit.** When a result came from several people, name the team and, if a lead is named too, make clear they're one contributor among many — don't let one person's name absorb a group effort.
4. **Outcomes only, not effort.** The thing being celebrated must be shipped/landed/resolved — a result, not a plan, a work-in-progress, or a practice being built. If it's still in flight, hold it for a future month.
5. **Spend-sensitive framing.** In a climate of tight spend controls, avoid wins whose natural telling highlights cost (paying a consultant, discretionary spend) even if the underlying result is good — reframe around the outcome, or drop it if it can't be told without the spend angle. Headcount/cost-transformation stories are fine but should center the outcome and the people involved, not just the numbers.

When in doubt on any of these, drop the candidate rather than include it and let [USER] catch it during selection — the goal is a shortlist he can approve quickly, not a maximal list he has to prune.

### Post? column

**Post? column ([USER], 9 Nov 2026):** leave it empty. [USER] writes Yes or No in it and edits the wording in the table. Post only the Yes rows, using the table wording exactly as he left it, minus the source notes in brackets ("per the … summary", "(SLT update)"). Rows left empty are not posted.

### Post to \#general (Friday)

**Post to \#general (first Friday of the month only, for the previous month):** Format for Slack, group by value. Post via Composio `SLACK_SEND_MESSAGE` (`markdown_text`, `**bold**`), not the Slack MCP. Use Slack emoji codes:



```
:trophy: [Month] wins — [COMPANY] values in action

:red_circle: Be Bold
- [Name] — [what they did]

:mag: Be Curious
- [Name] — [what they did]

:blue_heart: Be Caring
- [Name] — [what they did]

:handshake: Be Decent
- [Name] — [what they did]
```

Omit empty value groups. Get approval before posting.

After approval, check the current Barcelona time:
```bash
TZ="Europe/Madrid" date "+%H:%M"
```
- **09:00–18:00** → post immediately to #general via `mcp__claude_ai_Slack__slack_send_message`.
- **Outside 09:00–18:00** → ask [USER]: _"It's [HH:MM] BCN — outside working hours. Post now or schedule for 09:00 [next working day]?"_
  - **Now** → `slack_send_message`.
  - **Schedule** → compute next working day 09:00 BCN as Unix timestamp and use `mcp__claude_ai_Slack__slack_schedule_message`:
    ```bash
    TZ="Europe/Madrid" python3 -c "
    import datetime, time, os
    os.environ['TZ'] = 'Europe/Madrid'; time.tzset()
    d = datetime.date.today() + datetime.timedelta(days=1)
    while d.weekday() >= 5: d += datetime.timedelta(days=1)
    print(int(time.mktime(time.strptime(str(d) + ' 09:00:00', '%Y-%m-%d %H:%M:%S'))))"
    ```

## Friday Extras

- Run `/cerebro-open-surgery` — post Friday reminder to #product-barcelona & #engineering if block exists.
- **People CRM auto-update** (executes `Claude System/Persistent Reminders.md` `[auto]` item — no approval needed):
  1. Collect every person name that appears in this week's Granola notes, Pocket summaries, and 1:1 session entries (Mon–Thu, same range as the Vault Agent's Friday scan).
  2. Apply the standard name-resolution rule (Name Spellings.md → Work/People/ / Work/1on1s/ match → never invent a surname). Skip names that don't resolve to an existing `Work/People/[Name].md` file — don't create new profiles here.
  3. For each resolved person: read their file, append a dated entry (`### [DATE] This Week` or similar) summarising what changed — meetings held, decisions, context, action items involving them — under a running "Interaction History" section. Keep it to 3-6 lines per person; don't rewrite the rest of the file.
  4. Update the `last_interaction` frontmatter field to today's date + a short label.
  5. Report one line: `People CRM: updated [N] profiles ([names]).` — no line if none qualified.
