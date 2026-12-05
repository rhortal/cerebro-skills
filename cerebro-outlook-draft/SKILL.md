---
name: cerebro-outlook-draft
description: Draft emails into [USER]'s Outlook Drafts folder for review — never auto-send. Work machine (work-machine) only. Use whenever [USER] asks to draft, prepare, or write a work email.
version: 1.1.0
tags: [cerebro, outlook, email, draft, work]
---

# cerebro-outlook-draft

> **Microsoft 365 approval timeout → Composio:** if any Microsoft 365 MCP call (mail, drafts, calendar, Teams, SharePoint, OneDrive) times out waiting for approval, or the MCP fails, redo it with the Composio CLI. An explicit denial is never routed around, and anything that reaches other people still needs [USER]'s approval in chat first. Details: `Claude System/References/outlook-mcp.md` → "Approval timeout → Composio".

Prepare a Microsoft **Outlook** draft email — **work machine only, never Gmail**.
Saves to Drafts folder for [USER] to review and send. Never sends automatically.

## Availability

| Machine | Available |
|---------|-----------|
| Work (work-machine) | ✅ Outlook / [COMPANY] account |
| Home (home-machine) | ❌ No Outlook — use Gmail MCP instead |

Do **not** invoke this skill at home. At home, email = Gmail (personal account).

## When to use

- User asks to "draft an email", "prepare an email", "write an email to [person]"
- Context is work-related ([COMPANY] colleagues, work topics)
- Running on the work machine (work-machine)

## Critical rule

**NEVER send.** Always create a draft for [USER] to review:
- MCP: use `mcp__claude_ai_Microsoft_365__outlook_create_draft` — this MCP has no send tool, so there's no send-flag risk
- Composio CLI: use `OUTLOOK_CREATE_DRAFT` — **never** `OUTLOOK_SEND_EMAIL`
- Node: use `draft-email.js` — **never** pass send flags

## Before asking about or reminding about a draft

After creating a draft, note its exact subject and the time in your reply so a later check can find it. On any later turn, never assume the draft is still open: run the Live State Check in `Claude System/References/skill-boilerplate.md` (find it, read it, confirm sent or not) before asking [USER] about it or adding a "review/send" reminder. [USER] may have edited and sent it already.

## Workflow

1. **Gather required info** — ask if not provided:
   - Recipients (names / roles acceptable; resolve to emails via Outlook or Granola)
   - Subject
   - Body content + context (tone, purpose, any links to include)
   - **Attachments** — if any, note this now; it determines which method to use (see below)

2. **Draft the body** — write it yourself based on context. British English. Concise.
   Do not show the draft to the user first — just create it. They review in Outlook.
   **Add [USER]'s signature with the script (since 20 Nov 2026).** After the Aptos restyle, run `~/Development/outlook-signature/add_signature.py <draft id>`. It inserts the signature above any quoted thread and attaches the logo and icons as inline images. Idempotent. Don't hand-write a name or placeholder. See [[Outlook Email Signature]]. Drafts with the signature can only be sent from Outlook.
   **Recipients in Hong Kong, India or South Korea:** apply [[Claude System/References/Communicating with Asia colleagues|Communicating with Asia colleagues]]:
   - greeting and thanks;
   - simple English, acronyms spelt out;
   - a reason and deadline for each ask, no same-day deadlines;
   - dates as "5 November", times in both zones;
   - an *Action needed by <date>: <topic>* subject when something is asked.

   When [USER] approves sending after about 11:00 Barcelona or on a Friday afternoon, offer Schedule send for 09:00 their time on their next working day.
   **Always write the body as HTML** — plain text renders markdown literally in Outlook.
   **Never wrap the `body` parameter value in literal quote marks.** The parameter is already a string — pass the raw HTML (`<p>Hi all,</p>...`), not a quoted string (`"<p>Hi all,</p>..."`). Adding quotes puts literal `"` characters at the start and end of the email body. Verified 2026-08-10 after this happened across a batch of drafts.

3. **Create the draft — MCP first, Composio only if attachments are needed:**

### MCP (Preferred — no attachments)

Per the vault-wide access priority (CLAUDE.md), the Anthropic Outlook MCP is primary on work-machine. Use it for any draft that doesn't need a file attached:

```
mcp__claude_ai_Microsoft_365__outlook_create_draft(
  to: ["email1@company.com", "email2@company.com"],
  cc: ["email3@company.com"],           // optional
  subject: "Subject here",
  body: "<p>Hi all,</p><p>Body text here.</p>",
  bodyType: "html"
)
```

**Font (updated 2026-11-11):** drafts created via the MCP carry no font, and the allowlist rejects `style=`, so the font cannot be set there. [USER] wants regular Aptos at 12pt (changed back from Aptos Light on 2026-11-11). Restyle in the same step as creating the draft, before reporting it ready. After creating a draft, update it with Composio `OUTLOOK_UPDATE_EMAIL` (`message_id` = the id the MCP returned, `body.contentType` `HTML`). Put `font-family:Aptos,Aptos_EmbeddedFont,Aptos_MSFontService,Calibri,Helvetica,sans-serif;font-size:12pt` on a wrapping `div` and on every `p`, `li` and `td`. Never leave an element unstyled: unstyled text falls back to the viewer's default and mixes fonts. **Spacing (27 Nov 2026):** give every `p` `margin-top:0;margin-bottom:0`, and add one empty paragraph (`<p style="..."><br></p>`) after the greeting, between body paragraphs, and before the closing line, so the email reads greeting / blank / paragraph / blank / paragraph / blank / closing. Leave out the blank between two lines only when the second is just another statement about the same point (Write Like [USER] guide → Email layout). Recipients and subject are unaffected. A draft window opened before the update lands keeps showing the stale unstyled copy, so tell [USER] to close and reopen the draft from Drafts before judging the font. Confirmed working 2026-10-20. See memory `feedback_outlook_drafts_aptos_12`.

**Reply and reply-all drafts (added 30 Nov 2026):** a reply's body also holds the quoted thread, so never replace the whole body with your paragraphs alone. Fetch the draft with Composio `OUTLOOK_GET_MESSAGE`; large results go to `outputFilePath`, so read that file. Locate your own block, from the greeting `<p>` to the closing `<p>`. Restyle only that block: wrap it in the Aptos `div`, style every `p`, `li`, `ol` and `ul`, and add the blank paragraphs. Send the full body back with `OUTLOOK_UPDATE_EMAIL`, then run `add_signature.py`, which puts the signature above the quote. Check the To and Cc lists in the same GET. Drafts that quote inline images can only be sent from Outlook.

**HTML allowlist is strict:** headings, paragraphs, links, lists, b/i/strong/em/strike, code, tables, br/hr, div, pre. Anything else — images, span, font, blockquote, scripts, comments — is **rejected outright, not stripped**. Keep drafted HTML to that allowlist; if the content needs styling beyond it, fall back to Composio (its HTML is only rendered by Outlook client-side, no server-side allowlist).

### Composio CLI (Fallback — required for attachments)

**The MCP tool has no attachment parameter at all.** Any draft that needs a file attached — a report, a document, an image — must use Composio instead:

```bash
~/.composio/composio execute OUTLOOK_CREATE_DRAFT \
  -d '{
    "subject": "Subject here",
    "body": "<p>Hi all,</p><p>Body text here.</p>",
    "is_html": true,
    "to_recipients": ["email1@company.com", "email2@company.com"],
    "attachment": "/absolute/path/to/file.pdf"
  }'
```

`attachment` also accepts an array of paths for multiple files. For CC: add `"cc_recipients": ["email@domain.com"]` to the JSON.

### Node Script (Second fallback, e.g. if Composio CLI itself is unavailable)

```bash
node "Claude System/Skills/cerebro-composio/draft-email.js" \
  --to "email1@company.com,email2@company.com" \
  --subject "Subject here" \
  --body "<p>Body text here</p>"
```

With a body file (preferred for structured emails):

```bash
node "Claude System/Skills/cerebro-composio/draft-email.js" \
  --to "email@company.com" \
  --subject "Subject" \
  --body-file /tmp/email-body.html
```

Note: `draft-email.js` does not support attachments either — use the Composio CLI directly (above) when a file needs attaching.

4. **Confirm to user:** Tell them the draft is in Outlook Drafts, subject + recipients. Done.

## Getting recipient emails

Priority order:
1. From the conversation context (already known)
2. From Granola meeting attendees (`mcp__claude_ai_Granola__get_meetings`, or the `attendees` frontmatter field on the synced `Work/Granola/` note)
3. From Outlook calendar event attendees (`OUTLOOK_LIST_EVENTS` via cerebro-composio)

[COMPANY] format: `firstname.lastname@company.com`

## Example invocation

```bash
node "Claude System/Skills/cerebro-composio/draft-email.js" \
  --to "colleague@company.com,colleague@company.com" \
  --subject "Engineering 2.0 — Reading & Resources" \
  --body-file /tmp/email-body.html
```

Where `/tmp/email-body.html` contains:
```html
<p>Hi all,</p>
<p>Following Thursday's session, I've put together a reading list...</p>
```

Expected output:
```
✓ Draft saved (id: AAMkADQ...)
  Subject : Engineering 2.0 — Reading & Resources
  To      : colleague@company.com, ...
  Open Outlook → Drafts to review and send.
```
