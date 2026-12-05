#!/usr/bin/env python3
"""Build a workload time-allocation timesheet (.xlsx) from a config file.

Usage:
    python build_timesheet.py --config config.json --out Workload_Allocation.xlsx

config.json schema:
    {
      "title": "Name — Workload Allocation",
      "period_label": "Weeks 19-26, 2026 ...",
      "projects": [{"name": "...", "description": "..."}, ...],
      "weeks":    [{"label": "Wk19", "dates": "May 4-8", "note": "Full week", "target": 45}, ...],
      "meetings": [[<per-week calendar hrs>], ...],   # one row per project
      "focus":    [[<per-week deep-work hrs>], ...],   # one row per project (pre-reconciliation)
      "scale_focus_to_target": true                    # optional, default true
    }

Meetings are treated as fixed (exclusive) time. Focus hours are scaled per week so each
week totals its target (concurrency reconciliation). Set scale_focus_to_target=false to
keep raw focus hours.

After running, recalc formulas with the xlsx skill helper and confirm zero errors:
    python /path/to/skills/xlsx/scripts/recalc.py <out.xlsx>
"""
import argparse, json, sys
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter


def load_config(path):
    with open(path, encoding="utf-8") as f:
        c = json.load(f)
    P, W = len(c["projects"]), len(c["weeks"])
    for key in ("meetings", "focus"):
        assert len(c[key]) == P, f"{key} must have {P} rows (one per project)"
        for r in c[key]:
            assert len(r) == W, f"each {key} row must have {W} values (one per week)"
    return c


def reconcile(meet, focus, targets, do_scale):
    """Keep meetings fixed; scale each week's focus column to hit the target total."""
    P = len(focus)
    W = len(focus[0]) if P else 0
    out = [row[:] for row in focus]
    if not do_scale:
        return out
    for j in range(W):
        mt = sum(meet[i][j] for i in range(P))
        ff = sum(focus[i][j] for i in range(P))
        room = (targets[j] if targets[j] is not None else mt + ff) - mt
        fac = (room / ff) if ff else 0
        for i in range(P):
            out[i][j] = round(focus[i][j] * fac, 1)
    return out


def build(c, out_path):
    projects = c["projects"]
    weeks = c["weeks"]
    labels = [w["label"] for w in weeks]
    dates = [w.get("dates", "") for w in weeks]
    notes = [w.get("note", "") for w in weeks]
    targets = [w.get("target") for w in weeks]
    meet = [row[:] for row in c["meetings"]]
    focus = reconcile(meet, c["focus"], targets, c.get("scale_focus_to_target", True))
    P, W = len(projects), len(weeks)

    THIN = Side(style="thin", color="BFBFBF")
    BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
    HEAD = PatternFill("solid", fgColor="1F4E78")
    SUB = PatternFill("solid", fgColor="2E75B6")
    TOT = PatternFill("solid", fgColor="D9E1F2")
    ALT = PatternFill("solid", fgColor="F2F6FB")
    WHITE = Font(name="Arial", color="FFFFFF", bold=True, size=11)
    BOLD = Font(name="Arial", bold=True, size=11)
    NORM = Font(name="Arial", size=10)
    BLUE = Font(name="Arial", size=10, color="0000FF")   # inputs
    GREEN = Font(name="Arial", size=10, color="008000")  # cross-sheet links
    BLACK = Font(name="Arial", size=10, color="000000")  # formulas
    CTR = Alignment(horizontal="center", vertical="center")
    LEFT = Alignment(horizontal="left", vertical="center", wrap_text=True)

    wb = Workbook()

    # ---- Detail sheet (editable inputs) ----
    d = wb.active
    d.title = "Detail"
    d["A1"] = "Inputs — Meeting hours (calendar) and Focus hours (post-reconciliation). Edit blue cells."
    d["A1"].font = Font(name="Arial", bold=True, size=12)
    d.merge_cells(start_row=1, start_column=1, end_row=1, end_column=W + 2)

    def block(start, title, matrix):
        d.cell(start, 1, title).font = BOLD
        hr = start + 1
        c0 = d.cell(hr, 1, "Project"); c0.font = WHITE; c0.fill = SUB
        for j, w in enumerate(labels):
            cc = d.cell(hr, 2 + j, w); cc.font = WHITE; cc.fill = SUB; cc.alignment = CTR
        tc = d.cell(hr, 2 + W, "Total"); tc.font = WHITE; tc.fill = SUB; tc.alignment = CTR
        for i, p in enumerate(projects):
            row = hr + 1 + i
            d.cell(row, 1, p["name"]).font = NORM
            d.cell(row, 1).alignment = LEFT
            for j in range(W):
                cc = d.cell(row, 2 + j, matrix[i][j]); cc.font = BLUE; cc.alignment = CTR
                cc.number_format = "0.0"
            t = d.cell(row, 2 + W)
            t.value = f"=SUM({get_column_letter(2)}{row}:{get_column_letter(1+W)}{row})"
            t.font = BLACK; t.alignment = CTR; t.number_format = "0.0"
        return hr + 1  # first data row

    meet_first = block(3, "A. Meeting hours (source: calendar)", meet)
    focus_first = block(3 + 1 + P + 2, "B. Focus / deep-work hours (reconciled)", focus)
    d.column_dimensions["A"].width = 34
    for j in range(W + 1):
        d.column_dimensions[get_column_letter(2 + j)].width = 9
    meet_rows = {i: meet_first + i for i in range(P)}
    focus_rows = {i: focus_first + i for i in range(P)}

    # ---- Allocation sheet ----
    a = wb.create_sheet("Allocation")
    a["A1"] = c.get("title", "Workload Allocation")
    a["A1"].font = Font(name="Arial", bold=True, size=14, color="1F4E78")
    a.merge_cells(start_row=1, start_column=1, end_row=1, end_column=W + 4)
    a["A2"] = c.get("period_label", "") + "   |   Weekly hours = calendar meeting time + reconciled focus time."
    a["A2"].font = Font(name="Arial", italic=True, size=10, color="595959")
    a.merge_cells(start_row=2, start_column=1, end_row=2, end_column=W + 4)

    hdr = 4
    hc = a.cell(hdr, 1, "Initiative / Project"); hc.font = WHITE; hc.fill = HEAD; hc.alignment = LEFT
    for j in range(W):
        cc = a.cell(hdr, 2 + j, f"{labels[j]}\n{dates[j]}")
        cc.font = WHITE; cc.fill = HEAD
        cc.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    ncol = 2 + W
    for off, lbl in enumerate(["Total hrs", "Avg/wk", "% of time"]):
        cc = a.cell(hdr, ncol + off, lbl); cc.font = WHITE; cc.fill = HEAD; cc.alignment = CTR

    first = hdr + 1
    ws, we = get_column_letter(2), get_column_letter(1 + W)
    for i, p in enumerate(projects):
        row = first + i
        pc = a.cell(row, 1, p["name"]); pc.font = NORM; pc.alignment = LEFT
        if i % 2:
            for col in range(1, ncol + 3):
                a.cell(row, col).fill = ALT
        for j in range(W):
            mref = f"Detail!{get_column_letter(2+j)}{meet_rows[i]}"
            fref = f"Detail!{get_column_letter(2+j)}{focus_rows[i]}"
            cc = a.cell(row, 2 + j); cc.value = f"={mref}+{fref}"
            cc.font = GREEN; cc.alignment = CTR; cc.number_format = "0.0"; cc.border = BORDER
        a.cell(row, ncol).value = f"=SUM({ws}{row}:{we}{row})"
        a.cell(row, ncol).font = BLACK; a.cell(row, ncol).alignment = CTR; a.cell(row, ncol).number_format = "0.0"
        a.cell(row, ncol + 1).value = f"=AVERAGE({ws}{row}:{we}{row})"
        a.cell(row, ncol + 1).font = BLACK; a.cell(row, ncol + 1).alignment = CTR; a.cell(row, ncol + 1).number_format = "0.0"
        for col in (ncol, ncol + 1, ncol + 2):
            a.cell(row, col).border = BORDER
    last = first + P - 1
    trow = last + 1
    a.cell(trow, 1, "TOTAL").font = BOLD; a.cell(trow, 1).fill = TOT
    for j in range(W):
        col = get_column_letter(2 + j)
        cc = a.cell(trow, 2 + j, f"=SUM({col}{first}:{col}{last})")
        cc.font = BOLD; cc.fill = TOT; cc.alignment = CTR; cc.number_format = "0.0"; cc.border = BORDER
    gt = get_column_letter(ncol)
    a.cell(trow, ncol, f"=SUM({gt}{first}:{gt}{last})").font = BOLD
    a.cell(trow, ncol).fill = TOT; a.cell(trow, ncol).alignment = CTR; a.cell(trow, ncol).number_format = "0.0"; a.cell(trow, ncol).border = BORDER
    a.cell(trow, ncol + 1, f"=AVERAGE({ws}{trow}:{we}{trow})").font = BOLD
    a.cell(trow, ncol + 1).fill = TOT; a.cell(trow, ncol + 1).alignment = CTR; a.cell(trow, ncol + 1).number_format = "0.0"; a.cell(trow, ncol + 1).border = BORDER
    a.cell(trow, ncol + 2).fill = TOT
    for i in range(P):
        row = first + i
        a.cell(row, ncol + 2).value = f"={gt}{row}/{gt}{trow}"
        a.cell(row, ncol + 2).font = BLACK; a.cell(row, ncol + 2).alignment = CTR; a.cell(row, ncol + 2).number_format = "0.0%"
    a.cell(trow, ncol + 2).value = f"={gt}{trow}/{gt}{trow}"
    a.cell(trow, ncol + 2).font = BOLD; a.cell(trow, ncol + 2).number_format = "0.0%"; a.cell(trow, ncol + 2).alignment = CTR
    nrow = trow + 1
    a.cell(nrow, 1, "Week notes").font = Font(name="Arial", italic=True, size=9, color="595959")
    for j, n in enumerate(notes):
        cc = a.cell(nrow, 2 + j, n)
        cc.font = Font(name="Arial", italic=True, size=8, color="595959")
        cc.alignment = Alignment(horizontal="center", wrap_text=True)
    a.column_dimensions["A"].width = 34
    for j in range(W):
        a.column_dimensions[get_column_letter(2 + j)].width = 9.5
    for off in range(3):
        a.column_dimensions[get_column_letter(ncol + off)].width = 9
    a.freeze_panes = "B5"

    # ---- Meetings vs Focus sheet ----
    s = wb.create_sheet("Meetings vs Focus")
    s["A1"] = "Meeting time vs Focus / deep-work time, by week"
    s["A1"].font = Font(name="Arial", bold=True, size=12, color="1F4E78")
    s.merge_cells(start_row=1, start_column=1, end_row=1, end_column=W + 2)
    h = 3
    hc = s.cell(h, 1, "Measure"); hc.font = WHITE; hc.fill = HEAD
    for j, w in enumerate(labels):
        cc = s.cell(h, 2 + j, w); cc.font = WHITE; cc.fill = HEAD; cc.alignment = CTR
    s.cell(h, 2 + W, "Total").font = WHITE; s.cell(h, 2 + W).fill = HEAD; s.cell(h, 2 + W).alignment = CTR
    rr = h + 1
    for label, rows in (("Meetings (calendar)", meet_rows), ("Focus / deep work", focus_rows)):
        s.cell(rr, 1, label).font = NORM
        for j in range(W):
            col = get_column_letter(2 + j)
            rng = f"Detail!{col}{rows[0]}:{col}{rows[P-1]}"
            cc = s.cell(rr, 2 + j, f"=SUM({rng})"); cc.font = GREEN; cc.alignment = CTR; cc.number_format = "0.0"
        s.cell(rr, 2 + W, f"=SUM({get_column_letter(2)}{rr}:{get_column_letter(1+W)}{rr})").font = BLACK
        s.cell(rr, 2 + W).alignment = CTR; s.cell(rr, 2 + W).number_format = "0.0"
        rr += 1
    s.cell(rr, 1, "Total hours").font = BOLD; s.cell(rr, 1).fill = TOT
    for j in range(W):
        col = get_column_letter(2 + j)
        cc = s.cell(rr, 2 + j, f"=SUM({col}{h+1}:{col}{rr-1})")
        cc.font = BOLD; cc.fill = TOT; cc.alignment = CTR; cc.number_format = "0.0"
    s.cell(rr, 2 + W, f"=SUM({get_column_letter(2)}{rr}:{get_column_letter(1+W)}{rr})").font = BOLD
    s.cell(rr, 2 + W).fill = TOT; s.cell(rr, 2 + W).alignment = CTR; s.cell(rr, 2 + W).number_format = "0.0"
    s.column_dimensions["A"].width = 22
    for j in range(W + 1):
        s.column_dimensions[get_column_letter(2 + j)].width = 9

    # ---- Methodology sheet ----
    m = wb.create_sheet("Methodology & Sources")
    m.column_dimensions["A"].width = 110
    lines = [
        (c.get("title", "Workload Allocation") + " — Methodology", 14, "1F4E78", True),
        ("", 10, "000000", False),
        ("Meeting hours: read from the calendar (factual, exclusive time). Personal/break items and leave excluded.", 10, "000000", False),
        ("Focus / deep-work hours: estimated from activity signals (chat, project tracker, Cowork & Claude Code history),", 10, "000000", False),
        ("  then reconciled per week so each week totals a realistic worked-hours target (meetings kept fixed). This treats", 10, "000000", False),
        ("  concurrent agent/build time as overlapping rather than additive.", 10, "000000", False),
        ("Measured Claude Code engaged-time (if used) is a floor, since only the provided project folder(s) are visible.", 10, "000000", False),
        ("", 10, "000000", False),
        ("CAVEAT: Focus-hour splits are informed estimates, not tracked time. Meeting hours are factual. Edit the blue", 10, "C00000", False),
        ("input cells on the Detail sheet to refine any allocation; the Allocation sheet recalculates automatically.", 10, "C00000", False),
    ]
    for src in c.get("source_notes", []):
        lines.append(("- " + src, 10, "000000", False))
    for i, (t, sz, clr, b) in enumerate(lines, 1):
        cc = m.cell(i, 1, t)
        cc.font = Font(name="Arial", size=sz, color=clr, bold=b)
        cc.alignment = Alignment(wrap_text=True, vertical="top")

    wb.save(out_path)
    return out_path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    cfg = load_config(args.config)
    path = build(cfg, args.out)
    print(f"Saved {path}. Now recalc with the xlsx skill helper and verify zero formula errors.")


if __name__ == "__main__":
    sys.exit(main())
