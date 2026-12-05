# Session Review — Shared Granola Notes Import steps

Loaded from `SKILL.md` in Phase 2a, when `📝 Notes for` share emails from `notifications@mail.granola.ai` have arrived since the tracker's last run. Text moved verbatim from SKILL.md (1 Dec 2026).

**Steps:**

1. **Find share emails since last run:**
   ```
   mcp__claude_ai_Microsoft_365__outlook_email_search
     sender: "notifications@mail.granola.ai"
     afterDateTime: <last_run date, or omit on first run>
     order: "oldest"
   ```
   Keep only messages whose subject starts `📝 Notes for "..."` — Granola also sends product announcements and workspace-membership emails from the same address; skip those.

2. **For each share email:**
   a. `read_resource` the full message body (`mail:///messages/{id}`) and extract the note's own link — the `href` on the **title anchor** (the `<h1>`/note-title link), not the header logo link or the footer social links.
   b. Resolve it: `curl -sL -o /tmp/... -w '%{url_effective}\n%{http_code}\n' "<safelink>"`. A `notes.granola.ai/d/<uuid>` result with `200` means it resolved. A `400`/`Bad Request` (confirmed in both curl and a live Chrome navigation) means the token has expired — Granola/SafeLinks share links do not stay valid indefinitely (a ~6-month-old one was confirmed dead on 2026-09-23; treat anything past a couple of months as at-risk and prioritize processing the backlog promptly rather than letting it accumulate).
   c. Extract the sharer's name and note title from the email body (e.g. "[Colleague] shared meeting notes with you.").

3. **Cross-check for an existing capture — merge, don't duplicate.** Search `Work/Granola/` for a file already covering this meeting: match on title, and on date (same day as the email, or the note's own displayed date — e.g. "Thu, Aug 20"). Recurring meeting titles need the date match too, not just the title.
   - **Existing capture found** ([USER]'s own plugin-synced note for the same meeting) → this is a duplicate; the meeting is already covered. Do not create a second file. Just log it as checked/merged in the last-run tracker.
   - **No existing capture** → continue to step 4.

4. **Resolve attendees from the calendar, not the note.** The shared note itself rarely lists a full attendee set. Search [USER]'s Outlook calendar for an event matching the title and date (`mcp__claude_ai_Microsoft_365__outlook_calendar_search`), and use its `attendees` list, resolved to full names (check `Work/People/` for existing profiles; otherwise use the email's name part, capitalized).

5. **Get the full content:**
   - **Link resolved** → open the `notes.granola.ai/d/<uuid>` URL in Chrome (`navigate` + `get_page_text`) for the complete note, not just the email's truncated preview.
   - **Link expired** → salvage whatever content survived in the email's own body preview (Granola embeds a partial rendering directly in the notification email before the "Read more in Granola" fade-out) — better than nothing, but only ever partial.

6. **Write the note**, matching the plugin's own frontmatter shape (see any existing `Work/Granola/*.md` file for the exact fields) plus a callout explaining the provenance:
   - `granola_id: shared_<uuid>` (prefixed so it can never collide with a real plugin-synced id), or `shared_unresolved_expired-link` when the link never resolved
   - `attendees:` from the calendar (step 4), not the note
   - A `> [!note]` (or `[!warning]` if content is partial) callout at the top naming who shared it, the calendar's actual organizer if different, and — for an expired link — that the content is a partial salvage and why
   - Filename: `YYYY-MM-DD-HH-MM-SS-Title.md`, timestamped from the calendar event's actual start time (or the note's own displayed date at a placeholder time if no calendar match exists)

7. **Update the tracker:**
   ```bash
   DATE=$(date "+%Y-%m-%d")
   sed -i '' "s/last_run: .*/last_run: $DATE/" "Claude System/Skills/cerebro-session-review/granola-shared-notes-last-run.md"
   ```
   Also append one line per email processed this run (title, sharer, outcome: created / merged-existing / partial-salvage) so a later run can see what already happened without re-deriving it.
