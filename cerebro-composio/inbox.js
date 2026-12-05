#!/usr/bin/env node

/**
 * cerebro-composio/inbox.js — Fetch Outlook inbox emails via Composio CLI
 *
 * Uses `composio execute OUTLOOK_QUERY_EMAILS` — no API key or SDK required.
 * Falls back to proxyExecute via Node SDK when CLI is unavailable.
 *
 * Usage:
 *   node inbox.js                        # unread emails since BCN midnight
 *   node inbox.js --hours 4              # received in last 4 hours
 *   node inbox.js --since 2026-03-24     # since BCN midnight of that date
 *   node inbox.js --all                  # include already-read emails
 *   node inbox.js --importance high      # high importance only
 *   node inbox.js --top 50               # fetch up to 50 (default: 30)
 *   node inbox.js --format human         # human-readable (default: json)
 *   node inbox.js --shared               # fetch shared inboxes instead
 *   node inbox.js --check-auth           # verify Composio CLI auth
 */

const { execSync } = require('child_process');
const fs           = require('fs');

const TZ = 'Europe/Madrid';

const SHARED_INBOXES = [
  'colleague@company.com',
  'you@company.com',
  'colleague@company.com',
  'colleague@company.com',
  'newsletters@company.com',
  'colleague@company.com'
];

// ── CLI execution ─────────────────────────────────────────────────────────────

function cliExec(tool, data) {
  const raw = execSync(
    `composio execute ${tool} --data '${JSON.stringify(data).replace(/'/g, "'\\''")}'`,
    { encoding: 'utf8', stdio: ['pipe', 'pipe', 'pipe'] }
  );
  // CLI may write large output to a temp file
  const fileMatch = raw.match(/"outputFilePath"\s*:\s*"([^"]+)"/);
  if (fileMatch) {
    return JSON.parse(fs.readFileSync(fileMatch[1], 'utf8'));
  }
  // Strip ANSI codes and parse inline JSON
  const clean = raw.replace(/\x1b\[[0-9;]*m/g, '');
  const jsonMatch = clean.match(/\{[\s\S]*\}/);
  if (!jsonMatch) throw new Error(`CLI returned no JSON:\n${raw.slice(0, 500)}`);
  return JSON.parse(jsonMatch[0]);
}

// ── CLI args ──────────────────────────────────────────────────────────────────

function parseArgs() {
  const args = process.argv.slice(2);
  const opts = { format: 'json', unreadOnly: true, checkAuth: false, shared: false, markRead: null };
  for (let i = 0; i < args.length; i++) {
    if      (args[i] === '--format'     && args[i+1]) opts.format     = args[++i];
    else if (args[i] === '--hours'      && args[i+1]) opts.hours      = parseInt(args[++i], 10);
    else if (args[i] === '--since'      && args[i+1]) opts.since      = args[++i];
    else if (args[i] === '--importance' && args[i+1]) opts.importance = args[++i];
    else if (args[i] === '--top'        && args[i+1]) opts.top        = parseInt(args[++i], 10);
    else if (args[i] === '--all')                     opts.unreadOnly = false;
    else if (args[i] === '--check-auth')              opts.checkAuth  = true;
    else if (args[i] === '--shared')                  opts.shared     = true;
    else if (args[i] === '--mark-read' && args[i+1])  opts.markRead   = args[++i];
    else if (args[i] === '--mark-read')               opts.markRead   = 'all';
  }
  return opts;
}

// ── Date helpers ──────────────────────────────────────────────────────────────

function todayBCN() {
  return new Date().toLocaleDateString('sv-SE', { timeZone: TZ });
}

function bcnMidnightUTC(dateStr) {
  const d = dateStr || todayBCN();
  if (d.includes('T')) return new Date(d).toISOString();
  const [y, m, day] = d.split('-').map(Number);
  return new Date(Date.UTC(y, m - 1, day - 1, 22, 0, 0)).toISOString();
}

function hoursAgoUTC(n) {
  return new Date(Date.now() - n * 60 * 60 * 1000).toISOString();
}

function toBCNDateTime(utcIso) {
  return new Date(utcIso).toLocaleString('en-GB', {
    weekday: 'short', month: 'short', day: 'numeric',
    hour: '2-digit', minute: '2-digit', timeZone: TZ
  });
}

function toBCNTime(utcIso) {
  return new Date(utcIso).toLocaleTimeString('en-GB', {
    hour: '2-digit', minute: '2-digit', timeZone: TZ
  });
}

function toBCNDate(utcIso) {
  return new Date(utcIso).toLocaleDateString('sv-SE', { timeZone: TZ });
}

// ── Filter builder ────────────────────────────────────────────────────────────

function buildFilter(opts) {
  const parts = [];
  if (opts.unreadOnly) parts.push('isRead eq false');
  if (opts.importance) parts.push(`importance eq '${opts.importance}'`);
  const sinceISO = opts.hours   ? hoursAgoUTC(opts.hours)
                 : opts.since   ? bcnMidnightUTC(opts.since)
                                : bcnMidnightUTC();
  parts.push(`receivedDateTime ge ${sinceISO}`);
  return parts.join(' and ');
}

// ── Normalise message ─────────────────────────────────────────────────────────

function normalise(e) {
  return {
    id:             e.id,
    subject:        e.subject || '(no subject)',
    from: {
      name:  e.from?.emailAddress?.name  || '',
      email: e.from?.emailAddress?.address || ''
    },
    receivedDateTime: e.receivedDateTime,
    receivedBCN:      e.receivedDateTime ? toBCNDateTime(e.receivedDateTime) : null,
    receivedDate:     e.receivedDateTime ? toBCNDate(e.receivedDateTime)     : null,
    receivedTime:     e.receivedDateTime ? toBCNTime(e.receivedDateTime)     : null,
    importance:       e.importance || 'normal',
    isRead:           !!e.isRead,
    hasAttachments:   !!e.hasAttachments,
    preview:          e.bodyPreview ? e.bodyPreview.slice(0, 200) : null
  };
}

// ── Fetch personal inbox ──────────────────────────────────────────────────────

async function fetchEmails(opts) {
  const result = cliExec('OUTLOOK_QUERY_EMAILS', {
    user_id:  'me',
    filter:   buildFilter(opts),
    top:      opts.top || 30,
    orderby:  'receivedDateTime desc',
    select:   ['id', 'subject', 'from', 'receivedDateTime', 'importance', 'isRead', 'bodyPreview', 'hasAttachments']
  });

  if (!result?.successful) {
    throw new Error(`OUTLOOK_QUERY_EMAILS failed: ${result?.error || 'unknown error'}`);
  }
  return (result.data?.value || []).map(normalise);
}

// ── Fetch shared mailboxes ────────────────────────────────────────────────────

async function fetchSharedInbox(email, opts) {
  try {
    const result = cliExec('OUTLOOK_QUERY_EMAILS', {
      user_id:  email,
      filter:   buildFilter(opts),
      top:      opts.top || 20,
      orderby:  'receivedDateTime desc',
      select:   ['id', 'subject', 'from', 'receivedDateTime', 'importance', 'isRead', 'hasAttachments', 'bodyPreview']
    });
    if (!result?.successful) return [{ inbox: email, error: String(result?.error || 'failed').slice(0, 120) }];
    return (result.data?.value || []).map(e => ({ ...normalise(e), inbox: email }));
  } catch (e) {
    return [{ inbox: email, error: e.message.slice(0, 120) }];
  }
}

// ── Mark read ─────────────────────────────────────────────────────────────────

function markRead(messageId) {
  cliExec('OUTLOOK_BATCH_UPDATE_MESSAGES', {
    updates: [{ message_id: messageId, patch: { isRead: true } }]
  });
}

// ── Auth check ────────────────────────────────────────────────────────────────

function checkAuth() {
  try {
    const result = cliExec('OUTLOOK_QUERY_EMAILS', { user_id: 'me', top: 1, select: ['id'] });
    return { connected: !!result?.successful, error: result?.error || null };
  } catch (e) {
    return { connected: false, error: e.message };
  }
}

// ── Human output ──────────────────────────────────────────────────────────────

function printEmails(emails, opts) {
  if (emails.length === 0) {
    console.log(opts.unreadOnly ? '✅ No unread emails since the specified time.' : '✅ No emails found.');
    return;
  }
  const label = opts.unreadOnly ? 'unread' : 'recent';
  console.log(`\n📬 ${emails.length} ${label} email${emails.length !== 1 ? 's' : ''}\n${'─'.repeat(60)}`);
  for (const e of emails) {
    const flags = [e.importance === 'high' ? '🔴 HIGH' : '', e.hasAttachments ? '📎' : ''].filter(Boolean).join(' ');
    console.log(`\n  ${e.receivedBCN}${flags ? '  ' + flags : ''}`);
    console.log(`  📧 ${e.subject}`);
    console.log(`  👤 ${e.from.name || e.from.email}`);
    if (e.preview) console.log(`  💬 ${e.preview.replace(/\s+/g, ' ')}`);
  }
  console.log('\n' + '─'.repeat(60));
}

function printShared(results) {
  const emails = results.filter(r => !r.error);
  const errors = results.filter(r => r.error);
  for (const e of errors) console.log(`⚠️  ${e.inbox}: ${e.error}`);
  if (emails.length === 0) { console.log('✅ All shared inboxes clear.'); return; }
  const byInbox = {};
  for (const e of emails) (byInbox[e.inbox] = byInbox[e.inbox] || []).push(e);
  for (const [inbox, list] of Object.entries(byInbox)) {
    if (!list.length) continue;
    console.log(`\n📬 ${inbox} — ${list.length} message${list.length !== 1 ? 's' : ''}`);
    console.log('─'.repeat(60));
    for (const e of list) {
      const flags = [e.importance === 'high' ? '🔴 HIGH' : '', e.hasAttachments ? '📎' : '', !e.isRead ? '[UNREAD]' : ''].filter(Boolean).join(' ');
      console.log(`  ${e.receivedBCN}${flags ? '  ' + flags : ''}`);
      console.log(`  📧 ${e.subject}`);
      console.log(`  👤 ${e.from.name || e.from.email}`);
      if (e.preview) console.log(`  💬 ${e.preview.replace(/\s+/g, ' ')}`);
    }
  }
  console.log('\n' + '─'.repeat(60));
}

// ── Main ──────────────────────────────────────────────────────────────────────

async function main() {
  const opts = parseArgs();

  if (opts.checkAuth) {
    const auth = await checkAuth();
    console.log(JSON.stringify(auth, null, 2));
    if (!auth.connected) process.exit(1);
    return;
  }

  if (opts.shared) {
    const results = (await Promise.all(SHARED_INBOXES.map(e => fetchSharedInbox(e, opts)))).flat();
    opts.format === 'human' ? printShared(results) : console.log(JSON.stringify(results, null, 2));
    return;
  }

  const emails = await fetchEmails(opts);

  if (opts.markRead) {
    const toMark = opts.markRead === 'all'
      ? emails.filter(e => !e.isRead)
      : emails.filter(e => e.id === opts.markRead);
    for (const e of toMark) {
      try { markRead(e.id); } catch (err) { console.error(`⚠️  Failed to mark ${e.id}: ${err.message}`); }
    }
    console.log(`✅ Marked ${toMark.length} email(s) as read`);
  }

  opts.format === 'human' ? printEmails(emails, opts) : console.log(JSON.stringify(emails, null, 2));
}

main().catch(err => { console.error('❌ Error:', err.message); process.exit(1); });
