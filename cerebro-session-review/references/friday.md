# Session Review — Friday-only steps

Loaded from `SKILL.md` on Fridays only. Text moved verbatim from SKILL.md (13 Nov 2026).

### Friday check — stale-task gate (weekly review, CRM, and the rest)

If today is Friday, before proceeding further, check each Friday-only item below. These are the things that only run when someone invokes them (or only run in the local daily prep), so they go stale silently when the morning prep came from the cloud routine or a session was skipped. Collect every one that is missing into a single list.

| Item | Check it has run | If missing |
|---|---|---|
| **Weekly review** | `ls "Work/Weekly Reviews/" \| grep "W$(date +%V)"` returns a file | Offer `/cerebro-weekly-review` first. Best done before the session review while the week is fresh. |
| **People CRM update** | `grep -l "last_interaction:.*$(date +%Y-%m-%d)" Work/People/*.md` finds profiles (or the weekly review's People CRM Sweep already ran) | Offer to run the Friday People CRM auto-update from `cerebro-daily-prep`'s Friday Extras. No approval needed once [USER] says yes. |
| **Newsletter summary** | `Work/Newsletters/$(date +%Y)-W$(date +%V).md` exists | Offer `/cerebro-newsletter-summary`. Normally runs inside the weekly review, so skip this row if the weekly review is being run now. |
| **Open Surgery reminder** | Slack `#product-barcelona` and `#engineering` show today's Friday post | Only if the 09:30 block is still on the calendar and it is before it ends: offer to run `/cerebro-open-surgery`. Otherwise skip. |
| **Monthly wins post** (first Friday of the month only; skip this row on every other Friday) | Today is the first Friday of the month (day 1 to 7), today's daily note has a `### 🏆 Wins to celebrate` draft and `#general` shows a wins post from today | Remind [USER] the draft is still unposted. Never post it without his approval. |
| **Vault maintenance** | `last_run:` in `Claude System/Skills/cerebro-vault-optimise/last-run.md` is within 30 days | Mention it is overdue, one line, no action unless asked. |

If **anything is missing**, stop and ask once, in one message, listing all missing items and offering to run them before the session review (for example: "It's Friday. The weekly review and the People CRM update haven't run yet. Want me to run them before the session review?"). Wait for [USER]'s answer before continuing. Run only the ones he agrees to. If everything has run, proceed normally without comment.

Apply the same sweep to any non-Friday item that a skill says "Run this week" if you notice it is stale, but only raise it if it is clearly overdue.

## Friday Extras (Fridays Only)

### Style Guide Sync (first Friday of the month only)

Check `Work/Tasks/Review Write Like [USER] Style Guide.md` — if today matches its `recurrence: monthly-first-friday` pattern (see the recurring-task handling in `cerebro-daily-prep`'s SKILL.md for the pattern logic), read `../cerebro-writing/Claude System/Write Like [USER] - Style Guide.html` and compare against [[Claude System/Write Like [USER] - Internal Style Guide|Write Like [USER] - Internal Style Guide]]. Pull in anything new and applicable to internal working documents (adapting for the internal inversions already noted in that guide: real data instead of de-identified, "we" for shared documents, preserved uncertainty instead of committed claims). Mark the task's checkbox done for this cycle.

If anything on the internal side looks like it should also apply to the public guide, propose it to [USER] and wait for confirmation — do not edit the cerebro-writing vault directly.

### Skill Review

Review daily workflow skills for improvements:
- `Claude System/Skills/cerebro-daily-prep/SKILL.md`
- `Claude System/Skills/cerebro-lunch-check/SKILL.md`

Assess: steps producing value? noisy/routine items? new signals to add? tool calls failing? context changes needed? Output 2–5 bullet suggestions. Implement clear improvements. Ask before structural changes.

### Weekly Review

After Granola archive complete: run `cerebro-weekly-review` skill to generate:
- Actions & Insights (WXX) — retrospective synthesis
- Urgent Tasks (WXX+1) — forward-looking task list

---

### Template Review (Fridays)

Read `Claude System/References/template-suggestions.md`. If the Open table has rows, put them to [USER] with `AskUserQuestion` (up to 4 per question, one option per row plus "Later"), each phrased as the concrete change and where it would be made. For each approved row: make the change (Notion template page, database schema or vault template), then move the row to Done with the date and "[USER]". "Later" leaves it open; "No" moves it to Done as "rejected" so it isn't raised again. Never change a template or shared schema without his approval in this session. Also ask once whether any other regularly used document has felt clumsy this week, and log it. Skip silently if the Open table is empty and nothing new came up.

### Vault Cleanup

Delete any LLVM profiling artefacts left by TypeWhisper or other instrumented binaries:
```bash
find ~/cerebro/cerebro-work -name "*.profraw" -delete 2>/dev/null; echo "profraw cleanup done"
```
