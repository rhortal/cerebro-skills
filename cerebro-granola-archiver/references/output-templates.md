# Granola Archiver — Output templates

Loaded from `SKILL.md` when presenting the gap report, writing a meeting file or creating the weekly index. Text moved verbatim from SKILL.md (1 Dec 2026).

## Gap report (Step 2)

```
## Gap Report — W08 (Feb 23–27)
- Granola meetings in range: X
- Already archived: Y
- Missing (to archive): Z

Missing:
- <title> (ID: <id>, Date: <date>)
- ...
```

## Meeting file (Step 3b)

```markdown
---
title: <Meeting Title>
date: <YYYY-MM-DD>
time: <HH:MM>
participants: [Name 1, Name 2, ...]
granola_id: <id>
tags: [work, meeting]
---

# <Meeting Title>

**Date:** <Month DD, YYYY at HH:MM>
**Participants:** <comma-separated list>

## AI Summary

<AI summary from get_meetings — verbatim>

## Notes

<Private notes from Granola, if any — omit section if empty>
```

## Weekly index (Step 4)

```markdown
---
week: YYYY-WNN
dates: Mon DD – Fri DD MMM YYYY
tags: [work, meetings, index]
---

# Meetings Index — Week NN (Mon DD – Fri DD)

| Date | Meeting | Participants | Key Topics |
|------|---------|--------------|------------|
| Mon DD | [[meeting-<id>\|<Title>]] | Name, Name | Topic 1, Topic 2 |
| ...  | ...     | ...          | ...        |

## Key Themes This Week

- <Theme 1>

## Decisions Made

- <Decision>

## Open Actions

- [ ] <Action item>
```
