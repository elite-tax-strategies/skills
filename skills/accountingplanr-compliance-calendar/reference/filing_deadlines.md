# Filing Deadline Reference (Illustrative — Verify Annually)

Dates below assume a calendar-year taxpayer and are stated as the recurring
month/day, since federal due dates are fixed by statute (shifting only for
weekends/holidays). **This is a representative starting set, not an
exhaustive 50-state database — always confirm current-year dates and any
jurisdiction not listed here against IRS/state authority guidance before
relying on them for a client deadline.**

## Federal — Income Tax Returns

| Entity Type | Form | Original Due Date | Extended Due Date |
|---|---|---|---|
| Individual / Sole Proprietor (Sch C) | 1040 | April 15 | October 15 |
| Partnership | 1065 | March 15 | September 15 |
| S-Corporation | 1120-S | March 15 | September 15 |
| C-Corporation (calendar year) | 1120 | April 15 | October 15 |
| Nonprofit (calendar year) | 990 | May 15 | November 15 |
| Trust / Estate | 1041 | April 15 | September 30 |

## Federal — Estimated Tax Payments (Individuals & Pass-Through Owners)

| Period | Due Date |
|---|---|
| Q1 | April 15 |
| Q2 | June 15 |
| Q3 | September 15 |
| Q4 | January 15 (following year) |

## Federal — Payroll & Information Returns

| Filing | Due Date | Notes |
|---|---|---|
| W-2 (to employees & SSA) | January 31 | |
| 1099-NEC (to recipients & IRS) | January 31 | |
| 1099-MISC (to IRS, if applicable) | February 28 (paper) / March 31 (e-file) | |
| Form 941 (quarterly payroll tax return) | April 30, July 31, Oct 31, Jan 31 | Due last day of month following quarter end |
| Form 940 (FUTA annual return) | January 31 | |
| Form 2553 (S-corp election) | 2 months, 15 days after tax year start | For election effective that tax year |
| FinCEN Beneficial Ownership Information (BOI) Report | 30 days after formation (new entities) | Reporting-rule status has changed via litigation/regulatory action — confirm current requirement before advising a client either way |

## State — Representative Examples (Not Exhaustive)

| State | Filing | Due Date | Notes |
|---|---|---|---|
| California | Franchise Tax / LLC Fee (Form 568/100) | April 15 (15th day of 4th month) | $800 minimum franchise tax regardless of income |
| California | Statement of Information | Biennial, anniversary month | Corp: annual; LLC: biennial |
| Delaware | Annual Franchise Tax Report | March 1 (corp) / June 1 (LLC flat fee) | |
| New York | Biennial Statement | Anniversary month, every 2 years | Filed with NY Dept of State |
| Texas | Franchise Tax Report | May 15 | No state income tax, but franchise tax applies above no-tax-due threshold |
| Florida | Annual Report | May 1 | Required to maintain active status |

## How to Use This Table

1. Identify every jurisdiction where the client has nexus (formation state,
   physical presence, employees, or economic nexus for sales tax).
2. Pull the federal row(s) matching the client's entity type.
3. Pull the state row(s) for every nexus state — if a state isn't listed
   above, research its current requirement before adding it to the client's
   calendar.
4. Feed the confirmed set into `scripts/build_calendar.py` to generate a
   sorted per-client calendar.
