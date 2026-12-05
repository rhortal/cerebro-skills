# Granola Archiver — Troubleshooting

Loaded from `SKILL.md` when the Granola MCP tools error or the transcript script fails. Text moved verbatim from SKILL.md (1 Dec 2026).

### MCP tools returning errors or not responding

**Green tick ≠ authenticated.** The Granola MCP can show as connected in `/mcp` while actually requiring re-authorisation.

**First step when anything goes wrong:**
1. Run `/mcp` in the session
2. Re-authenticate Granola even if it shows a green tick
3. Retry

### Transcript script fails

Check that the script is executable:
```bash
chmod +x "$CLAUDE_PROJECT_DIR/Claude System/Skills/cerebro-granola-archiver/scripts/granola-append-transcript.sh"
```

If the Granola app hasn't been opened recently, the local cache may be stale. The script will fall back gracefully with a placeholder note.
