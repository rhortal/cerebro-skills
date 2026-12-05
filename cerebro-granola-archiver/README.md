# Granola Archiver Skill

Archives Granola meeting summaries and transcripts into `Work/Meetings/` in the vault.

**⚠️ Largely superseded** — the `granola-sync` plugin syncs notes + transcripts straight into `Work/Granola/` on every run. See the warning at the top of SKILL.md before using this.

See **SKILL.md** for the full workflow Claude follows.

## Scripts

- **`scripts/granola-copy-transcript.sh`** — copies a synced `Work/Granola/*-transcript.md` into the archive with `cp`, never reading it; exit 2 means no local file, so fall back to the Granola MCP. (`granola-append-transcript.sh` is retired.)
- **`scripts/sync_granola.py`** — gap analysis helper; compares Granola's meeting list against what's already archived.

## References

- **`references/archiving-procedures.md`** — step-by-step procedures for various archiving scenarios (full week, targeted subset, batch processing).
