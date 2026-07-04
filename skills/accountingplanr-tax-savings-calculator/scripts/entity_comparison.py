#!/usr/bin/env python3
"""
Entity structuring calculator: compares self-employment tax, payroll tax,
and Qualified Business Income (QBI) deduction outcomes between operating as
a sole proprietor / single-member LLC (default tax treatment) and electing
S-corporation status, given a reasonable-compensation figure.

This is a planning-grade estimate, not a tax return. It uses simplified,
single-filer federal payroll/SE tax rules and a simplified QBI calculation
(no wage/UBIA-of-qualified-property limit, no taxable-income phase-out).
Always verify results against the client's full return and current-year
thresholds before presenting them as a recommendation.

Usage:
    python3 entity_comparison.py --net-profit 180000 --reasonable-comp 80000
    python3 entity_comparison.py --net-profit 180000 --reasonable-comp 80000 --json
"""

import argparse
import json

# 2024 federal payroll/SE tax parameters — update annually.
SS_WAGE_BASE = 168_600
SS_RATE = 0.124          # combined employer + employee OASDI, or full SE rate
MEDICARE_RATE = 0.029    # combined employer + employee, or full SE rate
ADDL_MEDICARE_RATE = 0.009
ADDL_MEDICARE_THRESHOLD = 200_000  # single filer threshold
SE_TAX_DEDUCTIBLE_SHARE = 0.5
QBI_RATE = 0.20

DEFAULT_SCORP_ADMIN_COST = 3_500  # incremental payroll + extra return cost


def se_tax(net_profit):
    """Self-employment tax for a sole prop / single-member LLC."""
    net_se_earnings = net_profit * 0.9235
    ss_portion = min(net_se_earnings, SS_WAGE_BASE) * SS_RATE
    medicare_portion = net_se_earnings * MEDICARE_RATE
    addl_medicare = max(0, net_se_earnings - ADDL_MEDICARE_THRESHOLD) * ADDL_MEDICARE_RATE
    total = ss_portion + medicare_portion + addl_medicare
    return {
        "net_se_earnings": round(net_se_earnings, 2),
        "social_security": round(ss_portion, 2),
        "medicare": round(medicare_portion, 2),
        "additional_medicare": round(addl_medicare, 2),
        "total_se_tax": round(total, 2),
        "deductible_half": round(total * SE_TAX_DEDUCTIBLE_SHARE, 2),
    }


def payroll_tax_on_wages(wages):
    """Combined employer + employee FICA on W-2 wages (S-corp reasonable comp)."""
    ss_portion = min(wages, SS_WAGE_BASE) * SS_RATE
    medicare_portion = wages * MEDICARE_RATE
    addl_medicare = max(0, wages - ADDL_MEDICARE_THRESHOLD) * ADDL_MEDICARE_RATE
    total = ss_portion + medicare_portion + addl_medicare
    return {
        "wages": round(wages, 2),
        "social_security": round(ss_portion, 2),
        "medicare": round(medicare_portion, 2),
        "additional_medicare": round(addl_medicare, 2),
        "total_payroll_tax": round(total, 2),
        # Employer-side FICA is deductible as a business expense either way;
        # employee-side is not. This estimate reports the combined figure.
    }


def compare(net_profit, reasonable_comp, scorp_admin_cost=DEFAULT_SCORP_ADMIN_COST):
    if reasonable_comp >= net_profit:
        raise ValueError("Reasonable compensation must be less than net profit for a distribution to exist.")

    sole_prop = se_tax(net_profit)
    sole_prop_qbi = round(QBI_RATE * (net_profit - sole_prop["deductible_half"]), 2)

    scorp_distribution = net_profit - reasonable_comp
    scorp_payroll = payroll_tax_on_wages(reasonable_comp)
    # QBI is computed on the pass-through (K-1) income only — wages are excluded.
    scorp_qbi = round(QBI_RATE * scorp_distribution, 2)

    sole_prop_burden = sole_prop["total_se_tax"]
    scorp_burden = scorp_payroll["total_payroll_tax"] + scorp_admin_cost

    result = {
        "inputs": {
            "net_profit": net_profit,
            "reasonable_compensation": reasonable_comp,
            "scorp_admin_cost": scorp_admin_cost,
        },
        "sole_proprietor": {
            **sole_prop,
            "estimated_qbi_deduction": sole_prop_qbi,
        },
        "s_corporation": {
            "reasonable_compensation": reasonable_comp,
            "distribution": round(scorp_distribution, 2),
            "payroll_tax": scorp_payroll,
            "estimated_qbi_deduction": scorp_qbi,
            "incremental_admin_cost": scorp_admin_cost,
        },
        "comparison": {
            "sole_prop_tax_and_admin_burden": round(sole_prop_burden, 2),
            "s_corp_tax_and_admin_burden": round(scorp_burden, 2),
            "estimated_annual_savings_from_scorp": round(sole_prop_burden - scorp_burden, 2),
            "qbi_deduction_delta": round(scorp_qbi - sole_prop_qbi, 2),
        },
        "disclaimer": (
            "Planning-grade estimate only. Ignores state payroll/franchise tax, "
            "QBI wage/UBIA and taxable-income phase-outs, health insurance/retirement "
            "plan interactions, and the administrative burden of running payroll. "
            "Confirm reasonable compensation is defensible before recommending an election."
        ),
    }
    return result


def format_report(result):
    ip = result["inputs"]
    sp = result["sole_proprietor"]
    sc = result["s_corporation"]
    cmp_ = result["comparison"]
    lines = [
        f"Entity Comparison — Net Profit ${ip['net_profit']:,.0f}, Reasonable Comp ${ip['reasonable_compensation']:,.0f}",
        "=" * 78,
        "",
        "Sole Proprietor / Single-Member LLC (default treatment)",
        f"  Net SE earnings:            ${sp['net_se_earnings']:,.2f}",
        f"  Self-employment tax:        ${sp['total_se_tax']:,.2f}",
        f"  Estimated QBI deduction:    ${sp['estimated_qbi_deduction']:,.2f}",
        "",
        "S-Corporation Election",
        f"  W-2 reasonable compensation: ${sc['reasonable_compensation']:,.2f}",
        f"  Distribution:                ${sc['distribution']:,.2f}",
        f"  Combined payroll tax (FICA): ${sc['payroll_tax']['total_payroll_tax']:,.2f}",
        f"  Incremental admin cost:      ${sc['incremental_admin_cost']:,.2f}",
        f"  Estimated QBI deduction:     ${sc['estimated_qbi_deduction']:,.2f}",
        "",
        "Comparison",
        f"  Sole prop tax + admin burden:  ${cmp_['sole_prop_tax_and_admin_burden']:,.2f}",
        f"  S-corp tax + admin burden:     ${cmp_['s_corp_tax_and_admin_burden']:,.2f}",
        f"  Estimated annual savings:      ${cmp_['estimated_annual_savings_from_scorp']:,.2f}",
        "",
        result["disclaimer"],
    ]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--net-profit", type=float, required=True, help="Net business profit before owner compensation")
    parser.add_argument("--reasonable-comp", type=float, required=True, help="Proposed W-2 reasonable compensation under an S-corp election")
    parser.add_argument("--scorp-admin-cost", type=float, default=DEFAULT_SCORP_ADMIN_COST, help="Incremental annual cost of running payroll + extra return (default: $3,500)")
    parser.add_argument("--json", action="store_true", help="Output raw JSON instead of a formatted report")
    args = parser.parse_args()

    result = compare(args.net_profit, args.reasonable_comp, args.scorp_admin_cost)
    print(json.dumps(result, indent=2) if args.json else format_report(result))


if __name__ == "__main__":
    main()
