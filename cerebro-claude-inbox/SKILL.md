---
name: cerebro-claude-inbox
description: Use when checking [USER]'s work email on work-machine — checks claude-inbox@company.com for forwarded emails containing instructions. Run every time work email is reviewed.
version: 1.0.0
tags: [cerebro, inbox, outlook, work, tasks]
---

# Cerebro Claude Inbox

> **Microsoft 365 approval timeout → Composio:** if any Microsoft 365 MCP call (mail, drafts, calendar, Teams, SharePoint, OneDrive) times out waiting for approval, or the MCP fails, redo it with the Composio CLI. An explicit denial is never routed around, and anything that reaches other people still needs [USER]'s approval in chat first. Details: `Claude System/References/outlook-mcp.md` → "Approval timeout → Composio".

Checks `claude-inbox@company.com` — [USER]'s forwarded-task inbox. [USER] forwards emails here with instructions in the body. Read and execute anything unread.

**Work machine only (work-machine).** Never send from this inbox — read-only.

## When to Run

Every time work email is reviewed: daily-prep, lunch-check, session-review, or any ad-hoc email check.

## How to Check

### MCP (Preferred — work-machine only)

```
mcp__claude_ai_Microsoft_365__outlook_email_search
  mailboxOwnerEmail: "claude-inbox@company.com"
  afterDateTime: [lastProcessed from .tracker.json]
  order: "oldest"
  limit: 20
```

Uses delegated access via the Anthropic Outlook MCP. After processing, update `.tracker.json` with the receivedDateTime of the last message + 1ms.

### Node Script (Fallback)

```bash
node "Claude System/Skills/cerebro-claude-inbox/check.js"
```

Fetches from the delegated `claude-inbox@company.com` mailbox via Composio.

## What to Do With Each Message

Each unread message is a task. For every message found:

1. **Read the body** — [USER]'s instruction is in the forward text above the original email
2. **Execute the instruction** — treat it the same as a direct user request
3. **Report back** — summarise what you did for each message

**Pattern:** "Here's [email context]. [Instruction]."
- e.g. *"Here's new information about the team away day. Create / update the plan."*

## If Inbox is Empty

One line is enough: "Claude inbox clear."

## Key Details

- **Connected account:** `OUTLOOK_ID` (`YOUR_COMPOSIO_ACCOUNT_ID`) — same as all other Outlook access
- **API endpoint:** `/v1.0/users/claude-inbox@company.com/mailFolders/inbox/messages`
- **Never use** `USER_ID` for this inbox — it requires `OUTLOOK_ID` (delegated access)
- **Never send** from this inbox — `rhmcerebro` is receive-only
