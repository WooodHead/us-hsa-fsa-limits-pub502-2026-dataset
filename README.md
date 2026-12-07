# 2026 U.S. HSA, FSA & IRS Pub 502 Medical Expense Eligibility Dataset

Open, machine-readable CSV and JSON reference tables for **2024–2026 U.S. IRS Health Savings Account (HSA), High-Deductible Health Plan (HDHP), Health FSA, Limited-Purpose FSA (LPFSA), and Dependent Care FSA (DCFSA) statutory limits**, a **108-item IRS Publication 502 / IRC §213(d) / CARES Act §3702 medical expense eligibility catalog**, and **28 worked 10-, 20-, and 30-year delayed-reimbursement ("shoebox") compounding scenarios** across conforming and non-conforming states (`CA`, `NJ`), paired with a zero-dependency Python 3 verification CLI.

- **Interactive Calculator & Local Receipt Vault:** [HSA Vault Desk](https://hsavault.windseed.app/) ([Shoebox Compounding Simulator](https://hsavault.windseed.app/tools/hsa-compounding-simulator) · [108-Item Eligibility Checker](https://hsavault.windseed.app/tools/hsa-eligibility-checker) · [FSA Deadline Planner](https://hsavault.windseed.app/tools/fsa-deadline-planner))
- **2026 Research Study:** [2026 U.S. HSA & FSA Limits and Shoebox Compounding Study](https://hsavault.windseed.app/guides/2026-hsa-fsa-limits-and-shoebox-benchmark-study)
- **Primary Tax Authorities:** IRS Revenue Procedure 2025-19 (2026 HSA & HDHP), IRS Revenue Procedure 2025-32 (2026 Health FSA & Carryover), 26 U.S.C. § 223, 26 U.S.C. § 213, 26 U.S.C. § 129, IRS Publication 969, IRS Publication 502, and IRS Notice 2004-50
- **Coverage:** 2024–2026 statutory limits (`16` rows), `108` categorized medical/wellness expense rules across `10` categories, and `28` multi-bracket compounding scenarios (`22%` / `24%` / `32%` federal, `0%` / `5%` conforming states, plus `CA 9.3%` and `NJ 6.37%`)
- **Formats:** UTF-8 CSV and JSON
- **License:** [MIT](LICENSE)

---

## Repository Contents

| Path | Records | Description |
| :--- | ---: | :--- |
| `data/hsa_fsa_limits_2026.csv` | 16 | 2024–2026 IRS HSA, age 55+ catch-up, HDHP minimum deductible & maximum out-of-pocket, Health FSA, LPFSA, carryover, DCFSA, and combined HSA + LPFSA limits |
| `data/hsa_fsa_limits_2026.json` | 16 + rules | Structured JSON mirror of `hsa_fsa_limits_2026.csv` with FICA exemption, penalty rates (`6%` excess / `20%` under-65 non-qualified / `10%` Last-Month Rule), deadlines, and non-conforming state metadata |
| `data/irs_pub502_eligibility_108.csv` | 108 | Complete 108-item IRS Pub 502 / IRC §213(d) / CARES Act medical expense matrix with category, status (`eligible`, `lmn_required`, `ineligible`), LMN flag, LPFSA compatibility flag, typical annual USD cost, IRS reference, and required audit documentation |
| `data/irs_pub502_eligibility_108.json` | 108 + summary | Structured JSON mirror of `irs_pub502_eligibility_108.csv` with category counts and official IRS references |
| `data/shoebox_30yr_scenarios.csv` | 28 | Worked 10-, 20-, and 30-year delayed-reimbursement compounding benchmarks comparing Shoebox HSA vs. Annual Reimbursement vs. Taxable Brokerage across `22%`, `24%`, and `32%` federal brackets, `0%`/`5%` conforming states, `CA`, `NJ`, and age 55+ dual-spouse catch-up |
| `data/shoebox_30yr_scenarios.json` | 28 + formulas | Structured JSON mirror of `shoebox_30yr_scenarios.csv` documenting every modeling equation |
| `scripts/hsa_shoebox_calculator.py` | CLI + module | Zero-dependency Python 3 validator, Pub 502 lookup tool, and compounding simulator (`--self-test`, `--limits`, `--eligibility`, `--simulate`) |

---

## 2026 Key Findings & Reference Tables

### 1. Official 2024–2026 IRS HSA, HDHP, FSA, LPFSA & DCFSA Limits

| Statutory Parameter | 2024 | 2025 | 2026 | 2025 -> 2026 Change | Primary Authority |
| :--- | ---: | ---: | ---: | ---: | :--- |
| **HSA Self-Only Contribution Cap** | `$4,150` | `$4,300` | **`$4,400`** | `+$100` (`+2.33%`) | IRS Rev. Proc. 2025-19 |
| **HSA Family Contribution Cap** | `$8,300` | `$8,550` | **`$8,750`** | `+$200` (`+2.34%`) | IRS Rev. Proc. 2025-19 |
| **HSA Age 55+ Catch-Up (Per Eligible Spouse)** | `$1,000` | `$1,000` | **`$1,000`** | `$0` (statutory) | 26 U.S.C. § 223(b)(3) |
| **HSA Family Total (Both Spouses 55+, 2 HSAs)** | `$10,300` | `$10,550` | **`$10,750`** | `+$200` (`+1.90%`) | Rev. Proc. 2025-19; § 223 |
| **HDHP Minimum Annual Deductible (Self / Family)** | `$1,600 / $3,200` | `$1,650 / $3,300` | **`$1,700 / $3,400`** | `+$50 / +$100` | IRS Rev. Proc. 2025-19 |
| **HDHP Max Out-of-Pocket (Self / Family)** | `$8,050 / $16,100` | `$8,300 / $16,600` | **`$8,500 / $17,000`** | `+$200 / +$400` | IRS Rev. Proc. 2025-19 |
| **Health FSA & LPFSA Salary Reduction Cap** | `$3,200` | `$3,300` | **`$3,400`** | `+$100` (`+3.03%`) | IRS Rev. Proc. 2025-32 |
| **Health FSA / LPFSA Max Carryover (20%)** | `$640` | `$660` | **`$680`** | `+$20` (`+3.03%`) | IRS Rev. Proc. 2025-32 |
| **Dependent Care FSA (DCFSA) Household Cap** | `$5,000` | `$5,000` | **`$7,500`** | `+$2,500` (`+50.0%`) | 26 U.S.C. § 129(a)(2)(A) |
| **Dependent Care FSA Cap (Married Filing Separately)** | `$2,500` | `$2,500` | **`$3,750`** | `+$1,250` (`+50.0%`) | 26 U.S.C. § 129(a)(2)(A) |
| **Combined Self-Only HSA + LPFSA Cap** | `$7,350` | `$7,600` | **`$7,800`** | `+$200` (`+2.63%`) | Rev. Proc. 2025-19 & 2025-32 |
| **Combined Family HSA + LPFSA Cap** | `$11,500` | `$11,850` | **`$12,150`** | `+$300` (`+2.53%`) | Rev. Proc. 2025-19 & 2025-32 |

### 2. IRS Pub 502 Eligibility Breakdown (108 Items Across 10 Categories)

The catalog separates every expense into three compliance tiers under IRC §213(d), IRS Publication 502, and CARES Act §3702: **`65` directly eligible**, **`18` dual-purpose requiring a signed physician Letter of Medical Necessity (LMN)**, and **`25` ineligible**.

| Category | Total Items | Eligible | LMN Required | Ineligible | Representative Items |
| :--- | ---: | ---: | ---: | ---: | :--- |
| Medical & Clinic (`medical`) | 16 | 12 | 2 | 2 | Doctor visits, ER/hospital, Rx, MRI; GLP-1 Rx & BRCA testing (LMN); under-65 premiums & concierge retainers ineligible |
| OTC & Menstrual (`otc`) | 12 | 11 | 1 | 0 | Pain relievers, allergy meds, SPF 15+ sunscreen, menstrual care; daily multivitamins (LMN for deficiency) |
| Dental & Ortho (`dental`) | 11 | 8 | 0 | 3 | Cleanings, crowns, braces/Invisalign, night guards; teeth whitening & veneers ineligible |
| Fitness & Wellness (`fitness`) | 11 | 1 | 8 | 2 | FDA-cleared CGM (eligible); clinical weight-loss, prescribed gym & massage (LMN); meal kits & smartwatches ineligible |
| Vision & Eye Care (`vision`) | 10 | 8 | 0 | 2 | Eye exams, Rx glasses, contacts, Rx sunglasses, LASIK; plano sunglasses ineligible |
| Maternity & Fertility (`maternity`) | 10 | 7 | 1 | 2 | Prenatal/delivery, IVF, breast pumps, lactation care; diapers & regular formula ineligible |
| Rehab & Alternative (`rehab`) | 10 | 7 | 2 | 1 | Physical therapy, chiropractor, acupuncture; percussion guns & red-light devices (LMN); essential oils ineligible |
| Travel & Devices (`travel`) | 10 | 6 | 2 | 2 | Medical mileage, hospital parking, `$50/night` medical lodging, BP cuffs; air purifiers (LMN) |
| Cosmetic & General (`cosmetic`) | 10 | 1 | 0 | 9 | Post-accident/mastectomy reconstructive surgery (eligible); anti-aging serums, toiletries, spa trips ineligible |
| Mental Health (`mental`) | 8 | 4 | 2 | 2 | Licensed psychotherapy & psychiatry; clinical biofeedback & sleep apps (LMN); non-clinical marriage/life coaching ineligible |
| **Total** | **108** | **65** | **18** | **25** | **`16` items also flagged LPFSA-compatible (eligible dental & vision)** |

### 3. Worked 10-, 20-, and 30-Year HSA Shoebox Compounding Scenarios (`7.5%` Return, `$0` Start)

*All figures assume beginning-of-year contributions (annuity due) under 2026 statutory limits (`$4,400` Self with `$1,500/yr` medical spend; `$8,750` Family with `$3,000/yr` medical spend), `7.5%` nominal annual return, and payroll Section 125 FICA exemption. Every row below is verified to within `$0.01` by `scripts/hsa_shoebox_calculator.py --self-test`.*

| Household Scenario | Horizon | Upfront Shield | Cumulative Tax Saved | Shoebox Ending HSA | Annual Reimburse HSA | Taxable Brokerage | Shoebox vs. Annual | Shoebox vs. Taxable | Banked Receipts |
| :--- | :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Self · 22% Fed + 5% State + 7.65% FICA | 10 yrs | `34.65%` | `$15,246.00` | `$66,915.72` | `$44,103.55` | `$40,816.66` | `+$22,812.18` | `+$26,099.06` | `$15,000` |
| Self · 24% Fed + 5% State + 7.65% FICA | 20 yrs | `36.65%` | `$32,252.00` | `$204,831.14` | `$135,002.34` | `$112,329.57` | `+$69,828.80` | `+$92,501.58` | `$30,000` |
| Self · 32% Fed + 5% State + 7.65% FICA | 30 yrs | `44.65%` | `$58,938.00` | `$489,079.17` | `$322,347.64` | `$215,051.86` | `+$166,731.54` | `+$274,027.31` | `$45,000` |
| Family · 22% Fed + 5% State + 7.65% FICA | 30 yrs | `34.65%` | `$90,956.25` | `$972,600.63` | `$639,137.56` | `$504,924.63` | `+$333,463.07` | `+$467,676.00` | `$90,000` |
| Family · 24% Fed + 5% State + 7.65% FICA | 10 yrs | `36.65%` | `$32,068.75` | `$133,071.04` | `$87,446.68` | `$78,685.35` | `+$45,624.36` | `+$54,385.69` | `$30,000` |
| Family · 24% Fed + 5% State + 7.65% FICA | 20 yrs | `36.65%` | `$64,137.50` | `$407,334.66` | `$267,677.06` | `$223,382.66` | `+$139,657.60` | `+$183,952.00` | `$60,000` |
| Family · 24% Fed + 5% State + 7.65% FICA | 30 yrs | `36.65%` | `$96,206.25` | **`$972,600.63`** | `$639,137.56` | `$489,471.69` | **`+$333,463.07`** | **`+$483,128.94`** | `$90,000` |
| Family · 32% Fed + 5% State + 7.65% FICA | 30 yrs | `44.65%` | `$117,206.25` | `$972,600.63` | `$639,137.56` | `$427,659.96` | `+$333,463.07` | **`+$544,940.67`** | `$90,000` |
| Family · 24% Fed + 0% State (TX/FL/WA) | 30 yrs | `31.65%` | `$83,081.25` | `$972,600.63` | `$639,137.56` | `$537,431.15` | `+$333,463.07` | `+$435,169.48` | `$90,000` |
| Family · NJ 6.37% (Non-Conforming, 24% Fed) | 30 yrs | `31.65%` | `$83,081.25` | `$953,285.91` | `$626,445.03` | `$476,597.55` | `+$326,840.88` | `+$476,688.36` | `$90,000` |
| Family · CA 9.30% (Non-Conforming, 32% Fed, 1.45% Med) | 30 yrs | `33.45%` | `$87,806.25` | `$944,543.11` | `$620,699.76` | `$435,742.04` | `+$323,843.35` | `+$508,801.07` | `$90,000` |
| Family Both 55+ (`$10,750/yr`, Age 55–64) | 10 yrs | `36.65%` | `$39,398.75` | `$163,487.28` | `$110,258.86` | `$96,670.58` | `+$53,228.42` | `+$66,816.70` | `$35,000` |

---

## Methodology

1. **Contribution Timing & Medicare Cutoff:** Each annual contribution is applied at the start of the year (`(balance + contribution) * (1 + r)`). New HSA contributions stop automatically at age 65 (Medicare Part A/B enrollment), while existing balances continue compounding.
2. **California & New Jersey Non-Conformity:** Forty-eight states plus Washington, DC conform to IRC §223. California (FTB Schedule CA 540) and New Jersey (NJ-1040) tax HSA contributions and annual earnings. In `CA`/`NJ` scenarios, upfront state tax savings equal `0%`, state tax paid on contributions (`contribution * state_rate`) is tracked explicitly, and `22%` of nominal return (representing dividends and fund distributions) incurs annual state tax drag (`effective_hsa_return = r - r * 0.22 * state_rate`). Holding state-tax-exempt U.S. Treasury ETFs (31 U.S.C. §3124) or low-dividend index ETFs lowers annual friction further.
3. **Taxable Brokerage Baseline:** Invests the same pre-tax payroll dollars after federal, FICA, and state withholding (`contribution * max(0.45, 1 - (fed + fica + state))`), compounding at `r * (1 - 0.15 - state_rate * 0.25)` to approximate federal long-term dividend/capital-gains tax and state investment tax drag.

---

## Quick Start (Zero-Dependency Python 3 CLI)

No external packages are required (standard library only, Python 3.8+):

```bash
# 1. Validate all CSV/JSON tables and verify every scenario against the engine
python3 scripts/hsa_shoebox_calculator.py --self-test

# 2. Print the 2024-2026 IRS HSA, HDHP, Health FSA, LPFSA, and DCFSA limits table
python3 scripts/hsa_shoebox_calculator.py --limits

# 3. Search the 108-item IRS Pub 502 eligibility catalog
python3 scripts/hsa_shoebox_calculator.py --eligibility sunscreen
python3 scripts/hsa_shoebox_calculator.py --eligibility --status lmn_required

# 4. Run a custom 30-year Family Shoebox compounding simulation
python3 scripts/hsa_shoebox_calculator.py --simulate --tier family --years 30 --fed-pct 24 --state-pct 5 --fica-pct 7.65

# 5. Model a California non-conforming household (32% federal, 9.3% CA, 1.45% Medicare FICA)
python3 scripts/hsa_shoebox_calculator.py --simulate --tier family --years 20 --fed-pct 32 --state-pct 9.3 --fica-pct 1.45 --ca-nj --json
```

---

## Official Primary Sources

- [IRS Revenue Procedure 2025-19](https://www.irs.gov/pub/irs-drop/rp-25-19.pdf) — Official 2026 HSA contribution limits (`$4,400` / `$8,750`) and HDHP deductible/OOP thresholds
- [IRS Revenue Procedure 2025-32](https://www.irs.gov/pub/irs-drop/rp-25-32.pdf) — Official 2026 Health FSA salary reduction limit (`$3,400`) and maximum carryover (`$680`)
- [IRS Publication 969](https://www.irs.gov/publications/p969) — Health Savings Accounts and Other Tax-Favored Health Plans
- [IRS Publication 502](https://www.irs.gov/publications/p502) — Medical and Dental Expenses (qualified expense definitions)
- [IRS Notice 2004-50](https://www.irs.gov/pub/irs-drop/n-04-50.pdf) — Q&A 39 (no time limit on delayed HSA reimbursement) and Q&A 37 (mistaken distribution repayment)
- [IRS Nutrition, Wellness & General Health FAQs](https://www.irs.gov/individuals/frequently-asked-questions-about-medical-expenses-related-to-nutrition-wellness-and-general-health) — LMN rules for dual-purpose items and food/wellness exclusions
- [IRS About Form 8889](https://www.irs.gov/forms-pubs/about-form-8889) & [Instructions for Form 8889](https://www.irs.gov/instructions/i8889) — Annual HSA reporting rules
- [26 U.S.C. § 223](https://www.law.cornell.edu/uscode/text/26/223), [26 U.S.C. § 213](https://www.law.cornell.edu/uscode/text/26/213), and [26 U.S.C. § 129](https://www.law.cornell.edu/uscode/text/26/129) — Federal statutory text for HSAs, medical care, and the 2026 `$7,500` DCFSA cap
- [California FTB Schedule CA (540) Instructions](https://www.ftb.ca.gov/forms/2025/2025-540-ca-instructions.html) & [New Jersey Division of Taxation GIT-16](https://www.nj.gov/treasury/taxation/njit16.shtml) — Non-conforming state HSA rules

---

## Companion Interactive Tool & License

For interactive scenario sliders, searchable traffic-light Pub 502 filtering, FSA year-end forfeiture math, and local browser receipt storage for Form 8889 audit packs, see [HSA Vault Desk](https://hsavault.windseed.app/).

All data files and Python scripts in this repository are released under the [MIT License](LICENSE).
