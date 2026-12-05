# Granola Archiver — Recovering poor metadata (late-start meetings)

Loaded from `SKILL.md` in Step 3a-ii, when a meeting shows the poor-metadata symptoms. Text moved verbatim from SKILL.md (1 Dec 2026).

1. Extract the meeting's date and start time from Granola metadata
2. Fetch calendar events for that day using `mcp__claude_ai_Google_Calendar__gcal_list_events` (home machine) or the `scripts/calendar.js` script (work machine):

```bash
# Work machine
node "$CLAUDE_PROJECT_DIR/scripts/calendar.js" --date <YYYY-MM-DD>
```

3. Find the calendar event that overlaps with the Granola meeting time (allow ±15 min for late starts)
4. Use the calendar event's **title** and **attendees** to replace the missing Granola metadata
5. Note the recovery in the meeting file under `## Notes`:

```markdown
> **Note:** Granola metadata was incomplete (late start). Title and participants recovered from calendar.
```

If no calendar access is available or no matching event is found, flag the meeting with `⚠️ metadata-incomplete` in the frontmatter tags and continue — do not block archival.
