# Session Review — Wednesday-only steps

Loaded from `SKILL.md` on Wednesdays only. Text moved verbatim from SKILL.md (13 Nov 2026).

### P&T Leadership Main Topic — Slack Poll (Wednesdays only, or catching up on a missed Wednesday)

Check today's daily note for a `### 🗳️ P&T Leadership — Main Topic Candidates (for tomorrow)` section (written by `cerebro-lunch-check`'s Wednesday step). If absent, skip silently — normal on any day but Wednesday.

If present:
- **Checkbox ticked** (`- [x] Confirm or amend...`) → this is the confirm signal. Take the candidate list as it now stands in the note ([USER] may have edited the bullets directly — use whatever is there at review time, not what lunch-check originally wrote). Send to `#product-and-tech-leadership-team` (`YOUR_CHANNEL_ID`):
  ```
  mcp__claude_ai_Slack__slack_send_message  channel_id: "YOUR_CHANNEL_ID"  message: <candidates as a bulleted list, framed as "Main Topic candidates for tomorrow's call — pick one or suggest your own">
  ```
  Then mark it sent so this doesn't re-fire on a later session review the same day — replace the checkbox line with `- [x] Sent to #product-and-tech-leadership-team at HH:MM.`
- **Checkbox unticked** → not confirmed yet. Skip silently — don't nag, don't auto-confirm on [USER]'s behalf. (If this is still unticked by Thursday morning, `cerebro-agenda-rollover`'s morning phase will simply find no Slack poll and note the Main Topic as undecided.)
- **Already marked "Sent to..."** → already handled earlier today (e.g. an earlier manual session-review run). Skip silently.
