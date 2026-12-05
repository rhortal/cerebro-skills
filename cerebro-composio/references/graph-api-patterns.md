# Composio — Graph API code patterns

Loaded from `SKILL.md` before writing or changing code that calls `proxyExecute` / `graphGet` / `graphPost`, lists or downloads attachments, reads shared mailboxes or reads SharePoint. Text moved verbatim from SKILL.md (1 Dec 2026).

## Correct proxyExecute Pattern

```js
const { createClient, OUTLOOK_ID, graphGet, graphPost } = require('./composio');

const client = createClient();          // 60s timeout (default)
const client = createClient(120000);    // 2-min timeout for attachments

// GET — use graphGet() helper, not raw proxyExecute
const data = await graphGet(client, OUTLOOK_ID, '/v1.0/me/messages?$filter=...');
// data.value = array of messages; data = single object for non-list endpoints

// POST — use graphPost() helper
const created = await graphPost(client, OUTLOOK_ID, '/v1.0/me/messages', {
  subject: 'Draft',
  body: { contentType: 'HTML', content: '<p>Hello</p>' },
  toRecipients: [{ emailAddress: { address: 'someone@example.com' } }]
});
```

## Graph API Filter Rules

```js
// ✅ WORKS — date range filter (always use this)
`receivedDateTime ge ${sinceISO} and isRead eq false`

// ✅ WORKS — then filter client-side
emails.filter(m => m.subject?.toLowerCase().includes('keyword'))

// ❌ FAILS — Graph returns InefficientFilter error
`$filter=contains(subject,'keyword')`
`$search="keyword"`    // fails on /messages without special request headers
```

## Attachment Rules (code)

```js
const { listAttachments, fetchAttachment } = require('./attachments');

// 1. List metadata (safe — no contentBytes in $select)
const list = await listAttachments(client, messageId);
// → [{ id, name, contentType, isInline, size }]

// 2. Download to disk (always use 2-min timeout client)
const longClient = createClient(120000);
await fetchAttachment(longClient, messageId, list[0].id, '/tmp/file.png');
```

## Shared Mailboxes (code)

```js
// proxyExecute to delegated mailbox
const endpoint = `/v1.0/users/${encodeURIComponent(email)}/mailFolders/inbox/messages?$filter=...`;
const data = await graphGet(client, OUTLOOK_ID, endpoint);
```

## SharePoint Access (code)

```js
const { graphGet, SHAREPOINT_ID } = require('./composio');

// List all sites
const data = await graphGet(client, SHAREPOINT_ID, '/v1.0/sites?search=*');

// Get site drive
await graphGet(client, SHAREPOINT_ID, '/v1.0/sites/yourtenant.sharepoint.com:/sites/SITENAME:/drive/root/children');
```
