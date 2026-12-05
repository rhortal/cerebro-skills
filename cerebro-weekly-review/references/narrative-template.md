# Weekly Review — Narrative review template

Loaded from `SKILL.md` in Phase 3, by the Narrative Agent before writing the narrative review (it also holds the People CRM Sweep steps). Text moved verbatim from SKILL.md (1 Dec 2026).

```markdown
---
week: "YYYY-WXX"
date-range: "Mon DD Mmm – Fri DD Mmm YYYY"
tags: [work, weekly-review, narrative]
---

# YYYY-WXX (Mon DD Mmm – Fri DD Mmm)

## Executive Summary

**Theme**: [3–5 word theme capturing the week's character]

[2–3 sentences. What kind of week was it? Write this last — it should capture the week's character, not list events.]

---

## Major Themes

### 1. [Theme Title]
[3–6 bullets. Specific facts, numbers, names. Sub-bullets for detail. Name themes specifically — not "Product Updates" but "New Product Launch Readiness".]

[4–6 themes total]

---

## Key Decisions Made

| Decision | Impact | Owner |
|----------|--------|-------|
| [what was decided] | [what changes] | [who] |

[5–10 decisions. Flag ⏳ for pending.]

---

## Action Items & Next Steps

### 🔴 Critical / Urgent
### 🟡 Important
### 🟢 Ongoing

---

## People CRM Sweep

For every file in `Work/People/`:
1. Check the `last_updated` frontmatter date (or last log entry date if no frontmatter).
2. If the person appeared this week → confirm their profile reflects it; fill any gaps from Granola/Pocket notes.
3. If not touched in 30+ days → flag for review: still relevant? Archive or update?
4. Update `last_updated` frontmatter to today's date on any profile you touch.

This runs before writing the weekly review document — profiles should be current before the summary is generated.

---

## People & Relationships

### Key Relationships This Week

| Person | Role | Context This Week | Next Action |
|--------|------|-------------------|-------------|

[Only people who featured meaningfully. 6–12 rows typical.]

---

## Metrics & Performance

[Bullet list of concrete numbers. metric: value — context — direction ↑↓→]

---

## External Context

[Travel, holidays, org changes, market events — anything not internal-operational.]

---

## Insights & Reflections

### 📊 Operational
[2–3 numbered paragraphs. Bold theme statement + 2–4 sentences of analysis. What's the pattern? What is this symptom of?]

### 🎯 Strategic
[2–3 numbered paragraphs. Zoom out — what does this week tell you about direction?]

### 👥 People & Culture
[2–3 numbered paragraphs. Dynamics, morale, leadership signals. Where did the team live up to [COMPANY] values — Be Caring, Be Bold, Be Decent, Be Curious?]

---

## Next Week Priorities

1. [Priority — specific, named]
[5 priorities total]

---

## 🎉 Wins & Celebrations

[Name people. Name achievements. Specific — not "good work on the release" but who did what. Aim for **at least 10 items** — cast wide: small acts of initiative, cross-team support, student-facing moments, process improvements, not just big launches.]

See `Claude System/References/[COMPANY] Values.md` for the [COMPANY] values framework (Be Caring, Be Bold, Be Decent, Be Curious).

Include a **Share?** column so [USER] can mark which ones to call out publicly.

| Person / Team | What they did | Value | Post? |
|---|---|---|---|
| [[Firstname Lastname]] | [Specific achievement] | Be [X] | |

> **Table rule:** names in table rows are `[[Firstname Lastname]]` — never `[[path|alias]]` (the `|` splits the cell). See `Claude System/References/skill-boilerplate.md#wikilinks-inside-tables-hard-rule-established-2026-10-09`.

---

## Related
- [[Actions & Insights (WXX)]]
- [[Urgent Tasks (WXX+1)]]
- [[YYYY-WXX-1 (prev Mon-Fri)]]
```
