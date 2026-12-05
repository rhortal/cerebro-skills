---
name: cerebro-open-surgery
description: Posts the weekly Open Surgery reminder to the relevant Slack channels. Called automatically by cerebro-daily-prep on Mondays and Fridays. Checks the calendar first — if the block has been moved or cancelled, skips silently.
version: 1.0.0
tags: [cerebro, slack, open-surgery, reminders]
---

# Cerebro Open Surgery

> **Microsoft 365 approval timeout → Composio:** if any Microsoft 365 MCP call (mail, drafts, calendar, Teams, SharePoint, OneDrive) times out waiting for approval, or the MCP fails, redo it with the Composio CLI. An explicit denial is never routed around, and anything that reaches other people still needs [USER]'s approval in chat first. Details: `Claude System/References/outlook-mcp.md` → "Approval timeout → Composio".

Posts [USER]'s Open Surgery availability reminder to Slack. Run as part of daily prep on Mondays and Fridays only.

## When to run

| Day | Time block | Channels | Timezones shown |
|---|---|---|---|
| Friday | 09:30–10:50 | #product-barcelona + #engineering | 🇪🇸 BCN + 🇮🇳 IST |
| Monday | 14:30–15:50 | #product-barcelona only | 🇪🇸 BCN only |

**Never run on other days.**

---

## Step 1 — Calendar check

Use the **Anthropic Outlook MCP first** (preferred on work-machine — most current, catches
same-day cancellations that other sources may lag on):
```
mcp__claude_ai_Microsoft_365__outlook_calendar_search
  query: "Open Surgery"
  afterDateTime: "today 00:00"
  beforeDateTime: "today 23:59"
  order: "oldest"
  limit: 5
```
If the MCP fails or is unavailable, fall back to:
```bash
node "Claude System/Skills/cerebro-calendar/calendar.js" --date DATE --format json
```
Search the results for an event whose title contains "Open Surgery" (case-insensitive).
Ignore any result with `isCancelled: true` — a cancelled event must be treated as
**not found**.

- **Found (and not cancelled)** → proceed to Step 2.
- **Not found, or found but cancelled** → skip silently. Output one line:
  `Open Surgery: not on calendar today — skipped.` Do not post to Slack.

This handles cancellations, rescheduled blocks, and holidays automatically — if [USER]
moved, removed, or cancelled it, it won't trigger a post.

---

## Step 2 — Working hours check

Before posting, get the current Barcelona time:
```bash
TZ="Europe/Madrid" date "+%H:%M"
```
- **09:00–18:00** → proceed to Step 3 and post immediately.
- **Outside 09:00–18:00** → ask [USER]: _"It's [HH:MM] BCN — outside working hours. Post now or schedule for 09:00 [next working day]?"_
  - **Now** → proceed to Step 3 and post immediately.
  - **Schedule** → compute next working day 09:00 BCN as Unix timestamp, then post via `slack_schedule_message` in Step 3 instead of `slack_send_message`:
    ```bash
    TZ="Europe/Madrid" python3 -c "
    import datetime, time, os
    os.environ['TZ'] = 'Europe/Madrid'; time.tzset()
    d = datetime.date.today() + datetime.timedelta(days=1)
    while d.weekday() >= 5: d += datetime.timedelta(days=1)
    print(int(time.mktime(time.strptime(str(d) + ' 09:00:00', '%Y-%m-%d %H:%M:%S'))))"
    ```

---

## Step 3 — Post to Slack

Use `mcp__claude_ai_Slack__slack_send_message` (or `slack_schedule_message` with `post_at` if scheduling). Do not use a draft — post directly.

### Friday message (both channels: YOUR_CHANNEL_ID and YOUR_CHANNEL_ID)

```
👋 Reminder: every Friday I keep 9:30–10:50 free for Open Surgery.

It's unstructured time I set aside for you — whether it's something you're stuck on, a decision you want a second opinion on, a project update, or just a chat. No agenda needed.

🇪🇸 Barcelona: 9:30–10:50
🇮🇳 India: 13:00–14:20

Grab me on a Slack huddle or catch me in person if you're in the office. Just ping me here.
```

### Monday message (#product-barcelona only: YOUR_CHANNEL_ID)

```
👋 Reminder: every Monday I keep 14:30–15:50 free for Open Surgery.

It's unstructured time I set aside for you — whether it's something you're stuck on, a decision you want a second opinion on, a project update, or just a chat. No agenda needed.

🇪🇸 Barcelona: 14:30–15:50

Grab me on a Slack huddle or catch me in person if you're in the office. Just ping me here.
```

---

## Output

Return one line summarising what happened:

- `Open Surgery: posted to #product-barcelona + #engineering (Friday, 09:30–10:50).`
- `Open Surgery: posted to #product-barcelona (Monday, 14:30–15:50).`
- `Open Surgery: scheduled for [date] 09:00 BCN in #product-barcelona [+ #engineering].`
- `Open Surgery: not on calendar today — skipped.`
