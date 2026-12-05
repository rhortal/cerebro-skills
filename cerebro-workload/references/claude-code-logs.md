# Workload — Claude Code logs: measuring build time

Loaded from `SKILL.md` in Step 1, when gathering the Claude Code logs signal. Text moved verbatim from SKILL.md (1 Dec 2026).

Logs at `~/.claude-team/projects/` ([USER]'s dedicated config folder — NOT the
standard `~/.claude/projects/`, which is stale/unused). Check `~/.claude-team/projects/`
first; only fall back to `~/.claude/projects/` if it doesn't exist. These are accessible
in this session.
For each project folder in the review period:
- Parse `.jsonl` session files (skip `subagents/` dirs — overlapping time)
- Sum gaps between consecutive event timestamps, capping each gap at 20 min
- Bucket by ISO week of the earlier timestamp
- Classify session to initiative **by reading actual message content**, not by
  project folder name. The `cerebro-work` folder hosts the vault, but many sessions
  inside it are [USER] doing real initiative work (CRM, AI Transformation, product
  planning), not vault admin. Only classify a session as Other/Admin when its content
  is genuinely housekeeping (daily-prep, session-review, git commits, lunch-check)
  with no initiative-specific substance — never default to Admin just because the
  folder is cerebro-work.
- **Only match keywords against `role: "user"` message text**, never the whole jsonl
  file. Every session's system context embeds CLAUDE.md, taxonomy.md, and skill
  descriptions verbatim — these mention every initiative name repeatedly regardless
  of what the session is actually about. A raw `grep` across a full file will false-
  positive match this boilerplate (e.g. a session that never discusses CRM can still
  match "CRM" dozens of times because the taxonomy table is loaded as context). Strip
  system-role blocks and `<system-reminder>` tags before keyword matching.

This yields a **floor** for focus hours — only visible folders are counted, so it
under-reports. Never let it set a ceiling.
