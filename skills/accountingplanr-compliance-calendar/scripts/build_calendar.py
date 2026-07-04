#!/usr/bin/env python3
"""
Builds a sorted, per-client filing deadline calendar from the reference
dataset in this skill (see reference/filing_deadlines.md for the source
table and caveats). Filters by entity type and, optionally, by state.

This is a representative starting dataset, not an exhaustive 50-state
database. Always confirm any jurisdiction's current-year dates before
relying on this output for a client deadline.

Usage:
    python3 build_calendar.py --entity-type s_corp
    python3 build_calendar.py --entity-type llc_single_member --states CA,NY --client "Acme Bakery LLC"
    python3 build_calendar.py --entity-type s_corp --csv
"""

import argparse
import csv
import io
import sys

# (month, day) used purely for chronological sorting; federal/state dates
# shift for weekends/holidays in practice.
FEDERAL_DEADLINES = [
    {"entity_types": {"sole_prop", "llc_single_member"}, "filing": "Form 1040 (individual return, Sch C)", "date": (4, 15), "extended": (10, 15), "jurisdiction": "Federal"},
    {"entity_types": {"partnership", "llc_multi_member"}, "filing": "Form 1065 (partnership return)", "date": (3, 15), "extended": (9, 15), "jurisdiction": "Federal"},
    {"entity_types": {"s_corp"}, "filing": "Form 1120-S (S-corp return)", "date": (3, 15), "extended": (9, 15), "jurisdiction": "Federal"},
    {"entity_types": {"c_corp"}, "filing": "Form 1120 (C-corp return)", "date": (4, 15), "extended": (10, 15), "jurisdiction": "Federal"},
    {"entity_types": {"nonprofit"}, "filing": "Form 990 (exempt org return)", "date": (5, 15), "extended": (11, 15), "jurisdiction": "Federal"},
    {"entity_types": {"trust_estate"}, "filing": "Form 1041 (trust/estate return)", "date": (4, 15), "extended": (9, 30), "jurisdiction": "Federal"},
    {"entity_types": {"sole_prop", "llc_single_member", "partnership", "llc_multi_member", "s_corp"}, "filing": "Q1 estimated tax payment", "date": (4, 15), "extended": None, "jurisdiction": "Federal"},
    {"entity_types": {"sole_prop", "llc_single_member", "partnership", "llc_multi_member", "s_corp"}, "filing": "Q2 estimated tax payment", "date": (6, 15), "extended": None, "jurisdiction": "Federal"},
    {"entity_types": {"sole_prop", "llc_single_member", "partnership", "llc_multi_member", "s_corp"}, "filing": "Q3 estimated tax payment", "date": (9, 15), "extended": None, "jurisdiction": "Federal"},
    {"entity_types": {"sole_prop", "llc_single_member", "partnership", "llc_multi_member", "s_corp"}, "filing": "Q4 estimated tax payment", "date": (1, 15), "extended": None, "jurisdiction": "Federal"},
    {"entity_types": "all", "filing": "W-2 (employees & SSA) / 1099-NEC", "date": (1, 31), "extended": None, "jurisdiction": "Federal"},
    {"entity_types": "all", "filing": "Form 941 Q4 (payroll tax return)", "date": (1, 31), "extended": None, "jurisdiction": "Federal"},
    {"entity_types": "all", "filing": "Form 941 Q1 (payroll tax return)", "date": (4, 30), "extended": None, "jurisdiction": "Federal"},
    {"entity_types": "all", "filing": "Form 941 Q2 (payroll tax return)", "date": (7, 31), "extended": None, "jurisdiction": "Federal"},
    {"entity_types": "all", "filing": "Form 941 Q3 (payroll tax return)", "date": (10, 31), "extended": None, "jurisdiction": "Federal"},
    {"entity_types": "all", "filing": "Form 940 (FUTA annual return)", "date": (1, 31), "extended": None, "jurisdiction": "Federal"},
]

STATE_DEADLINES = {
    "CA": [{"entity_types": "all", "filing": "CA Franchise Tax / LLC Fee (568/100)", "date": (4, 15), "extended": None, "jurisdiction": "California"}],
    "DE": [
        {"entity_types": {"c_corp", "s_corp"}, "filing": "DE Annual Franchise Tax Report", "date": (3, 1), "extended": None, "jurisdiction": "Delaware"},
        {"entity_types": {"llc_single_member", "llc_multi_member"}, "filing": "DE Annual Franchise Tax (flat fee)", "date": (6, 1), "extended": None, "jurisdiction": "Delaware"},
    ],
    "NY": [{"entity_types": "all", "filing": "NY Biennial Statement", "date": (12, 31), "extended": None, "jurisdiction": "New York"}],
    "TX": [{"entity_types": "all", "filing": "TX Franchise Tax Report", "date": (5, 15), "extended": None, "jurisdiction": "Texas"}],
    "FL": [{"entity_types": "all", "filing": "FL Annual Report", "date": (5, 1), "extended": None, "jurisdiction": "Florida"}],
}

VALID_ENTITY_TYPES = {"sole_prop", "llc_single_member", "llc_multi_member", "partnership", "s_corp", "c_corp", "nonprofit", "trust_estate"}


def applies(entry, entity_type):
    return entry["entity_types"] == "all" or entity_type in entry["entity_types"]


def build(entity_type, states):
    if entity_type not in VALID_ENTITY_TYPES:
        raise ValueError(f"Unknown entity type '{entity_type}'. Valid types: {sorted(VALID_ENTITY_TYPES)}")

    rows = [e for e in FEDERAL_DEADLINES if applies(e, entity_type)]
    for state in states:
        state = state.strip().upper()
        if state not in STATE_DEADLINES:
            print(f"Warning: no reference data for state '{state}' — research its requirements separately.", file=sys.stderr)
            continue
        rows.extend(e for e in STATE_DEADLINES[state] if applies(e, entity_type))

    rows.sort(key=lambda e: e["date"])
    return rows


def to_csv(rows, client_name):
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["Client", "Jurisdiction", "Filing", "Original Due Date (M/D)", "Extended Due Date (M/D)"])
    for r in rows:
        ext = f"{r['extended'][0]}/{r['extended'][1]}" if r["extended"] else "—"
        writer.writerow([client_name or "", r["jurisdiction"], r["filing"], f"{r['date'][0]}/{r['date'][1]}", ext])
    return buf.getvalue()


def to_table(rows, client_name, entity_type):
    lines = [f"Filing Deadline Calendar — {client_name or '[Client]'} ({entity_type})", "=" * 78]
    for r in rows:
        ext = f"  (extended: {r['extended'][0]}/{r['extended'][1]})" if r["extended"] else ""
        lines.append(f"  {r['date'][0]:>2}/{r['date'][1]:<2}  [{r['jurisdiction']}]  {r['filing']}{ext}")
    lines.append("")
    lines.append("Illustrative dataset only — confirm current-year dates and any state not")
    lines.append("shown here against IRS/state authority guidance before finalizing.")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--entity-type", required=True, choices=sorted(VALID_ENTITY_TYPES))
    parser.add_argument("--states", default="", help="Comma-separated state codes, e.g. CA,NY")
    parser.add_argument("--client", default="", help="Client name for the calendar header")
    parser.add_argument("--csv", action="store_true", help="Output CSV instead of a formatted table")
    args = parser.parse_args()

    states = [s for s in args.states.split(",") if s.strip()]
    rows = build(args.entity_type, states)

    print(to_csv(rows, args.client) if args.csv else to_table(rows, args.client, args.entity_type))


if __name__ == "__main__":
    main()
