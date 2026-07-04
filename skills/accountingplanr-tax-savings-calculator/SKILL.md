---
name: accountingplanr-tax-savings-calculator
description: Use this skill whenever a client or prospect needs a quantified comparison of entity structuring options — specifically sole proprietor / single-member LLC (default tax treatment) vs. S-corporation election — including self-employment tax vs. payroll tax, reasonable compensation trade-offs, and the resulting QBI deduction impact. Trigger on requests like "should this client elect S-corp status", "how much would an S-corp election save", "compare entity structures for tax purposes", "run the numbers on reasonable compensation", or any request to quantify self-employment tax savings. Produces a planning-grade estimate, not a filed tax position.
---

# Entity Structuring Tax Savings Calculator

## When to use this skill

Use this skill any time the deliverable is a *quantified* comparison between operating as a sole proprietor/single-member LLC and electing S-corporation tax treatment for a small-business or self-employed client. This is the calculation engine behind entity structuring recommendations — pair it with the Entity Structuring Advisor agent persona for the surrounding advisory narrative and documentation.

Do not use this skill for enterprise multi-jurisdictional tax strategy, transfer pricing, or C-corp vs. pass-through decisions unrelated to self-employment/payroll tax — those require broader tax strategy work beyond this calculator's scope.

## How to use this skill

1. Gather two required inputs from the client's financials or projections:
   - **Net business profit** before owner compensation (from the P&L or projected annual profit)
   - **Proposed reasonable compensation** — the W-2 salary the owner would pay themselves under an S-corp election. This must be defensible under the multi-factor reasonable-compensation test (see the Entity Structuring Advisor agent's "Reasonable Compensation Analysis" template) — never plug in an arbitrarily low number just to maximize the modeled savings.
2. Run the calculator:
   ```bash
   python3 scripts/entity_comparison.py --net-profit <NET_PROFIT> --reasonable-comp <REASONABLE_COMP>
   ```
   Add `--scorp-admin-cost <AMOUNT>` to override the default $3,500 incremental annual cost assumption for payroll processing and the extra business return. Add `--json` for machine-readable output when the result needs to feed into another document (e.g. a client report).
3. The script reports, for both structures: self-employment or payroll tax, the estimated QBI deduction, and the net estimated annual savings from the S-corp election.
4. Always carry forward the disclaimer printed with the result — this is a planning estimate, not a filed position. It ignores state-level payroll/franchise tax, the QBI wage/UBIA-of-qualified-property limit and taxable-income phase-outs, health insurance and retirement plan interactions, and the real administrative burden of running payroll. Confirm these against the client's actual state and full return before presenting a final recommendation.
5. Re-run with a range of reasonable-compensation values to show the client how sensitive the savings are to that one assumption — this is usually the single most important number in the analysis and the one most likely to be challenged on audit.

## Output

A formatted comparison report (or JSON) showing sole-prop SE tax vs. S-corp payroll tax + admin cost, the QBI deduction under each structure, and the net estimated annual savings — suitable for pasting into an Entity Structure Comparison Memo or a client-facing report.
