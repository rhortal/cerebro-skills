# Composio — Troubleshooting

Loaded from `SKILL.md` when a Composio script or call fails. Text moved verbatim from SKILL.md (1 Dec 2026).

| Issue | Fix |
|-------|-----|
| `getEntity is not a function` | Use `createClient()` / `graphGet()` — not `client.getEntity()` |
| `proxyExecute is not a function` on connectedAccounts | `proxyExecute` is on `client.tools`, not `client.connectedAccounts` |
| `InefficientFilter` error | Remove `contains(subject,...)` — filter client-side instead |
| `BadRequest` on attachment | Remove `$select` from attachment endpoint |
| Timeout on large attachment | Use `createClient(120000)` (2-minute timeout) |
| No emails returned | Check OData filter syntax; verify `isRead eq false` logic |
| Auth expired / null account | Re-authenticate via Composio dashboard |
| Toolkit slug returns null | Use **lowercase** slug: `'outlook'` not `'OUTLOOK'` |
| Module not found | Ensure `node_modules/` present in `cerebro-composio/` — never npm install elsewhere |
