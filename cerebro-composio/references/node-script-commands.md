# Composio — Node script commands

Loaded from `SKILL.md` before running any `inbox.js`, `attachments.js`, `calendar.js` or `gmail.js` command. Text moved verbatim from SKILL.md (1 Dec 2026).

## Quick Start (Node script fallback)

```bash
# Check auth
node "Claude System/Skills/cerebro-composio/inbox.js" --check-auth

# Fetch personal today's unread emails (JSON)
node "Claude System/Skills/cerebro-composio/inbox.js"

# Human-readable
node "Claude System/Skills/cerebro-composio/inbox.js" --format human

# Since a specific date
node "Claude System/Skills/cerebro-composio/inbox.js" --since 2026-03-24

# Last 4 hours (travel mode)
node "Claude System/Skills/cerebro-composio/inbox.js" --hours 4

# Shared inboxes (lunch-check only)
node "Claude System/Skills/cerebro-composio/inbox.js" --shared --format human

# Mark specific email as read (by messageId)
node "Claude System/Skills/cerebro-composio/inbox.js" --mark-read <messageId>

# Mark ALL unread emails as read
node "Claude System/Skills/cerebro-composio/inbox.js" --mark-read all

# List attachments on an email
node "Claude System/Skills/cerebro-composio/attachments.js" --message <messageId> --list

# Download an attachment
node "Claude System/Skills/cerebro-composio/attachments.js" --message <id> --attachment <attId> --out /tmp/file.png
```

## Google Calendar

```bash
# Check auth
node "Claude System/Skills/cerebro-composio/calendar.js" --check-auth

# Today's events (default)
node "Claude System/Skills/cerebro-composio/calendar.js" --format human

# Next 3 days
node "Claude System/Skills/cerebro-composio/calendar.js" --days 3 --format human

# Next 7 days
node "Claude System/Skills/cerebro-composio/calendar.js" --days 7 --format human

# Since specific date
node "Claude System/Skills/cerebro-composio/calendar.js" --since 2026-03-28 --format human

# Check OOO today (exit code 0 = OOO found, 1 = not OOO)
node "Claude System/Skills/cerebro-composio/calendar.js" --ooo; echo "OOO=$?"

# JSON output
node "Claude System/Skills/cerebro-composio/calendar.js" --days 7 --format json
```

## Gmail

```bash
# Check auth
node "Claude System/Skills/cerebro-composio/gmail.js" --check-auth

# Fetch unread since BCN midnight (default)
node "Claude System/Skills/cerebro-composio/gmail.js" --format human

# Last 4 hours
node "Claude System/Skills/cerebro-composio/gmail.js" --hours 4 --format human

# Since specific date
node "Claude System/Skills/cerebro-composio/gmail.js" --since 2026-03-24 --format human

# Include read emails
node "Claude System/Skills/cerebro-composio/gmail.js" --all --format human

# Mark specific email as read (by messageId)
node "Claude System/Skills/cerebro-composio/gmail.js" --mark-read <messageId>

# Mark ALL unread emails as read
node "Claude System/Skills/cerebro-composio/gmail.js" --mark-read all

# JSON output
node "Claude System/Skills/cerebro-composio/gmail.js" --top 50
```
