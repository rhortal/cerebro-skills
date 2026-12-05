# 1:1 Prep — Per-person agent prompt template

Loaded from `SKILL.md` in Phase 1, before spawning the per-person agents (it is the prompt each agent receives). Text moved verbatim from SKILL.md (1 Dec 2026).

In the prompt below, "the table below" means the Person-specific instructions files table in `SKILL.md`, and "Candidate-pool people below" means the section of that name in `SKILL.md`; the orchestrator passes the relevant rows and rules to each agent.

> You are preparing a 1:1 session entry for [USER]'s meeting with **[Full Name]** ([email]) at [time] on [date].
>
> Complete all steps below, then write the session entry to `Work/1on1s/[Person Name].md`.
>
> **Step 1 — Read vault context (run in parallel):**
>
> a. Read `Work/People/[Full Name].md`. Extract: open `- [ ]` action items assigned to [USER] or to the person; key context, current priorities, known pain points.
>
> b. Read `Work/1on1s/[Full Name].md` (last 2 sessions only). Extract: all `- [ ]` open actions; deferred/unresolved items (blank Decisions sections, topics that didn't produce an action, explicit "TBD"/"to follow up" language); date of last session.
>
> c. Find recent Granola meeting notes involving this person:
> ```bash
> ls Work/Granola/ | grep -v transcript
> ```
> From the output, identify the 3 most recent files that include [Full Name] (check by reading — exclude `-transcript` files). Extract: commitments made, unresolved questions, action items not yet in the 1:1 file.
>
> c2. **Pocket scan** — check for recordings involving this person:
> ```bash
> find Work/Pocket/Conversations -mindepth 1 -maxdepth 1 -type d -type d 2>/dev/null | while read d; do
>   ddate=$(basename "$d")
>   [[ "$ddate" >= "$(date -v-3m '+%Y-%m-%d')" ]] && ls "$d"
> done
> ```
> For folders whose title or `summary.md` mentions [Full Name]: read `summary.md` and `action-items.md` (skip `transcript.md`). Extract: commitments, unresolved questions, action items not yet in the 1:1 file.
>
> If a Granola note and a Pocket recording match the same session (same date + overlapping time), merge their extracts rather than listing duplicates — and keep anything one caught that the other missed.
>
> d. [If person has a people/ instructions file — see table below]: Read it for additional data sources.
>
> e. Search Outlook email exchanged with this person (last 2 weeks):
> Try MCP first (`mcp__claude_ai_Microsoft_365__outlook_email_search` with `sender:`/`recipient:[email]`); fall back to Composio Graph API (use `cerebro-composio` helpers for received/sent with date filter and `$top` limit). Surface: unanswered threads, decisions promised, requests pending.
>
> [If [Manager] on a Monday]: Also read `Work/1on1s/[Manager] - Running Agenda.md` in full. **Do not select topics or write the session entry yourself.** Return the full pending list (capped at ~10, newest/highest-stakes first) to the orchestrator so [USER] can pick interactively — see "Candidate-pool people" below. Skip Step 2 entirely for this person.
>
> **Step 2 — Write the session entry:**
>
> Prepend a new session block to `Work/1on1s/[Person Name].md` (new session MUST appear after header divider, BEFORE all previous sessions).
>
> If file doesn't exist, create it with this header first:
> ```markdown
> ---
> person: [Full Name]
> role: [Role from People profile]
> frequency: [frequency from calendar pattern]
> tags: [1on1, work]
> ---
>
> # 1:1 — [[Work/People/[Name]|[Full Name]]]
>
> Running log of 1:1 meetings. Newest first.
>
> ---
> ```
>
> Then write the new session using this reliable Python approach (NOT obsidian CLI):
> ```python
> python3 - <<'EOF'
> import sys
> person = "[Person Name]"
> filepath = f"Work/1on1s/{person}.md"
> new_session = """## [D Month YYYY] — [optional theme] ([HH:MM])
> 
> ### Agenda
> 1. [Item]
> ...
> 
> ### Prep
> #### 1. [Item]
> [Full detail]
> 
> ### Notes
> <!-- Live notes during meeting -->
> 
> ### Decisions
> 
> ### Actions
> 
> ---
> """
> 
> with open(filepath, 'r') as f:
>     content = f.read()
> 
> # Find insertion point: second "---\n" (after the intro paragraph)
> parts = content.split('---\n', 2)
> if len(parts) >= 3:
>     new_content = parts[0] + '---\n' + parts[1] + '---\n' + new_session + '\n' + parts[2]
> else:
>     new_content = content + '\n\n---\n' + new_session
> 
> with open(filepath, 'w') as f:
>     f.write(new_content)
> 
> # Verify: new session heading should be first
> with open(filepath, 'r') as f:
>     lines = f.readlines()
>     for i, line in enumerate(lines[:20]):
>         if '##' in line and 'June' in line:  # or month in context
>             print(f"✅ New session found at line {i+1}: {line.strip()}")
>             break
> EOF
> ```
>
> Then build the session block structure as follows (end every Prep with the standing `#### Clear and concise check`, defined at the end of this prompt):
> ```markdown
> ## [D Month YYYY] — [optional theme] ([HH:MM])
>
> ### Agenda
> 1. [Item]
> 2. [Item]
> ...
>
> ### Prep
>
> #### 1. [Item]
> [Full detail — background, what happened, what to discuss, ask/decision needed if any]
>
> ---
>
> #### 2. [Item]
> [Full detail]
>
> ---
>
> ### Notes
> <!-- Live notes during meeting -->
>
> ### Decisions
>
> ### Actions
>
> ---
> ```
>
> **Agenda:** Clean numbered list — no inline detail. [USER] shares this in the meeting. 4–8 items. Lead urgent/time-sensitive first. Carry forward open actions and deferred decisions explicitly.
>
> **Prep:** One `####` sub-section per agenda item. Include background, relevant numbers, what happened since last session, and the specific ask or decision needed. Source from Granola, inbox, Slack. This is what [USER] reads before walking in.
>
> **Clear and concise check (standing closing item, from 26 Nov 2026):** end the Prep with `#### Clear and concise check`: "**Clear and concise check:** ask about one key message I sent them since our last 1:1 (name it): was it clear and concise, did they know what to do?" Name the specific message where you can find one (an email, Slack or Teams message from [USER] to this person since the last session: its subject or date and the ask it made); otherwise leave the line generic. Reason: coaching commitment 7 with [Colleague D] O'Hare (session 3), built in on 26 Nov. The answer goes under Notes.
>
> **Return (max 6 lines):** person name, meeting time, 2–3 key agenda items. One item per line. Skip empty categories.
