---
name: cerebro-holiday-refresh
description: Cloud-routine skill. Re-checks the official Spanish (BOE), Catalan (DOGC) and Barcelona public-holiday sources and updates Claude System/References/public-holidays.md when they change. Runs unattended on the 1st of every month. Silent unless something changed or a source could not be fetched.
model: sonnet
version: 1.0.0
tags: [cerebro, holiday, cloud-routine, reference]
---

<!-- model: sonnet because it reads legal text in two languages and decides whether a list really changed; haiku risks confident wrong edits to a file that gates the cloud routines. -->

# Cerebro Holiday Refresh

Keeps `Claude System/References/public-holidays.md` in line with the official calendars. The file gates `cerebro-holiday-check`, so a wrong date makes a routine skip a working day or run on a holiday. Prefer leaving the file untouched over guessing.

Runs as the claude.ai routine `cerebro-holiday-refresh`, 07:00 UTC on the 1st of each month (08:00 in winter, 09:00 in summer, Europe/Madrid; the exact hour does not matter). Work only in `cerebro-work/`. Never send email. Never post to any channel. The only message allowed is the one-line Slack DM to [USER] described at the end.

## 0. Setup

```bash
git fetch origin main && git checkout -B main origin/main
git config user.name "[USER]" && git config user.email "you@gmail.com"
```

The identity line stops the container committing as `Claude <noreply@anthropic.com>` (no-attribution rule, found 2 Dec 2026). After committing, check `git log -1 --format="%an <%ae> / %cn <%ce>"`; if either still says Claude, run `git commit --amend --no-edit --reset-author` before pushing.

No feature branches. Determine `TODAY` with `date +%F` and `YEAR` from it. Read the reference file in full, including its "Official sources" table.

## 1. Fetch the official sources

For each year in {`YEAR`, `YEAR+1`} fetch the primary text. Use `curl -sL` first, then WebFetch if curl fails or returns an unreadable page. PDFs: save to a scratch directory and run `pdftotext -layout`.

| Level | What to check | Where |
|---|---|---|
| Spain | The BOE resolution of the Dirección General de Trabajo listing the labour holidays for the year, "por la que se publica la relación de fiestas laborales para el año N". Published each October for the next year. | Search boe.es for the title; the XML form is `https://www.boe.es/diario_boe/xml.php?id=<BOE-A id>` |
| Catalonia | The Ordre of the Departament d'Empresa i Treball "per la qual s'estableix el calendari oficial de festes laborals a Catalunya per a l'any N". Published in spring of the previous year. | DOGC, found through https://cido.diba.cat/calendaris-oficials |
| Catalan local holidays | The Ordre "per la qual s'estableix el calendari de festes locals a Catalunya per a l'any N" plus any amending Ordre ("de modificació"). Published in December of the previous year, amended in January. Find the line for Barcelona (Barcelona is one municipality; its two days appear under comarca Barcelonès). | DOGC via cido.diba.cat |
| Barcelona | The Ajuntament's page of holidays, as a cross-check. | https://ajuntament.barcelona.cat/hisenda/ca/informacio-general/calendari-de-festius-dies-inhabils |

Catalonia's official list is authoritative for what [USER]'s team gets off. The BOE list is the national frame. Where they differ, follow the Catalan order and say so in the commit message.

## 2. Decide whether anything changed

Compare against the reference file for each year:

- A holiday date or weekday that differs from the table.
- A holiday added or removed (including a Sunday holiday that a new order moves to Monday, which Catalonia has not done so far).
- A provisional row (`No (provisional)`) now confirmed or contradicted, most likely in December when the local-holiday order for the next year appears.
- Next year's official list is published but missing from the file.
- A source URL now returns 404 or a different instrument; update the sources table if you can find the replacement.

If nothing changed and every source was fetched, **stop**. Do not edit, commit or message. Do not touch the `verified:` date.

## 3. Update the file

Edit in place, keeping its structure.

1. Update the "Upcoming" table. Keep only holidays from today onward, plus whichever are needed to show weekend cases for the next 12 months. Weekday rows get `Yes`; weekend rows get `No (Saturday)` or `No (Sunday)`; unconfirmed rows get `No (provisional)`.
2. Update the "Already passed in <YEAR>" paragraph at the new year's rollover.
3. Update the "Official sources" table with new instruments, ids and URLs.
4. Set `verified:` in the frontmatter and the "Verified" line to `TODAY`.
5. Weekdays: compute with `date -d` or Python, never by hand.
6. Do not touch anything outside `public-holidays.md` and this skill's own `last-run.md`.

Do a sanity pass before committing: every weekday date has the correct day name, Easter-linked dates are consistent (Good Friday = Easter minus 2 days, Easter Monday = Easter plus 1, Whit Monday = Easter plus 50), and no date appears twice.

## 4. Commit and push

```bash
git add "cerebro-work/Claude System/References/public-holidays.md"
git commit -m "cerebro-cloud: refresh public holidays (<what changed>)"
git pull --rebase origin main && git push origin main
```

No feature branches, no pull request. On a rebase conflict, retry once, then stop and report it in the DM.

## 5. Slack DM (only when something changed or failed)

Send one Slack DM to [USER] (`channel_id: "YOUR_SLACK_USER_ID"`, his own user id, never a channel) with `mcp__claude_ai_Slack__slack_send_message`:

- Changed: `Holiday refresh <TODAY>: <one line on what changed, with dates>.`
- A source could not be fetched or parsed: `Holiday refresh <TODAY> FAILED: <which source, error>.`

If nothing changed and nothing failed, send nothing. Write `last_run: <TODAY>` and `result: unchanged|updated|failed` to `Claude System/Skills/cerebro-holiday-refresh/last-run.md` only when you also committed something; an unchanged month leaves the repository untouched.

## Notes

- The routine cron is in UTC. Madrid clocks change on the last Sunday of March and October, so the local hour shifts by one. Harmless for a monthly check.
- The routines API has no year field. This routine recurs forever; that is intended.
- Barcelona's local-holiday pattern: Whit Monday (Segona Pasqua) plus 24 September (La Mercè). Use it only to fill provisional rows, and mark them provisional.
