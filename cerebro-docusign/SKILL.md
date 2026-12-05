---
name: cerebro-docusign
description: Find and sign pending Docusign documents. Checks both the Docusign MCP ([USER]'s own account) and Outlook email (for envelopes sent from other Docusign accounts/branded senders), then signs via browser.
version: 3.0.0
tags: [cerebro, docusign, signing, work]
---

# cerebro-docusign

> **Microsoft 365 approval timeout → Composio:** if any Microsoft 365 MCP call (mail, drafts, calendar, Teams, SharePoint, OneDrive) times out waiting for approval, or the MCP fails, redo it with the Composio CLI. An explicit denial is never routed around, and anything that reaches other people still needs [USER]'s approval in chat first. Details: `Claude System/References/outlook-mcp.md` → "Approval timeout → Composio".

Find and sign pending Docusign documents.

**Work machine only** (work-machine).

## Usage

Invoked when [USER] asks to:
- "Check Docusign for anything needing a signature"
- "Sign Docusign documents"
- "Sign my pending invoices"

## Why two detection sources

The Docusign MCP is scoped to [USER]'s own Docusign account (`<ID>`, account name "[USER]"). It cannot see envelopes sent from a **different** Docusign account — e.g. invoices routed through a branded sender like "[COMPANY] Invoices" (`dse@eumail.docusign.net`). Those only ever show up as an email notification, never in `getEnvelopes`. So both sources must be checked every time — neither alone is complete.

## Workflow

### 1. Docusign MCP — [USER]'s own account

Get the account ID once per session:

```
mcp__claude_ai_Docusign__getUserInfo
```

This returns `accounts[0].account_id`.

Then query envelopes where [USER] is a recipient and action is required:

```
mcp__claude_ai_Docusign__getEnvelopes
  accountId: <account_id>
  status: "sent,delivered"
  from_date: <30 days ago, or ask [USER] if it should be wider>
  user_filter: "recipient"
  order_by: action_required
  order: desc
```

For each envelope returned, call `listRecipients` (`include_tabs: true`) to confirm [USER]'s recipient status is genuinely `sent` (awaiting signature), not just delivered/viewed.

Note: the Agreements/Navigator API (`getAllAgreements`, `getAgreementDetails`) requires a plan add-on (`EnableNavigatorAPIDataOut`) not enabled on this account — expect a 403 and don't rely on it.

### 2. Outlook MCP — email notifications (catches other Docusign accounts)

Search [USER]'s inbox for recent, unread Docusign notifications:

```
mcp__claude_ai_Microsoft_365__outlook_email_search
  query: "Docusign"
  afterDateTime: <today, or a wider window if [USER] asks>
  limit: 25
```

From the results, keep only genuine **signature-request** notifications — subject pattern `Complete with Docusign: <document name>`, `isRead: false`. Discard noise: "New Device Login", "Verify a new device", "Voided", "Completed" receipts, etc.

De-duplicate against what step 1 already found (match on document/subject name) — don't report or sign the same envelope twice.

For each new one found only via email, open the message with `mcp__claude_ai_Microsoft_365__read_resource` (pass the `uri` from the search result) to get the full body, then extract the actual Docusign signing URL from the HTML (`href` pointing to a `docusign`/`na#.docusign.net`/`eumail.docusign.net` signing link, unwrapping Safelinks if present — look for a `url=` query param).

### 3. Sign — browser (`playwright-cli` skill)

Neither the Docusign MCP nor the Outlook MCP can click "sign" — that always needs a browser. Use the **`playwright-cli` skill** (not a raw Playwright script — see gotcha below):

```
playwright-cli open "<signing URL>" --browser=chrome
playwright-cli snapshot
```

- **For envelopes found via the Docusign MCP** (step 1): open `https://eu.docusign.net` (or the envelope's `base_uri`) and navigate to the envelope from the inbox view.
- **For envelopes found only via email** (step 2): open the extracted signing URL directly — this works regardless of which Docusign account sent it.

From the snapshot, identify the actual signature tag on the document — it's the button labelled **`Required - Sign Here`** (multi-line accessible name). Don't confuse it with the floating left-hand nav pill that's also labelled exactly `"Sign"` — clicking the nav pill just scrolls to the field without signing it. Click the tag's specific ref:

```
playwright-cli click <ref for "Required - Sign Here">
```

The signature is usually auto-adopted from [USER]'s saved signature — the tag re-renders as `Required - Signature Applied`. Then re-snapshot (refs change after every interaction) and click the current `Finish` button. A "Log in to Docusign / save a copy" modal often appears after — click **"No Thanks"** to dismiss; the page title changing to `Finished signing | Docusign` is the completion signal, not the modal itself.

**Gotcha — single-use signing links:** each magic link is valid for one signing session only. Opening it more than once (e.g. testing with a throwaway script, then again with `playwright-cli`) burns it and the second attempt shows "Email link expired." If that happens: on the expired-link page, click **"Send new link"** (or **"Request new link"**), wait ~10s, then re-fetch the new email via `outlook_email_search` + `read_resource` for the fresh signing URL — don't reuse the old one. Plan the whole flow (open → snapshot → click) as one continuous session against a single link; don't re-open the same URL to "check" something mid-flow.

### 4. Report

```
✅ SurveySparrow invoice - Signed
✅ Cloudflare invoice - Signed (via email link, [COMPANY] Invoices account)
```

If none found in either source:
```
No Docusign documents currently need your signature.
```

## Dependencies

- Docusign MCP (`mcp__claude_ai_Docusign__*`) — [USER]'s own account only
- Outlook MCP (`mcp__claude_ai_Microsoft_365__outlook_email_search`, `read_resource`) — catches envelopes from other Docusign accounts
- `playwright-cli` skill — for the browser signing step (must be enabled via `/skills`; if disabled, ask [USER] to enable it before proceeding)

## Deprecated

`docusign.js` (Composio-proxy + Outlook Safelinks scraping via Graph API proxy) is no longer used — the Composio API key on this account doesn't have proxy-execute enabled (`ExternalProxy_OrgNotAllowed`). The Outlook MCP replaces it for email search/read. Kept in the directory for reference only; do not invoke it.
