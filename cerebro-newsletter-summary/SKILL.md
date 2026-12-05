---
name: cerebro-newsletter-summary
description: "Fetches and summarises [COMPANY] product and tech newsletters distributed via newsletters@company.com. These are [COMPANY]-curated reading sent to the team — not personal subscriptions. Work machine (work-machine) only. Saves to Work/Newsletters/YYYY-WXX.md. Auto-triggered on Fridays during cerebro-weekly-review. Invocable manually as /cerebro-newsletter-summary."
---

# Cerebro Newsletter Summary — Work

> **Microsoft 365 approval timeout → Composio:** if any Microsoft 365 MCP call (mail, drafts, calendar, Teams, SharePoint, OneDrive) times out waiting for approval, or the MCP fails, redo it with the Composio CLI. An explicit denial is never routed around, and anything that reaches other people still needs [USER]'s approval in chat first. Details: `Claude System/References/outlook-mcp.md` → "Approval timeout → Composio".

Fetches [COMPANY] newsletters from Outlook and summarises them. One weekly file, generated incrementally — re-running the same week appends new items rather than overwriting.

**Work machine (work-machine) only.** For personal/Gmail newsletters, run `/cerebro-newsletter-summary` from the personal vault.

## State Tracking

State file: `Claude System/newsletter_state.json` — key: `work.last_run` (ISO date).

Read the file (create if missing). If `last_run` == today → stop silently. Otherwise set `since_date = max(last_run + 1 day, today − 14 days)`. Update `last_run` to today on success.

---

## Workflow (Outlook)

**Connection: Anthropic Microsoft 365 MCP `outlook_email_search` with a `sender` filter (preferred).** Composio CLI `OUTLOOK_QUERY_EMAILS` as fallback only.

### Step 1 — Fetch newsletter emails

**MCP (preferred):**

```
mcp__claude_ai_Microsoft_365__outlook_email_search
  sender: "newsletters@company.com"
  afterDateTime: "since_date"
  order: "newest"
  limit: 25
```

This filters server-side by sender, so it reliably finds newsletters regardless of inbox volume.

**Update 9 Oct 2026:** on the shared mailbox the sender filter returned almost nothing, because newsletters arrive "from" each publisher rather than from `newsletters-prod@`. The route that worked: call `outlook_email_search` with `mailboxOwnerEmail: "newsletters@company.com"` and a date window (no `query`/`sender` together with dates), then filter the results yourself. Last summary on disk was 2026-W31 before this run; W32-W40 (about 370-400 messages) are unsummarised.

**Confirmed 21 Aug 2026 — do not use the CLI as primary on a busy inbox:** `OUTLOOK_QUERY_EMAILS -d '{"top": 50}'` (unfiltered by sender) only returns the 50 most-recent messages across *all* senders. On a busy inbox this window can be well under a day, so a 14-day lookback for a low-volume sender like `newsletters-prod@` silently returns zero matches even when newsletters exist further back — there is no sender-side filter available via the CLI path (Graph API `from` filter is unreliable via CLI, per the original note below), so paginating deeper is the only CLI-side fix, and it's slower and noisier than just using the MCP sender filter above.

**CLI fallback (only if MCP is unavailable):**

```bash
~/.composio/composio execute OUTLOOK_QUERY_EMAILS \
  -d '{"filter": "receivedDateTime ge YYYY-MM-DDTHH:MM:SSZ", "top": 50}'
```

Then filter client-side for `from == newsletters@company.com` (Graph API `from` filter is unreliable via CLI). If nothing matches in the first page, page further (`nextLink`/offset) rather than concluding there's nothing new — the top-50 window may not reach far enough back.

### Step 2 — Read full content

**CLI (preferred):**

```bash
~/.composio/composio execute OUTLOOK_GET_MESSAGE -d '{"message_id": "<id>"}'
```

**MCP fallback:** `OUTLOOK_GET_MESSAGE` with `select: [subject, body, receivedDateTime, from]`. Strip HTML.

### Step 3 — Summarise

For each newsletter:

```markdown
### [Publication / Author] — [YYYY-MM-DD]

**[Subject line or headline]**
- [Key point 1 — specific, one idea]
- [Key point 2]
- [Key point 3]
```

Max 3 bullets per newsletter. One idea each, plain English. Specific insight or data point where possible. Skip promotional filler.

### Step 3b — Reading List

After summarising each newsletter, scan it for linked articles, essays, or resources worth reading. For each candidate: is it substantive enough for [USER]'s attention? If yes, append to `Work/Reading List.md` under `## Queue`:

```
- [ ] [Article title](url) — [one line on why relevant] _(Source: Newsletter — [Publication], DATE)_
```

Rules:
- Only genuinely interesting external links — not promotional CTAs, unsubscribe links, or boilerplate.
- Skip if the newsletter itself is the reading (that's already summarised).
- Check for duplicates before adding.

### Step 4 — Write output

Output: `Work/Newsletters/YYYY-WXX.md` (ISO week of today). Create the folder if it doesn't exist.

If the file already exists, **append** new summaries (don't overwrite). Add a `---` separator before new content.

File header (on first creation):

```markdown
# Newsletter Summary — Week XX, YYYY
_Last updated: YYYY-MM-DD_

---
```

When invoked automatically, surface one line: `📰 Newsletters: X newsletters summarised → Work/Newsletters/YYYY-WXX.md` or `📰 Newsletters: nothing new since [date]`. Already run today → skip silently.
