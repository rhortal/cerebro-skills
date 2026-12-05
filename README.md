# Cerebro Skills

Claude Code skills and agents for an Obsidian-based professional second brain. Each skill is an invocable `/command` that runs a structured workflow: preparing the day, checking in at lunch, closing the session, preparing 1:1s, drafting meeting minutes and more.

These are the skills I run every working day, copied from my live vault and anonymised. Names, company details, account IDs and channel IDs are replaced with placeholders (see [Adapting to your setup](#adapting-to-your-setup)). The skills still point to reference notes in my vault (`Claude System/References/…`) that aren't published, so treat them as worked examples to adapt rather than a plug-in package.

**Last synced: December 2026.** If you're just starting, begin with [cerebro-starter-kit](https://github.com/rhortal/cerebro-starter-kit).

---

## How the system is laid out now

Cerebro started as one vault. It is now three Obsidian vaults in one git monorepo:

```
Cerebro/                  ← git root (never opened as a vault)
  cerebro-work/           ← work: meetings, 1:1s, strategy, daily notes  (these skills)
  cerebro-personal/       ← personal life: home, finance, health, family
  cerebro-writing/        ← public writing: blog, newsletters
```

Each vault has its own `CLAUDE.md`, its own skills in `.claude/skills/` and its own agents in `.claude/agents/`. You start Claude Code from inside the vault you want to work in. Git is the only sync mechanism, and a phone gets the vaults through Syncthing (pointed at a vault folder, never at the git root).

This repo contains the work vault's skills and agents.

---

## What's here

### Daily rhythm

| Skill | What it does |
|-------|-------------|
| `cerebro-daily-prep` | Morning pipeline: calendar, comms, vault scan and the day's note, with extra steps on Monday, Wednesday, Thursday and Friday (`references/`) |
| `cerebro-lunch-check` | Midday reset: morning recap, inbox refresh, minutes for morning meetings, afternoon priorities |
| `cerebro-session-review` | End of day: Granola and recording scan, 1:1 notes, knowledge files, carry-overs, commit |
| `cerebro-weekly-review` | Friday synthesis: actions and insights, urgent tasks for next week, a narrative review |

### Meetings and people

| Skill | What it does |
|-------|-------------|
| `cerebro-1on1-prep` | Prepares 1:1 session entries from the calendar, Granola, inbox and Slack, one agent per person in parallel |
| `cerebro-meeting-minutes` | Drafts minutes and follow-ups with a style and channel per meeting type (leadership team, 1:1s, manager, peers, regional leads). Never sends: everything is a draft until two human checks pass |
| `cerebro-agenda-rollover` | Weekly leadership-meeting agendas in Notion: pre-fills my sections the day before, surfaces candidate topics on the morning, then creates next week's pages with open items carried forward |
| `cerebro-granola-archiver` | Archives Granola meeting notes and transcripts into the vault |
| `cerebro-open-surgery` | Posts office-hours reminders to Slack |

### Email, calendar and documents

| Skill | What it does |
|-------|-------------|
| `cerebro-composio` | Shared Composio utilities (Outlook, Gmail, Google Calendar, Teams, SharePoint), the fallback when an MCP isn't available |
| `cerebro-calendar` | Outlook calendar fallback with timezone conversion |
| `cerebro-outlook-draft` | Creates Outlook drafts with my font and signature. Never sends |
| `cerebro-claude-inbox` | Checks a dedicated inbox where I forward emails with instructions for Claude |
| `cerebro-newsletter-summary` | Summarises internal newsletters |
| `cerebro-docusign` | Finds pending DocuSign envelopes and signs them in the browser |

### Holidays

| Skill | What it does |
|-------|-------------|
| `cerebro-holiday-check` | Shared step: am I on holiday today, or back today? (public holidays, leave calendar, my own calendar) |
| `cerebro-holiday-prep` | Before leave: meeting conflicts, reschedule and delegation notes, out-of-office reply |
| `cerebro-holiday-mode` | While away: replaces the daily routines with one urgent-only scan, and a Slack DM only if something truly can't wait |
| `cerebro-holiday-refresh` | Rebuilds the public-holiday reference list from official sources |

### Maintenance and analysis

| Skill | What it does |
|-------|-------------|
| `cerebro-commit` | Stages, commits and pushes vault changes (through the `cerebro-git` agent) |
| `cerebro-vault-optimise` | Periodic audit: context cost, stale content, connections, skills |
| `cerebro-caveman` | Compresses internal vault prose to cut token costs, with the risks spelt out |
| `cerebro-workload` | Where my time went: calendar, notes and chat signals mapped to initiatives and goals, built into a timesheet |

### Agents (`agents/`)

Skills hand work to agents so that the main session stays small and each job runs on the cheapest model that does it well.

| Agent | Model | Job |
|-------|-------|-----|
| `cerebro-calendar` | Sonnet | Fetches and interprets the day's calendar |
| `cerebro-comms` | Sonnet | Triages email, Teams and Slack, and spots pre-reads that need feedback |
| `cerebro-1on1-agent` | Opus | Writes one person's 1:1 prep (one instance per person, in parallel) |
| `cerebro-obsidian-cli` | Haiku | Reads and writes notes through the `obsidian` CLI |
| `cerebro-git` | Haiku | Every git operation in the vault |
| `cerebro-composio-worker` | Haiku | Runs Composio calls whose raw output the caller interprets |

The routing rule: **Haiku** for purely mechanical work, **Sonnet** for anything that reads and interprets, **Opus** for the main session and for prose I rely on in a meeting or send. Haiku gave confident wrong answers on judgement work, so I only use it where there is nothing to judge.

Not included: skills tied to my employer's processes and design system, cloud-routine variants (`*-cloud`) and third-party skills I use alongside these (humanizer and others). Some skills mention them; skip those steps or swap in your own.

---

## Architecture

Each skill follows the same pattern:

```
cerebro-<name>/
  SKILL.md          # the skill: Claude's instructions, step by step
  references/       # detail loaded only when a step needs it (weekday extras, templates)
  *.js / *.py / *.sh  # supporting scripts called by the skill
```

Claude Code loads `SKILL.md` when you run `/cerebro-<name>` or when its description matches what you asked. Keeping weekday-specific steps and templates in `references/` keeps the always-loaded part short.

The heavy skills (daily prep, lunch check, session review, weekly review) run their data-gathering phases in parallel agents and do the synthesis in the main session.

Things I've learned the hard way are written into the skills as dated rules ("added 2026-11-16"). They read like a changelog in places, and that's deliberate: the date and the reason stop the next session undoing a fix.

---

## Dependencies

| Tool | Used for |
|------|----------|
| [Claude Code](https://claude.com/claude-code) | Runs everything |
| Microsoft 365 connector (MCP) | Outlook mail and calendar, Teams, SharePoint: the first choice on the work machine |
| [Composio](https://composio.dev) CLI | Fallback for Microsoft 365, plus Gmail, Google Calendar, Slack, OneDrive sharing |
| Slack, Notion, Granola, DocuSign MCPs | Their own jobs |
| [Granola](https://granola.ai) + a Granola sync plugin | Meeting notes into `Work/Granola/` |
| `obsidian` CLI | Vault reads and writes |
| [QMD](https://github.com/tobi/qmd) | Local search over the vault (lexical plus vector) |
| Node.js 18+ / Python 3 | Supporting scripts |

### Composio

Install the CLI, log in and connect your apps:

```bash
curl -fsSL https://get.composio.dev | sh
~/.composio/composio login
~/.composio/composio add outlook
```

The Node scripts use the SDK with an API key when the CLI isn't there (see `.env.example`). They look in the environment first, then the macOS Keychain:

```bash
security add-generic-password -a composio -s COMPOSIO_API_KEY -w "your_key_here"
```

`cerebro-composio/` is the only place `@composio/core` is installed (`cd cerebro-composio && npm install`); other scripts require it from there.

---

## Setup

1. Copy the skills you want into your vault's `.claude/skills/` and the agents into `.claude/agents/`.
2. Replace the placeholders (below).
3. Create the notes the skills expect (`Claude System/User Profile.md`, `Rules and Conventions.md`, `Name Spellings.md`, a daily note template), or remove the steps that read them.

---

## Adapting to your setup

| Placeholder | What to set |
|-------------|------------|
| `[USER]` | Your name |
| `[ROLE]`, `[COMPANY]` | Your role and company |
| `[Manager]`, `[Manager's EA]` | Your manager and their assistant |
| `[DR1]`–`[DR9]` | Your direct reports |
| `[SLT1]`–`[SLT5]` | Peers on the leadership team |
| `[MD1]`–`[MD4]` | Regional or country leads |
| `[Colleague …]` | Other colleagues mentioned in examples |
| `work-machine`, `home-machine` | Hostnames (`scutil --get LocalHostName`) |
| `YOUR_COMPOSIO_ACCOUNT_ID` | Composio connected account IDs (`~/.composio/composio connections`) |
| `YOUR_SLACK_USER_ID`, `YOUR_CHANNEL_ID` | Slack member and channel IDs |
| `you@company.com`, `claude-inbox@company.com`, `leadership-calendar@company.com` | Your addresses and shared mailboxes |
| `<ID>` | Any other ID (SharePoint site, Notion page and so on) |

Timezones default to `Europe/Madrid`; change them to yours.

---

## License

MIT
