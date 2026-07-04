# Multi-Client Month-End Close Checklist Template

Use one instance of this checklist per client per month. It's a lighter,
multi-client-practice version of a single-company close checklist —
sized for a bookkeeper managing many clients rather than one controller
managing one company's books.

```markdown
# Month-End Close — [Client Name] — [Month Year]
**Entity Type**: [Sole Prop / LLC / S-Corp / C-Corp / Partnership]
**Bookkeeper**: [Name]              **Reviewer**: [Name]
**Target Close Date**: [Business Day X]        **Status**: [Not Started / In Progress / Client Review / Complete]

## Bank & Card Feeds
- [ ] All bank accounts synced through month-end
- [ ] All credit card accounts synced through month-end
- [ ] Uncategorized transaction count at zero (or documented reason for any remainder)

## Reconciliations
- [ ] Bank account reconciliation(s) — all accounts tie to statement
- [ ] Credit card reconciliation(s) — all cards tie to statement
- [ ] Loan/line-of-credit balance reconciled to lender statement (if applicable)
- [ ] Sales tax payable reconciled to filed returns (if applicable)
- [ ] Payroll liability accounts reconciled to payroll provider reports (if applicable)

## Categorization & Journal Entries
- [ ] All transactions categorized to the correct chart-of-accounts line
- [ ] Owner draws/contributions correctly recorded (not as expenses/income)
- [ ] Recurring entries posted (depreciation, loan interest/principal split, prepaid amortization)
- [ ] Any one-time or unusual transactions flagged with a note for the reviewer

## Financial Statements
- [ ] Profit & Loss generated and reviewed for anomalies vs. prior month
- [ ] Balance Sheet generated and reviewed — no unexplained swings
- [ ] Any variance >[$X] or [X]% from prior month has a one-line explanation

## Client Communication
- [ ] Statements delivered to client by [day] of following month
- [ ] Any open questions for the client logged with a follow-up date
- [ ] Client sign-off / acknowledgment received (if required by engagement letter)

## Handoff Notes for Next Month
[Anything the next preparer needs to know: pending reclassifications,
open questions, upcoming one-time events]
```

## Building a Roster-Wide View

For a firm-wide close status view across every client, generate one
instance of this checklist per client, then roll up just the **Status**
field into a single dashboard (client, entity type, target close date,
status, bookkeeper) — feed that roll-up into the `xlsx` skill to produce
a formatted, sortable workbook rather than building spreadsheet output
logic here.
