#!/usr/bin/env python3
"""Zero-dependency 2026 U.S. HSA/FSA limits, IRS Pub 502 lookup, and Shoebox compounding CLI.

Models the exact IRS Rev. Proc. 2025-19 (HSA/HDHP), Rev. Proc. 2025-32 (Health FSA/LPFSA),
26 U.S.C. § 129 (DCFSA), and delayed medical-reimbursement ("shoebox") compounding math
used by HSA Vault Desk (https://hsavault.windseed.app/).

Usage:
    python3 scripts/hsa_shoebox_calculator.py --self-test
    python3 scripts/hsa_shoebox_calculator.py --limits
    python3 scripts/hsa_shoebox_calculator.py --eligibility sunscreen
    python3 scripts/hsa_shoebox_calculator.py --eligibility --status lmn_required
    python3 scripts/hsa_shoebox_calculator.py --simulate --tier family --years 30 --fed-pct 24 --state-pct 5
    python3 scripts/hsa_shoebox_calculator.py --simulate --tier family --years 20 --fed-pct 32 --state-pct 9.3 --fica-pct 1.45 --ca-nj
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

REPO_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = REPO_ROOT / "data"

# 2026 IRS Rev. Proc. 2025-19 & Rev. Proc. 2025-32 statutory ceilings
IRS_2026_LIMITS = {
    "hsa_self_only": 4400.0,
    "hsa_family": 8750.0,
    "hsa_catchup_55": 1000.0,
    "hdhp_min_deductible_self": 1700.0,
    "hdhp_min_deductible_family": 3400.0,
    "hdhp_max_oop_self": 8500.0,
    "hdhp_max_oop_family": 17000.0,
    "health_fsa_cap": 3400.0,
    "lpfsa_cap": 3400.0,
    "health_fsa_max_carryover": 680.0,
    "dcfsa_household_cap": 7500.0,
    "dcfsa_mfs_cap": 3750.0,
    "default_fica_pct": 7.65,
}


def get_2026_max_hsa_limit(
    tier: str,
    age: int,
    spouse_age_55_plus: bool = False,
) -> float:
    """Return the statutory 2026 annual HSA contribution cap for a given tier and age."""
    base = IRS_2026_LIMITS["hsa_family"] if tier == "family" else IRS_2026_LIMITS["hsa_self_only"]
    self_catchup = IRS_2026_LIMITS["hsa_catchup_55"] if age >= 55 else 0.0
    spouse_catchup = (
        IRS_2026_LIMITS["hsa_catchup_55"] if (tier == "family" and spouse_age_55_plus) else 0.0
    )
    return base + self_catchup + spouse_catchup


def simulate_hsa_shoebox(
    *,
    tier: str = "family",
    age: int = 35,
    spouse_age_55_plus: bool = False,
    starting_balance: float = 0.0,
    annual_contribution: Optional[float] = None,
    employer_contribution: float = 0.0,
    annual_medical_spend: Optional[float] = None,
    years: int = 20,
    annual_return_pct: float = 7.5,
    federal_bracket_pct: float = 24.0,
    state_tax_pct: float = 5.0,
    fica_rate_pct: float = 7.65,
    is_ca_or_nj: bool = False,
    apply_catchup_automatically: bool = False,
) -> Dict[str, Any]:
    """Compare delayed shoebox compounding vs. annual HSA reimbursement vs. taxable brokerage.

    Matches the exact beginning-of-year deposit compounding formula used in HSA Vault Desk:
    - Contributions occur at the start of each year and stop at age 65 (Medicare enrollment).
    - California (CA) and New Jersey (NJ) do not conform to IRC §223: upfront state tax savings
      equal 0%, and an estimated 22% of annual portfolio return (dividends / distributions) incurs
      annual state tax drag (`r * 0.22 * state_rate`).
    - Taxable brokerage baseline invests the same pre-tax payroll dollars after federal, FICA, and
      state withholding, compounding at `r * (1 - 0.15 - state_rate * 0.25)` after federal LTCG/div
      and state investment tax drag.
    """
    if tier not in ("self", "family"):
        raise ValueError("tier must be 'self' or 'family'")

    years = max(5, min(35, int(round(years))))
    start_age = max(18, min(75, int(round(age))))
    r = max(0.0, min(18.0, float(annual_return_pct))) / 100.0
    fed_rate = max(0.0, min(37.0, float(federal_bracket_pct))) / 100.0
    state_rate = max(0.0, min(14.0, float(state_tax_pct))) / 100.0
    fica_rate = max(0.0, min(10.0, float(fica_rate_pct))) / 100.0

    default_contrib = (
        IRS_2026_LIMITS["hsa_family"] if tier == "family" else IRS_2026_LIMITS["hsa_self_only"]
    )
    default_med = 3000.0 if tier == "family" else 1500.0

    user_contrib = default_contrib if annual_contribution is None else max(0.0, float(annual_contribution))
    emp_contrib = max(0.0, float(employer_contribution))
    medical_spend = default_med if annual_medical_spend is None else max(0.0, float(annual_medical_spend))

    effective_state_contrib_rate = 0.0 if is_ca_or_nj else state_rate
    effective_upfront_rate = fed_rate + fica_rate + effective_state_contrib_rate

    ca_nj_yield_drag_rate = (r * 0.22 * state_rate) if is_ca_or_nj else 0.0
    effective_hsa_return = max(0.0, r - ca_nj_yield_drag_rate)
    taxable_after_tax_return = max(0.0, r * (1.0 - 0.15 - state_rate * 0.25))

    irs_max_2026 = get_2026_max_hsa_limit(tier, start_age, spouse_age_55_plus)
    desired_total = user_contrib + emp_contrib
    effective_annual_contribution = min(desired_total, irs_max_2026)

    shoebox_balance = max(0.0, float(starting_balance))
    annual_reimburse_balance = max(0.0, float(starting_balance))
    taxable_baseline_balance = max(0.0, float(starting_balance))
    banked_receipts_cumulative = 0.0
    cumulative_tax_saved = 0.0
    total_contributed = max(0.0, float(starting_balance))
    total_ca_nj_yield_drag = 0.0
    total_ca_nj_contrib_state_tax = 0.0

    points: List[Dict[str, Any]] = []

    for y in range(1, years + 1):
        current_age = start_age + y - 1
        year_max = get_2026_max_hsa_limit(tier, current_age, spouse_age_55_plus)
        if current_age >= 65:
            year_contrib = 0.0
        elif apply_catchup_automatically:
            year_contrib = year_max
        else:
            year_contrib = min(desired_total, year_max)

        annual_tax_saved = year_contrib * effective_upfront_rate
        cumulative_tax_saved += annual_tax_saved
        total_contributed += year_contrib
        if is_ca_or_nj:
            total_ca_nj_contrib_state_tax += year_contrib * state_rate

        # Strategy A: Pay medical bills out-of-pocket and leave 100% of HSA invested
        pre_growth_shoebox = shoebox_balance + year_contrib
        ca_nj_drag_this_year = pre_growth_shoebox * ca_nj_yield_drag_rate
        total_ca_nj_yield_drag += ca_nj_drag_this_year
        shoebox_balance = pre_growth_shoebox * (1.0 + effective_hsa_return)
        banked_receipts_cumulative += medical_spend

        # Strategy B: Reimburse medical expenses from the HSA every year
        net_reimburse_deposit = max(0.0, year_contrib - medical_spend)
        shortfall = max(0.0, medical_spend - year_contrib)
        base_reimburse = max(0.0, annual_reimburse_balance + net_reimburse_deposit - shortfall)
        annual_reimburse_balance = base_reimburse * (1.0 + effective_hsa_return)

        # Strategy C: Equivalent pre-tax wages invested after tax in a regular brokerage account
        after_tax_contribution = year_contrib * max(0.45, 1.0 - (fed_rate + fica_rate + state_rate))
        taxable_baseline_balance = (taxable_baseline_balance + after_tax_contribution) * (
            1.0 + taxable_after_tax_return
        )

        points.append(
            {
                "year": y,
                "age": current_age,
                "contribution": round(year_contrib, 2),
                "shoebox_balance": round(shoebox_balance, 2),
                "annual_reimburse_balance": round(annual_reimburse_balance, 2),
                "taxable_baseline_balance": round(taxable_baseline_balance, 2),
                "banked_receipts_cumulative": round(banked_receipts_cumulative, 2),
                "annual_tax_saved": round(annual_tax_saved, 2),
                "cumulative_tax_saved": round(cumulative_tax_saved, 2),
                "ca_nj_annual_yield_drag": round(ca_nj_drag_this_year, 2),
            }
        )

    shoebox_wealth_advantage = max(0.0, shoebox_balance - annual_reimburse_balance)
    shoebox_vs_taxable_advantage = max(0.0, shoebox_balance - taxable_baseline_balance)

    return {
        "tier": tier,
        "years": years,
        "start_age": start_age,
        "irs_max_2026": round(irs_max_2026, 2),
        "effective_annual_contribution": round(effective_annual_contribution, 2),
        "annual_medical_spend": round(medical_spend, 2),
        "annual_return_pct": round(annual_return_pct, 2),
        "federal_bracket_pct": round(federal_bracket_pct, 2),
        "state_tax_pct": round(state_tax_pct, 2),
        "fica_rate_pct": round(fica_rate_pct, 2),
        "is_ca_or_nj": bool(is_ca_or_nj),
        "effective_upfront_tax_rate_pct": round(effective_upfront_rate * 100.0, 2),
        "effective_hsa_return_pct": round(effective_hsa_return * 100.0, 4),
        "taxable_after_tax_return_pct": round(taxable_after_tax_return * 100.0, 4),
        "total_contributed": round(total_contributed, 2),
        "final_shoebox_balance": round(shoebox_balance, 2),
        "final_annual_reimburse_balance": round(annual_reimburse_balance, 2),
        "final_taxable_baseline_balance": round(taxable_baseline_balance, 2),
        "shoebox_vs_annual_advantage": round(shoebox_wealth_advantage, 2),
        "shoebox_vs_taxable_advantage": round(shoebox_vs_taxable_advantage, 2),
        "total_banked_receipts": round(banked_receipts_cumulative, 2),
        "total_upfront_tax_saved": round(cumulative_tax_saved, 2),
        "total_ca_nj_contrib_state_tax_paid": round(total_ca_nj_contrib_state_tax, 2),
        "total_ca_nj_yield_drag": round(total_ca_nj_yield_drag, 2),
        "points": points,
    }


def load_csv_rows(filename: str) -> List[Dict[str, str]]:
    with (DATA_DIR / filename).open("r", encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def load_json_file(filename: str) -> Any:
    with (DATA_DIR / filename).open("r", encoding="utf-8") as fh:
        return json.load(fh)


def run_self_test() -> int:
    """Validate all CSV/JSON dataset files and cross-check every compounding scenario."""
    limits_csv = load_csv_rows("hsa_fsa_limits_2026.csv")
    limits_json = load_json_file("hsa_fsa_limits_2026.json")
    assert len(limits_csv) == len(limits_json["limits"]), "Limits CSV/JSON row count mismatch"
    assert len(limits_csv) >= 15, f"Expected >=15 limit rows, got {len(limits_csv)}"

    by_param = {row["parameter_id"]: row for row in limits_csv}
    assert float(by_param["hsa_self_only"]["limit_2026_usd"]) == 4400.0
    assert float(by_param["hsa_family"]["limit_2026_usd"]) == 8750.0
    assert float(by_param["hsa_catchup_55"]["limit_2026_usd"]) == 1000.0
    assert float(by_param["hdhp_min_deductible_self"]["limit_2026_usd"]) == 1700.0
    assert float(by_param["hdhp_min_deductible_family"]["limit_2026_usd"]) == 3400.0
    assert float(by_param["hdhp_max_oop_self"]["limit_2026_usd"]) == 8500.0
    assert float(by_param["hdhp_max_oop_family"]["limit_2026_usd"]) == 17000.0
    assert float(by_param["health_fsa_salary_cap"]["limit_2026_usd"]) == 3400.0
    assert float(by_param["health_fsa_max_carryover"]["limit_2026_usd"]) == 680.0
    assert float(by_param["dcfsa_household_cap"]["limit_2026_usd"]) == 7500.0

    pub502_csv = load_csv_rows("irs_pub502_eligibility_108.csv")
    pub502_json = load_json_file("irs_pub502_eligibility_108.json")
    assert len(pub502_csv) == 108, f"Expected 108 Pub 502 items, got {len(pub502_csv)}"
    assert len(pub502_json["items"]) == 108, "Pub 502 JSON count mismatch"
    status_counts = {"eligible": 0, "lmn_required": 0, "ineligible": 0}
    for item in pub502_csv:
        status_counts[item["eligibility_status"]] += 1
        assert (item["eligibility_status"] == "lmn_required") == (item["lmn_required"] == "true")
    assert status_counts == {"eligible": 65, "lmn_required": 18, "ineligible": 25}, status_counts

    scen_csv = load_csv_rows("shoebox_30yr_scenarios.csv")
    scen_json = load_json_file("shoebox_30yr_scenarios.json")
    assert len(scen_csv) == len(scen_json["scenarios"]), "Scenario CSV/JSON count mismatch"
    assert len(scen_csv) >= 24, f"Expected >=24 scenarios, got {len(scen_csv)}"

    for row in scen_csv:
        res = simulate_hsa_shoebox(
            tier=row["tier"],
            age=int(row["start_age"]),
            spouse_age_55_plus=(row["spouse_age_55_plus"] == "true"),
            starting_balance=float(row["starting_balance_usd"]),
            annual_contribution=float(row["annual_contribution_usd"]),
            annual_medical_spend=float(row["annual_medical_spend_usd"]),
            years=int(row["horizon_years"]),
            annual_return_pct=float(row["annual_return_pct"]),
            federal_bracket_pct=float(row["federal_bracket_pct"]),
            state_tax_pct=float(row["state_tax_pct"]),
            fica_rate_pct=float(row["fica_rate_pct"]),
            is_ca_or_nj=(row["is_ca_or_nj"] == "true"),
        )
        for col, key in [
            ("final_shoebox_balance_usd", "final_shoebox_balance"),
            ("final_annual_reimburse_balance_usd", "final_annual_reimburse_balance"),
            ("final_taxable_baseline_balance_usd", "final_taxable_baseline_balance"),
            ("shoebox_vs_annual_advantage_usd", "shoebox_vs_annual_advantage"),
            ("shoebox_vs_taxable_advantage_usd", "shoebox_vs_taxable_advantage"),
            ("total_banked_receipts_usd", "total_banked_receipts"),
            ("total_upfront_tax_saved_usd", "total_upfront_tax_saved"),
            ("total_ca_nj_yield_drag_usd", "total_ca_nj_yield_drag"),
        ]:
            expected = float(row[col])
            actual = float(res[key])
            assert abs(expected - actual) <= 0.01, (
                f"Scenario {row['scenario_id']} mismatch on {col}: csv={expected} vs calc={actual}"
            )

    print(
        f"PASS: Verified {len(limits_csv)} IRS limit rows (2024-2026), "
        f"{len(pub502_csv)} IRS Pub 502 eligibility items "
        f"({status_counts['eligible']} eligible / {status_counts['lmn_required']} LMN / "
        f"{status_counts['ineligible']} ineligible), and "
        f"{len(scen_csv)} shoebox compounding scenarios (<= $0.01 exact match)."
    )
    return 0


def cmd_limits() -> int:
    rows = load_csv_rows("hsa_fsa_limits_2026.csv")
    print(f"{'Parameter':<44} {'2024':>10} {'2025':>10} {'2026':>10}  {'IRS Authority'}")
    print("-" * 105)
    for row in rows:
        print(
            f"{row['parameter_name']:<44} "
            f"${float(row['limit_2024_usd']):>9,.0f} "
            f"${float(row['limit_2025_usd']):>9,.0f} "
            f"${float(row['limit_2026_usd']):>9,.0f}  "
            f"{row['irs_authority_2026']}"
        )
    return 0


def cmd_eligibility(query: Optional[str], status: Optional[str], category: Optional[str]) -> int:
    rows = load_csv_rows("irs_pub502_eligibility_108.csv")
    q = (query or "").strip().lower()
    matches = []
    for row in rows:
        if status and row["eligibility_status"] != status:
            continue
        if category and row["category"] != category:
            continue
        if q:
            haystack = " ".join(
                [row["id"], row["name"], row["category_label"], row["rule_notes"], row["keywords"]]
            ).lower()
            if q not in haystack:
                continue
        matches.append(row)

    print(f"Matched {len(matches)} of {len(rows)} IRS Pub 502 items:")
    for row in matches:
        badge = {
            "eligible": "ELIGIBLE    ",
            "lmn_required": "LMN REQUIRED",
            "ineligible": "INELIGIBLE  ",
        }[row["eligibility_status"]]
        print(f"  [{badge}] {row['name']} ({row['category_label']}) — {row['irs_reference']}")
        print(f"                 Rule: {row['rule_notes']}")
    return 0


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="2026 U.S. HSA/FSA limits, IRS Pub 502 lookup, and Shoebox compounding CLI."
    )
    parser.add_argument("--self-test", action="store_true", help="Validate all CSV/JSON files and math")
    parser.add_argument("--limits", action="store_true", help="Print 2024-2026 IRS HSA/HDHP/FSA limits")
    parser.add_argument("--eligibility", nargs="?", const="", default=None, help="Search 108 IRS Pub 502 items")
    parser.add_argument("--status", choices=["eligible", "lmn_required", "ineligible"], help="Filter eligibility status")
    parser.add_argument("--category", help="Filter eligibility category (e.g. medical, dental, vision, otc, fitness)")
    parser.add_argument("--simulate", action="store_true", help="Run a custom HSA shoebox compounding simulation")
    parser.add_argument("--tier", choices=["self", "family"], default="family")
    parser.add_argument("--age", type=int, default=35)
    parser.add_argument("--spouse-55-plus", action="store_true")
    parser.add_argument("--starting-balance", type=float, default=0.0)
    parser.add_argument("--annual-contribution", type=float, default=None)
    parser.add_argument("--employer-contribution", type=float, default=0.0)
    parser.add_argument("--medical-spend", type=float, default=None)
    parser.add_argument("--years", type=int, default=20)
    parser.add_argument("--return-pct", type=float, default=7.5)
    parser.add_argument("--fed-pct", type=float, default=24.0)
    parser.add_argument("--state-pct", type=float, default=5.0)
    parser.add_argument("--fica-pct", type=float, default=7.65)
    parser.add_argument("--ca-nj", action="store_true", help="Apply California/New Jersey non-conforming state tax drag")
    parser.add_argument("--json", action="store_true", dest="as_json", help="Print JSON output for --simulate")

    args = parser.parse_args(argv)

    if args.self_test:
        return run_self_test()
    if args.limits:
        return cmd_limits()
    if args.eligibility is not None:
        return cmd_eligibility(args.eligibility, args.status, args.category)
    if args.simulate:
        res = simulate_hsa_shoebox(
            tier=args.tier,
            age=args.age,
            spouse_age_55_plus=args.spouse_55_plus,
            starting_balance=args.starting_balance,
            annual_contribution=args.annual_contribution,
            employer_contribution=args.employer_contribution,
            annual_medical_spend=args.medical_spend,
            years=args.years,
            annual_return_pct=args.return_pct,
            federal_bracket_pct=args.fed_pct,
            state_tax_pct=args.state_pct,
            fica_rate_pct=args.fica_pct,
            is_ca_or_nj=args.ca_nj,
        )
        if args.as_json:
            print(json.dumps(res, indent=2))
            return 0

        regime = "Non-conforming (CA/NJ)" if res["is_ca_or_nj"] else "Conforming state"
        print(f"2026 HSA Shoebox Compounding Simulation ({res['tier'].upper()}, {res['years']} yrs, {regime})")
        print("-" * 74)
        print(f"Annual Contribution:           ${res['effective_annual_contribution']:>12,.2f}")
        print(f"Annual Medical Spend:          ${res['annual_medical_spend']:>12,.2f}")
        print(f"Upfront Combined Tax Shield:   {res['effective_upfront_tax_rate_pct']:>12.2f}%")
        print(f"Total Upfront Tax Saved:       ${res['total_upfront_tax_saved']:>12,.2f}")
        print(f"Final Shoebox HSA Balance:     ${res['final_shoebox_balance']:>12,.2f}")
        print(f"Final Annual Reimburse HSA:    ${res['final_annual_reimburse_balance']:>12,.2f}")
        print(f"Final Taxable Brokerage:       ${res['final_taxable_baseline_balance']:>12,.2f}")
        print(f"Shoebox vs. Annual Advantage: +${res['shoebox_vs_annual_advantage']:>12,.2f}")
        print(f"Shoebox vs. Taxable Advantage:+${res['shoebox_vs_taxable_advantage']:>12,.2f}")
        print(f"Banked Tax-Free Receipts:      ${res['total_banked_receipts']:>12,.2f}")
        if res["is_ca_or_nj"]:
            print(f"CA/NJ State Tax on Contribs:   ${res['total_ca_nj_contrib_state_tax_paid']:>12,.2f}")
            print(f"CA/NJ Annual Yield Drag Total: ${res['total_ca_nj_yield_drag']:>12,.2f}")
        return 0

    parser.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
