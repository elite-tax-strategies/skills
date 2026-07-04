---
name: accountingplanr-compliance-calendar
description: Use this skill whenever someone needs a filing deadline calendar built for a specific client, or needs to look up federal/state due dates by entity type — e.g. "build a filing calendar for this S-corp client", "what's due for a partnership with nexus in California and New York", "when is the extended deadline for a C-corp", or "generate a compliance calendar across our client roster". Trigger for any request to determine, list, or schedule tax/payroll/annual-report filing deadlines. Do not use for the underlying tax return preparation or planning itself — only for tracking what's due when.
---

# Compliance Calendar Builder

## When to use this skill

Use this skill to generate a sorted filing deadline calendar for a specific
client (by entity type and nexus states), or to look up federal/state due
dates directly. Pair it with the Compliance Calendar & Deadline Manager
agent persona for the surrounding firm-wide dashboard, escalation, and
staff-workload workflow — this skill produces the per-client building block
that dashboard is assembled from.

## How to use this skill

1. Confirm the client's entity type (`sole_prop`, `llc_single_member`,
   `llc_multi_member`, `partnership`, `s_corp`, `c_corp`, `nonprofit`, or
   `trust_estate`) and every state where they have nexus (formation state,
   physical presence, employees, or economic nexus).
2. Run the calendar builder:
   ```bash
   python3 scripts/build_calendar.py --entity-type s_corp --states CA,NY --client "Acme Bakery Inc."
   ```
   Add `--csv` for a spreadsheet-ready export (feed the CSV into the `xlsx`
   skill if the deliverable needs to be a formatted workbook).
3. If a requested state isn't in the reference dataset, the script prints a
   warning — research that state's actual requirement in
   `reference/filing_deadlines.md`'s "How to Use This Table" process and add
   it to the calendar manually rather than skipping it.
4. Treat every date as illustrative until confirmed for the current tax
   year — federal due dates shift for weekends/holidays, and state rules
   change. Never hand a client a deadline calendar without a "confirmed as
   of [date]" note.
5. For multi-client rollups (firm-wide dashboards), run this script once
   per client and merge the outputs — this skill intentionally stays
   single-client scoped so it composes cleanly into a larger roster view.

## Output

A chronologically sorted deadline list (formatted table or CSV) for one
client, covering federal filings plus any requested state filings, each
with its original and (where applicable) extended due date.
