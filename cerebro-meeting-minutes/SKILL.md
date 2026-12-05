---
name: cerebro-meeting-minutes
description: Draft and share minutes for [USER]'s meetings, with a different style and channel per meeting type — SLT weekly (minutes to the SLT plus a separate readout for his team), the AI community of practice (email to members), monthly chats with territory MDs (follow-up email to the MD), 1:1s with his direct reports (vault notes plus a short follow-up email), [Manager] trilaterals with [DR1] or [DR2] (email to [Manager] and the report), [USER]'s own 1:1 with [Manager] (vault record and email to [Manager]; the team readout comes from cerebro-manager-team-notes) and peer catch-ups (short email to the peer). Use when [USER] asks for minutes, a recap, a follow-up or "send the notes" from one of these meetings. Never sends anything itself; emails are Outlook drafts and Slack posts wait for his approval. Not for the Thursday Technology Management and Product and Tech Leadership meetings (cerebro-thursday-minutes), the [Manager] 1:1 team readout (cerebro-manager-team-notes) or the Regular Leadership Call on performance (cerebro-performance-tracker).
version: 1.0.0
model: sonnet  # judgement work: summarising discussion, attributing owners, filtering confidential items
tags: [cerebro, meetings, minutes, actions, email, slack, 1on1]
---

# Cerebro Meeting Minutes

**Template gaps:** if a document this skill writes is missing a section it needs, add the section and log the gap (`Claude System/References/skill-boilerplate.md` → Template Gaps). Never change a shared template unprompted.

Created 2026-11-06 at [USER]'s request. Standalone sibling of `cerebro-thursday-minutes`: same discipline (Granola as source, owners checked in the transcript, confidential items held back, two human checks before anything leaves), no Notion. One run handles one meeting. Safe to repeat.

## Modes (how the routines call it, added 2026-11-06)

The routines call this skill automatically: lunch check, session review and morning prep, local and cloud. [USER] can still run it by hand.

- **Routine scan.** List today's finished meetings (calendar plus Granola) that match a profile in step 1 and have no entry in state, or only `no-note`. Run steps 2–5 for each, one meeting at a time. Lunch check covers meetings that ended before it runs; session review covers the rest of the day. Morning prep only retries yesterday's `no-note` meetings (the Granola note may have synced overnight) and lists pending reviews.
- **[Manager] 1:1 has two follow-ups (added 2026-11-16).** It is a 1:1 ([Manager] 1:1 profile: vault record + email to [Manager]) and something to share with the team. In the routine scan, also: if today's [Manager] 1:1 has a synced Granola note and no `Work/Communications/YYYY-MM-DD [Manager] Catch-up - Management Team Notes.md` exists, run `cerebro-manager-team-notes`'s drafting phase (vault note only, in cloud and local alike), with or without a "Share my notes" calendar block. Publishing to Notion and posting to Slack still wait for [USER].
- **Always report, never skip silently (added 2026-11-16).** Every routine run writes a `**Minutes**:` line into the check-in it is part of (morning prep, Midday Check-in, session review), listing each of today's finished meetings with one of: drafted, waiting for review, sent, no profile, no Granola note yet (retry next run), or skipped with the reason. Write the line even when nothing matched. If a matching meeting can't be drafted, say why on that line rather than leaving it out.
- **Cloud mode** (any `-cloud` routine): do steps 2–4 and write everything **to the vault only**:
  - the vault records (1:1 file, roster, readout note or meeting note);
  - one draft file per outgoing message in `Work/Meetings/Minutes Drafts/YYYY-MM-DD <Meeting> - <channel>.md`, with frontmatter `to`, `cc`, `subject`, `channel: outlook | slack`, `slack_channel` (if Slack) and `status: vault-draft`, and the body in Markdown below it;
  - the review block in the daily note (step 6), linking each draft file;
  - `status: vault-drafted` in state.

  Cloud never creates Outlook or Slack drafts, never sends and never posts.
- **Local mode** (local routines, or by hand):
  1. Pick up every state entry with `status: vault-drafted`. Re-read each draft file from disk: [USER] may have edited it, and his version wins.
  2. Create the drafts in the right tool:
     - Outlook: draft plus Aptos restyle, as in step 5.3.
     - Slack: a draft in the channel with the Slack MCP `slack_send_message_draft`. [USER] sends it himself, so no Claude byline can appear. If that tool isn't available, leave the text in the review block for him to paste.
  3. Set the draft file's `status: in-tool` and record the draft ids in state, with `status: drafted`.
  4. For matching meetings with no cloud draft, run the whole pipeline here.

  Then run the two checks (step 6) when [USER] is in the session; otherwise leave the review block.
- **Nothing is ever sent by this skill.** [USER] sends emails from Outlook Drafts and Slack drafts from Slack. Mark `sent` once Sent Items, or the channel, shows the message.

## 0. Which meeting

- [USER] names it ("minutes for the SLT", "send [MD1] the follow-up") → find that meeting.
- No meeting named → take the most recent finished meeting today that matches a profile in step 1 and has a Granola note; if several, ask with `AskUserQuestion` (one option per meeting, newest first).
- The meeting belongs to another skill (see the description) → say so and run that skill instead.
- Read `Claude System/Skills/cerebro-meeting-minutes/state.md` (create from the template at the bottom if missing). If this meeting already has `sent` or `declined` → say so and stop unless [USER] asks to redo it.

## 1. Profiles

Match on the Granola/calendar title first, then on attendees. If nothing matches, use **Generic** and say so.

**Attendees beat titles for 1:1s (added 2026-11-16).** A meeting whose only attendees are [USER] and one person on the Team 1:1 list is that person's 1:1, whatever its title. Titles repeat across people: [DR5]'s "Weekly Catch Up with [USER]" was skipped on 16 Nov because "Weekly Catch Up" is listed as [DR7]'s.

| Profile | How to recognise it | Outputs |
|---|---|---|
| **Leadership team (SLT)** | The weekly leadership meeting series ([Manager] chairs) | (a) minutes → Outlook draft to the leadership-team members (never the organiser who only sends the invite); (b) team readout → vault note + Slack post in your team channel (`YOUR_CHANNEL_ID`) |
| **Community of practice** | A recurring cross-functional group (e.g. an AI users' group) | Outlook draft to the members on the invite |
| **MD / regional chat** | 1:1 with a regional or country lead; roster in `Work/Strategic Initiatives/MD Engagement/Roster & Cadence.md` | Outlook draft to the lead; log in their 1:1 file and the roster |
| **Team 1:1** | 1:1 with a direct report ([DR1]–[DR8]). Titles vary per person, so list each one's usual title here | Session block in `Work/1on1s/<Name>.md` + Outlook draft to the report |
| **Manager 1:1** | Your weekly 1:1 with [Manager] | Session block in `Work/1on1s/[Manager].md` (Notes, Decisions, Actions, Held back) + Outlook draft to [Manager] only, plus an optional team readout |
| **Manager trilateral** | "[Manager] / [USER] / [DRn]" (the report updates [Manager] on their team's week) | Outlook draft to [Manager] and the report; short log in the report's 1:1 file |
| **Peer catch-up** | 1:1 with a peer on the leadership team | Outlook draft to the peer |
| **Generic** | Anything else [USER] asks for | Vault note in `Work/Meetings/` + Outlook draft to attendees only if he asks |

Not covered: project calls run by others (whoever runs them sends the minutes). Do them only if [USER] asks, as Generic.

## 2. Source

- **Local:** the Granola note in `Work/Granola/` (`YYYY-MM-DD-HH-MM-SS-<title>.md`); check `Work/Pocket/` too and merge. **Summaries only, never transcripts ([USER], 4 Dec 2026).** Work from the Granola summary note (and Pocket summaries). Never read a transcript: not the local `*-transcript.md` files (deny-listed in `.claude/settings.json` to enforce this), and not through the Granola MCP (`get_meeting_transcript`, `search_transcripts`). If the summary can't settle an owner, a decision or a number, write "owner unclear" or "to confirm" and ask [USER]. If the note hasn't synced yet, use the Granola MCP summary (`search_meetings` for the date, then `get_meetings`). Match on date and start time, not exact title.
- **Cloud:** the clone first, then the Granola connector. Cloud runs stop at the drafts (step 6).
- **Also read** the prep for the meeting if it exists (e.g. `Work/Meetings/<date> SLT - … (Prep).md`, the session block in `Work/1on1s/<Name>.md`, [Manager]'s agenda email for SLT) so the minutes follow the agenda order.
- **Acronyms: never use Granola's expansion.** Its summaries invent them (it once expanded an internal acronym to the wrong words). Check `Claude System/Name Spellings.md` → Terms and acronyms before writing any expansion.
- Use the summary note for structure, owners and decisions. Granola summaries misattribute speakers, especially on shared computers and meeting rooms (the chair's lines once came out labelled as another attendee's): attribute an action only when the summary names the owner and it fits the content, never attribute opinions, and show [USER] every inferred owner in check 1 (`Claude System/References/granola.md` → "Shared devices: speaker labels are not people"). Check numbers against screenshots in `Granola Attachments/<id>/` when they were shown on screen.
- No note → `"<Meeting> minutes: no Granola/Pocket note found — skipped"` in today's daily note, `status: no-note` in state, stop. Never write minutes from memory or the agenda alone.

## 3. Rules for every profile

- British English, "[COMPANY]" in full, names per `Claude System/Name Spellings.md` (never shorten or swap similar names).
- Outcomes, not transcript. Each action has a named owner ("[DR1] to…", "I'll…" for [USER]). Due dates only if agreed in the meeting; a date floated is not a commitment.
- Ownership words per `feedback_ownership_i_we_you`: "I" for [USER]'s own work, "you" for the recipient's, "we" only when truly shared.
- Leave out technical plumbing and side examples that don't change the outcome; keep the impact on people or the business.
- No acronyms [USER] wouldn't use with that reader; spell out on first use for external or non-technical readers.
- **Confidential, never in anything shared** (put it in the vault record under `### Held back` and name it to [USER] in check 1): unannounced roles and org redesign (new roles, reporting lines); pay, promotions before they're announced, performance, health, leave; criticism of a named person; partner finances; anything [USER] said "between us". When unsure, hold it back and ask.
- Emails: Aptos 12 restyle and [USER]'s signature via `~/Development/outlook-signature/add_signature.py <draft id>` on every draft (since 20 Nov 2026; see `cerebro-outlook-draft` and [[Outlook Email Signature]]); sign-off "Cheers" for direct reports and close peers, "Regards" otherwise; no quote marks around what people said; short paragraphs or simple bullets, no ALL-CAPS headings or report layout.
- Run the `humanizer` skill on every text that leaves the vault before showing it.
- **Recipients who work in English as a second language, or in distant time zones**: follow [[Claude System/References/Communicating with Asia colleagues|Communicating with Asia colleagues]]:
  - simple English, every acronym spelt out;
  - dates as "5 November", times in both zones;
  - the reason for each ask, no same-day deadlines;
  - "as soon as you can" or a date instead of "ASAP";
  - feedback one to one only.

  Offer Schedule send for the start of their next working day when the minutes are approved late in the Barcelona day or on a Friday afternoon.

## 4. Style per profile

**HARD RULE: every recap records decisions as well as actions ([USER], 2026-12-04).** Every recap email and Slack post, whatever the profile, has its own decisions part next to the actions: a short "What we decided" (or "Decisions") block, one line per decision, in the profile's voice. If nothing was decided, write "No decisions today" rather than leaving it out. Don't fold decisions into "what we covered" bullets, and don't hold them back unless they belong in Held back for confidentiality. The vault record always has `### Decisions` too. The profiles below say where the block goes. Where a profile lists sections without decisions (Team 1:1, [Manager] 1:1, AI community, peer catch-up, MD chat's "What we agreed"), add a decisions block before the actions.

**SLT minutes (to the SLT).** Direct, no softening or spin ([USER] doesn't "manage the message" with [Manager]). Subject: `SLT <D Month>: minutes and actions`. Opening line: "Minutes from today's SLT, following [Manager]'s agenda. Please correct anything I've got wrong." One short block per agenda item in [Manager]'s order: what was said in 1–3 bullets, then **Decision:** and **Actions:** lines with owners. Items not reached → "Not reached". End with a consolidated action list by owner. Before drafting, ask [USER] once whether [Manager's EA] or [Manager] is already sending official minutes; if so, offer to skip (a) and do only (b).

*[USER]'s own item not reached ([USER], 2026-11-06).* If [USER] prepared material for his agenda item (e.g. a slides PDF linked from the prep note) and the item was not reached or was cut short, include it in the SLT minutes under that item instead of "Not reached": one line saying the slides were prepared too close to the meeting to circulate as a pre-read, so they come with the minutes, plus the link. Share as a PDF from a restricted OneDrive folder for the SLT, view-only to the SLT members (not [Manager's EA]), never as an attachment (recipe: `Claude System/References/onedrive.md` → Sharing files; confirm recipients with [USER] first). Check the prep note and the state.md run entry for such material before drafting.

**SLT team readout (to his team).** Same pattern as `cerebro-manager-team-notes` stage 1: vault note `Work/Communications/YYYY-MM-DD SLT - Team Readout.md`, intro "Quick readout from today's SLT. What matters for Product and Tech:", one `##` per topic that touches Product and Tech (trading, market, decisions that land on our teams, asks of us), first-person, asks with deadlines in bold, and a final `## Held back — not for sharing` section. Skip SLT items with no bearing on the team. **The readout is optional ([USER], 2026-11-06):** some SLT content isn't appropriate for his team. When [USER] says so, for a given meeting or in the state.md run entry, skip (b) entirely: no readout note, no Slack draft; record `slack: declined (not for team)`. This is a valid exception, not a missed step. When the SLT content looks sensitive (org design, pay, performance of named people, unannounced decisions) and [USER] hasn't said, ask before drafting (b). The Slack post is 3–6 lines in [USER]'s voice with the key points and, if useful, a link to an ai-artifacts or SharePoint copy; tag people only when there is an ask of them.

**Community of practice (email to members).** Warm and practical; this is a community of colleagues using AI, not a management meeting. Subject: `AI community, <D Month>: notes, links and next steps`. Sections in plain words: what we covered (one short paragraph per item, with who presented), links and resources shared (tools, prompts, artifacts, ai-artifacts links), what we decided, actions with owners, and the next session date if known. Thank presenters by name. Recipients: the invite's attendees (exclude rooms).

**MD chat (email to the MD).** Tailored and collaborative: the MD runs a territory, so frame asks as proposals and questions, say what [USER] will do first, and keep it short. Subject: `Our monthly chat, <D Month>: follow-up`. Opening thanks, then "What we decided" (one line each), "What we agreed" (bullets, owner on each), "What I'll do" ([USER]'s actions), "What I need from you/your team", and the next chat (offer two or three times inside 09:30–13:30 or 14:30–17:30 Barcelona, shown in both time zones, as clickable Outlook invite links per `feedback_clickable_slot_links`) if none is booked. Also:
- Write the session's Notes, Decisions and Actions into `Work/1on1s/<MD>.md` (newest first, same block layout as the existing sessions).
- Update `Last Touchpoint`, `Next Due` and `Open Items` for that MD in `Work/Strategic Initiatives/MD Engagement/Roster & Cadence.md` (HARD RULE: no aliased wikilinks inside the table).

**Team 1:1 (vault + short email to the report).** The vault block is the full record: Notes, Decisions, Actions (both sides), `### Held back` for private items. The email is short and sounds like [USER] talking to someone on his team: "Thanks for today. Here's a quick recap of what we covered:", 3–6 bullets on what we discussed, then "What we decided:" (one line each), then "On my side, I'll…" and "On yours…". Collaborative, soften absolutes, phrase new asks as questions, no report formatting (a report-style paste once read as "AI slop"). Performance, pay, title, feedback about other people and anything personal stay in the vault only. Sign off "Cheers".

**[Manager] 1:1 (vault + email to [Manager]).** Same structure as a Team 1:1, but to [USER]'s manager: direct and factual, no softening or spin. Subject `Our 1:1, <D Month>: a quick recap`. "Thanks for today. Here's a quick recap of what we covered:", 4–7 bullets, then "What we decided:", then [USER]'s own actions (as light as he said them) and [Manager]'s as plain statements. Deals, org design and comments on individuals stay in Held back only, not even one neutral line. Open with "What Granola wrote, Claude helped digest, and here's my quick recap:". [USER]'s own commitments are firm; ask [Manager] for any material he mentioned that feeds them. Sign-off "Regards". The team readout is separate and much stricter on confidentiality (cerebro-manager-team-notes).

**[Manager] trilateral (email to [Manager] and the report).** Factual and brief; [Manager] wants what happened and what's next. Subject: `<Team> update with [Manager], <D Month>: decisions and actions`. To: [Manager] and the report; cc nobody unless [USER] asks. Content: decisions [Manager] made, feedback he gave on the update (in neutral words), actions with owners and agreed dates, open questions. Log a 3–5 line summary under that day in the report's `Work/1on1s/<Name>.md` (heading `### [Manager] trilateral`).

**Peer catch-up (email to the peer).** Peer-casual, 3–8 lines: "Thanks for the chat. To recap:" then what we decided, then who does what. Suggestions about the peer's own team or plans are phrased as questions. Flag capacity or sensitive points to [USER] in chat, not in the email.

**Generic.** Vault note `Work/Meetings/YYYY-MM-DD <Title>.md` with Summary, Decisions, Actions, Held back. Draft an email only if [USER] asks, in the SLT-minutes style.

## 5. Draft

1. Write the vault record(s) first (1:1 file, roster, readout note or meeting note) and `obsidian open path="…" newtab` the main one (always `newtab`, so it doesn't replace his active tab).
2. Recipients: from the calendar invite (`outlook_calendar_search` on the date and title, `read_resource` for attendees). Drop meeting rooms and [USER]. Look up missing addresses in Microsoft 365, don't ask. Some regions use their own email domains: list them in `Claude System/Name Spellings.md`.
3. Create each email with the Microsoft 365 MCP `outlook_create_draft` (HTML), then **in the same step, before reporting it**, restyle via Composio `OUTLOOK_UPDATE_EMAIL` with every `<p>`, `<li>`, `<ul>`, `<ol>`, `<td>` and a wrapping `<div>` set to `font-family:Aptos,Aptos_EmbeddedFont,Aptos_MSFontService,Calibri,Helvetica,sans-serif;font-size:12pt`. Check the response's subject and recipients. MCP approval timeout → create the draft via Composio instead (`Claude System/References/outlook-mcp.md`).
4. Slack (SLT readout only): create a Slack draft in `YOUR_CHANNEL_ID` with `slack_send_message_draft`, and keep the text in the review block too. Links as `<url|label>`. [USER] sends it from Slack. If he asks Cerebro to post instead, use Composio `SLACK_SEND_MESSAGE` with `markdown_text` after check 2, with the business-hours gate (no Claude byline; Slack MCP only as fallback).
5. Record in state: meeting, profile, Granola id, vault files written, draft ids, `status: drafted`.

## 6. Two checks (local session; never skipped, never carried over)

1. **Verify the notes.** Show [USER], in chat: decisions, actions with owners and dates, and every item held back. `AskUserQuestion`: `Notes verified` / `I'll correct them first` / `Later`. On corrections, re-read the vault record from disk and redraft from it.
2. **Approve what goes out.** Show each email (recipients, subject, body) and the Slack text. Both stay as drafts in Outlook and Slack for [USER] to send himself; never call `outlook_send_draft` or post unless he explicitly asks Cerebro to post (then apply the business-hours gate in `Claude System/References/slack-business-hours-gate.md`).

`Later` or an unattended/cloud run → put a review block in today's daily note under `### 💬 Drafted — not sent`:

```
#### <Meeting> minutes — review pending (meeting of D Month)
- Record: [[<vault file>]] · N actions, M decisions, K held back
- Email draft(s) in Outlook: <subject> → <recipients>
- Draft files (until a local run moves them into Outlook/Slack): [[Work/Meetings/Minutes Drafts/<file>]]
- [ ] Notes verified
```

A tick on `Notes verified` lets the next local run create the Outlook and Slack drafts without asking again. Cloud runs only write to the vault. Session review carries unticked blocks to tomorrow; a block older than seven days expires (`status: expired`).

After [USER] sends an email, mark `sent` when Sent Items shows it (check before calling anything open, per `feedback_check_sent_items_for_completed_actions`).

## 7. Report

One line per meeting under today's daily note `### 📋 Agenda Watch`, updated in place: `- <Meeting> minutes: <profile> · record [[file]] · email draft(s) ready / sent · Slack drafted / posted / n/a · held back: K`.

## Learning

Add [USER]'s corrections to a `## [USER]'s edit patterns` section here (newest first, one line each, with the date), the same way `cerebro-thursday-minutes` does. Apply them on the next run before showing a draft. Learn from the sent version: after he sends, read it from Sent Items and diff it against the draft.

## [USER]'s edit patterns

Newest first. A few examples of the kind of rule this section collects (the live version has dozens):

- **Keep recaps to your manager very short.** "Too long. He was there as well." Four one-line bullets of decisions and dates, one "From me:" sentence, one ask. The full record lives in the vault.
- **Never "What I took away".** Open with "Here's a quick recap of what we covered:".
- **First minutes to a group: say why they're coming.** "I've started to send minutes of meetings I attend, in case you find them useful. Please respond if anything is wrong."
- **Owners from a shared room are suspect.** Granola gave the chair's action to someone else on a shared meeting-room computer. An action you aren't sure was agreed becomes a question.
- **Don't overstate my commitments or positions.** A number floated as an example is not a position. Keep my own actions as light as I said them; if unsure, use the softer verb.
- **Give the reason behind a decision.** Pull the why from the summary, or ask.
- **Things the other person volunteered are their commitments.** Write them under "What you said you'd do", not as a new request.
- **Only what's relevant to the recipient.** My actions that don't touch them stay in the vault record.
- **Sometimes I skip a follow-up.** For chats that are mostly held back, offer to skip before drafting.


## state.md template

```markdown
---
tags: [cerebro, internal, tracker]
---

# cerebro-meeting-minutes — state

Do not edit by hand except to correct an error.

## Runs
<!-- Newest first:
### YYYY-MM-DD <Meeting title> (<profile>)
- granola: <id or file>, updated <ts>
- vault: [[file]], [[file]]
- held_back: ["…"]
- drafts: [{subject, to, outlook_id}]
- slack: none | drafted <ts> | posted <ts> <permalink> | declined
- notes_verified: none | <ts>
- status: vault-drafted | drafted | sent | declined | expired | no-note
-->
```
