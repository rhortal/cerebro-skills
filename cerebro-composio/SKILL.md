---
name: cerebro-composio
description: Shared Composio utilities for Outlook/Gmail/Google Calendar/SharePoint access. Central source of @composio/core. Provides Graph API helpers, auth, date utilities, inbox, attachments. v2.1.0
version: 2.1.0
tags: [cerebro, composio, outlook, email, calendar, sharepoint, graph-api]
---

# cerebro-composio

> **Microsoft 365 approval timeout → Composio:** if any Microsoft 365 MCP call (mail, drafts, calendar, Teams, SharePoint, OneDrive) times out waiting for approval, or the MCP fails, redo it with the Composio CLI. An explicit denial is never routed around, and anything that reaches other people still needs [USER]'s approval in chat first. Details: `Claude System/References/outlook-mcp.md` → "Approval timeout → Composio".

Shared utilities for all Microsoft Graph API and OAuth integrations via Composio. This is the **single source of truth** for `@composio/core` — no other skill installs it.

> **Vault hygiene exception (decided 2026-08-05):** this folder holds `node_modules`/`package.json`, normally against the "code lives in `~/Development/`" rule. Kept here deliberately — other skills import directly from this path as the shared Composio client; moving it would break those imports.

> **Outlook reads — priority order:**
> 1. **Anthropic Outlook MCP** (`mcp__claude_ai_Microsoft_365__outlook_calendar_search`, `outlook_email_search`) — **work-machine only**; may fail if MCP server is unavailable
> 2. **Composio CLI** (`~/.composio/composio execute`) — fallback for reads; primary for **write** operations (drafts, mark-as-read)
> 3. **Node scripts** (inbox.js etc.) — last resort; note that `proxyExecute` is blocked on this Composio account so Outlook scripts will fail
>
> On non-work-machine machines the MCP is not available — go straight to CLI.

## Files

| File | Purpose |
|------|---------|
| `composio.js` | Core client, Graph API helpers, date utils, account IDs |
| `inbox.js` | Personal + shared Outlook inbox fetching |
| `attachments.js` | Email attachment listing and download |
| `teams.js` | Microsoft Teams DMs and group chats |
| `draft-email.js` | Create Outlook draft emails |
| `email.js` | Legacy — superseded by inbox.js |

## CLI (Preferred)

Always use `~/.composio/composio` (full path). Connected toolkits: `outlook`, `slack`, `notion`.

**Core patterns:**
- `~/.composio/composio execute OUTLOOK_QUERY_EMAILS -d '{"filter":"...", "top":50}'` — fetch emails
- `~/.composio/composio execute OUTLOOK_GET_MESSAGE -d '{"message_id":"<id>"}'` — read message
- `~/.composio/composio execute OUTLOOK_BATCH_UPDATE_MESSAGES -d '{"updates":[...]}'` — mark read/update
- `~/.composio/composio execute OUTLOOK_CREATE_DRAFT -d '{"subject":"...", "body":"<p>...</p>", "to_recipients":[...]}'` — create draft
- `~/.composio/composio execute OUTLOOK_LIST_EVENTS -d '{"start_date_time":"...", "end_date_time":"..."}'` or `OUTLOOK_GET_CALENDAR_VIEW` (recurring expanded)
- `--get-schema` to inspect any tool

**Fall back to Node scripts** for multi-step logic, attachment handling, timezone conversion, complex output formatting, shared-mailbox delegation.

---

## Quick Start (Node script fallback)

Commands for `inbox.js` (check auth, today's unread, human-readable, since a date, last N hours, shared inboxes, mark read) and `attachments.js` (list, download): read `Claude System/Skills/cerebro-composio/references/node-script-commands.md` → Quick Start before running them.

## Connected Accounts

| Service | Account ID | Status |
|---------|-----------|--------|
| Outlook (primary) | `YOUR_COMPOSIO_ACCOUNT_ID` | Mail.Read/Write, Calendars.Read, shared mailboxes |
| Outlook (secondary) | `YOUR_COMPOSIO_ACCOUNT_ID` | Active |
| Gmail | `YOUR_COMPOSIO_ACCOUNT_ID` | Active — `you@gmail.com`, 103k messages |
| Google Calendar | `YOUR_COMPOSIO_ACCOUNT_ID` | Active |
| SharePoint | `<ID>` | yourtenant.sharepoint.com, AllSites.FullControl |

**Always use the constants from composio.js:** `OUTLOOK_ID`, `GMAIL_ID`, `GCAL_ID`, `SHAREPOINT_ID`

## Google Calendar

Uses `proxyExecute` with Google Calendar API. Script: `calendar.js`

Commands for `calendar.js` (check auth, today, next 3 or 7 days, since a date, OOO check with its exit codes, JSON): read `Claude System/Skills/cerebro-composio/references/node-script-commands.md` → Google Calendar before running them.

Note: All-day events with just a first name are birthday reminders. "Review tasks" self-reminder blocks should be skipped.

## Gmail

Uses `proxyExecute` with Gmail API (not Graph API). Script: `gmail.js`

Commands for `gmail.js` (check auth, unread since BCN midnight, last N hours, since a date, include read, mark read, JSON): read `Claude System/Skills/cerebro-composio/references/node-script-commands.md` → Gmail before running them.

Gmail API uses Unix timestamps for date filtering (seconds). Uses `proxyExecute` with endpoint pattern:
```
GET https://gmail.googleapis.com/gmail/v1/users/me/messages?maxResults=N&q=after:<unix_ts>
```

## Correct proxyExecute Pattern

Code pattern (`createClient`, `graphGet`, `graphPost`, timeouts): read `Claude System/Skills/cerebro-composio/references/graph-api-patterns.md` → Correct proxyExecute Pattern before writing Graph code.

## Graph API Filter Rules

Which filters work and which fail with `InefficientFilter`: read `Claude System/Skills/cerebro-composio/references/graph-api-patterns.md` → Graph API Filter Rules before writing a `$filter` or `$search`.

## Attachment Rules

Code for `listAttachments` and `fetchAttachment`: read `Claude System/Skills/cerebro-composio/references/graph-api-patterns.md` → Attachment Rules (code) before listing or downloading attachments.

**Critical rules:**
- `hasAttachments: false` does NOT mean no inline images — `cid:` references appear in `/attachments` with `isInline: true`
- Never add `$select=contentBytes` to attachment endpoint — it breaks the response (Graph casts to base type)
- Files >50KB require `createClient(120000)` — default 60s proxy timeout is too short

## Shared Mailboxes (lunch-check only)

Code for reading a delegated mailbox: read `Claude System/Skills/cerebro-composio/references/graph-api-patterns.md` → Shared Mailboxes (code).

Shared inboxes checked during lunch-check:
- `colleague@company.com`
- `you@company.com`
- `colleague@company.com`
- `colleague@company.com`
- `colleague@company.com` (customer/stakeholder inbox — was a group, converted to a shared mailbox 2026-08-19; the old group is retained read-only as `colleague@company.com`, not queryable via `mailboxOwnerEmail`. See also `cerebro-product-digest` for the weekly Monday summary of this inbox to #product-management)

## SharePoint Access

Code for listing sites and a site drive: read `Claude System/Skills/cerebro-composio/references/graph-api-patterns.md` → SharePoint Access (code).

**Use on-demand only** — when [USER] shares a SharePoint link and needs a doc read. Do not poll routinely.

## Troubleshooting

Issue-to-fix table (`getEntity`, `proxyExecute`, `InefficientFilter`, `BadRequest` on attachments, timeouts, no emails, expired auth, null toolkit slug, module not found): read `Claude System/Skills/cerebro-composio/references/troubleshooting.md` when something fails.
