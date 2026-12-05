# Workload — Excel timesheet build commands and output

Loaded from `SKILL.md` in Step 6, when building the Excel timesheet. Text moved verbatim from SKILL.md (1 Dec 2026).

```bash
# Use a venv — never install system-wide
python3 -m venv /tmp/venv-workload
/tmp/venv-workload/bin/pip install openpyxl

/tmp/venv-workload/bin/python \
  ".claude/skills/cerebro-workload/scripts/build_timesheet.py" \
  --config /tmp/workload-config.json \
  --out "$HOME/Downloads/Workload_Allocation_$(date +%Y-%m-%d).xlsx"
```

Output: `~/Downloads/Workload_Allocation_YYYY-MM-DD.xlsx` with four sheets:
- **Allocation** — initiatives × weeks, totals, avg/week, % of time; TOTAL row hits target
- **Meetings vs Focus** — scheduled vs heads-down split per week
- **Detail** — editable input matrices (blue cells); Allocation recalculates on edit
- **Methodology & Sources** — derivation, leave notes, caveats
