# Daily Prep — Connection Health Check calls

Loaded from `SKILL.md` before Phase 1 on the work machine, when running the Connection Health Check. Text moved verbatim from SKILL.md (1 Dec 2026).

- **Outlook/O365** — `mcp__claude_ai_Microsoft_365__get_me`
- **SharePoint** — `mcp__claude_ai_Microsoft_365__sharepoint_search` (`query: "test"`, `limit: 1`). Graph API occasionally returns a transient `INTERNAL_ERROR`/500 — retry once before treating it as a real failure.
- **Slack** — `mcp__claude_ai_Slack__slack_list_user_channels` (`limit: 1`)
- **Notion** — `mcp__claude_ai_Notion__notion-get-users` (`user_id: "self"`)
- **Granola** — `mcp__granola__get_account_info` (local; `mcp__claude_ai_Granola__get_account_info` in cloud routines)
- **Teams** — `mcp__claude_ai_Microsoft_365__teams_list_chats` (`limit: 1`). Prefer this over `teams_list_teams` for this check — `teams_list_chats` / `chat_message_search` match what the Comms Agent actually calls day to day. (`teams_list_teams` needed a separate `Team.ReadBasic.All` admin-consent grant, done 2026-09-28 — see `Claude System/Connections.md` — so it now works too, but it isn't what this pipeline uses.)
- **Composio** — `~/.composio/composio whoami` (health of the fallback path every Phase 1 agent drops to on MCP failure)
