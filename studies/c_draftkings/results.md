# DraftKings (and Rush Street): quarterly revenue from state regulators' gaming revenue by operator (21 December 2026)

**Question.** Several US states publish each online betting operator's gross gaming revenue (GGR: amounts bet less winnings paid):
- New York publishes it weekly.
- New Jersey, Massachusetts and Ohio publish it monthly.

These are the companies' own takings in those states, out a few weeks before the companies report. Do they forecast quarterly revenue?

**Short answer: promising but too few quarters to trust (DraftKings); too little coverage (Rush Street).**
- **DraftKings.** The method fixed in advance beat the hardest simple forecast in **10 of the 11 quarters from 2024 (miss 5.1% against 17.9%)**, and all of the last 8.
  - Eleven quarters is one short of the 12 the bar needs.
  - The idea scout's reviewer had already seen DraftKings' revenue for these quarters.
  - On the quarters before the last 8 the edge was small.
  - So it is held at caution until more quarters are in. The October–December 2026 results (February 2027) would be the 12th.
- **Rush Street Interactive (BetRivers).** The covered states were only 5% to 15% of its revenue, under the 15% rule; most of its business is in Pennsylvania, Michigan, Illinois and Latin America. The method also did badly there: 3 of 11.
- **FanDuel (Flutter's US business)** could not be included. Its US revenue is published only on flutter.com, whose terms forbid copying. SEC's document archive refuses scripts unless they send personal contact details, which this project does not do.

These are forecasts of a reported figure, not investment advice.

**The method** (frozen before any data was collected):
- revenue = the same quarter a year ago
- × (GGR in the covered states this quarter ÷ the same states a year ago, counting only states with data in both quarters)
- × the middle value of the last four quarters' "revenue growth ÷ GGR growth" (an adjustment for things GGR does not see: other states, promotions, other products).

| DraftKings, 2024Q1 to 2026Q3, against... | Won | Our average miss | Simple forecast's miss |
|---|---|---|---|
| **Same quarter a year ago × last quarter's growth (hardest, fixed in advance)** | **10 of 11** | **5.1%** | **17.9%** |
| Same as last quarter (hardest in hindsight) | 8 of 11 | 5.1% | 14.5% |
| Same quarter a year ago | 10 of 11 | 5.1% | 18.7% |
| Last 8 quarters (2024Q4 to 2026Q3; seen) | 8 of 8 | 4.7% | 20.2% |
| Before the last 8 (2023Q1 to 2024Q3) | 4 of 7 | 9.0% | 9.7% |

- **The hardest simple forecast was fixed on only 7 quarters.** In 2023 and early 2024 the method rested on New York alone and was no better than the simple forecast.
- **Once New Jersey and Massachusetts are both in (2025 on), it won 7 of 7 (4.4% against 19.8%).** In those quarters the covered states are about 40% of DraftKings' revenue.

## What changed after the review

Two independent reviewers re-read more than 35 source values, rebuilt every quarterly total and recomputed every count. All matched. They found three things, now corrected:

1. **Ohio posts too late for the forecast date.**
   - The method assumed every state's last month is out within 25 days of the quarter end. Ohio's monthly reports appear about 30 days after the month ends (server dates).
   - Under the frozen rule a state counts only once published, so Ohio is left out.
   - With Ohio (the first run, `score_first_run.txt`), DraftKings was 10 of 11 with a 7.1% miss.
2. **Five 2023 Massachusetts reports were missed** by the download script's file-name filter (February to May and December 2023). They are now included.
3. **Rush Street was not unseen.** The scout's reviewer had pulled its revenue and some state rows. That does not change its result.

New Jersey and Massachusetts post about 15 and 19 to 22 days after the month (server dates). DraftKings reports 32 to 45 days after the quarter ends, so the lead is about 1 to 3 weeks.

## Checks (`checks.py` → `checks_output.txt`)

- **Two independent extractions agree on every value:**
  - New York, 516 weekly rows;
  - New Jersey, 115 brand rows for 2025 to 2026 and 72 for 2024;
  - Massachusetts, 40 months;
  - Ohio, 110 rows.
  - The five added Massachusetts months were read once and checked against later reports' month-by-month tables.
- **New Jersey publishes revenue by brand only from January 2025.** 2024 brand figures come from the prior-year columns of the 2025 releases, which were public before the 2025 forecasts. Before 2024 New Jersey shows only casino licences, each covering several brands, so it cannot be used.
- **DraftKings' New Jersey figure** is its own brand plus Golden Nugget Online, which it has owned since May 2022. Its small Jackpocket casino brand (about 2% of its New Jersey online casino revenue) is left out, as frozen.
- **Revenue as first filed with the SEC.** DraftKings' revenue tag changed in 2025 ("including" to "excluding assessed tax"), but the values are identical. A few 2020 to 2021 inputs were taken from later filings; they only affect the 2023 simple forecasts.
- **Coverage rule:**
  - DraftKings: New York alone was 15.7% of 2023 revenue, just over 15%; about 40% from 2024.
  - Rush Street: 5% in 2023, 14% in 2024 and 2025.
- **Family verdict.** With Rush Street out, the family is DraftKings alone: too few quarters. The pooled rows with Rush Street in `scores.csv` are for information only (13 of 22).

## Data

- **New York:** Gaming Commission weekly mobile sports wagering files for DraftKings and Rush Street (gaming.ny.gov), January 2022 to December 2026.
- **New Jersey:** Division of Gaming Enforcement monthly press releases, January 2022 to November 2026 (nj.gov).
- **Massachusetts:** Gaming Commission monthly revenue reports, February 2023 to October 2026 (massgaming.com), DraftKings "accrual win".
- **Ohio:** Casino Control Commission sports gaming reports, 2023 to October 2026 (dam.assets.ohio.gov). Extracted but left out of the scoring (late posting).
- **Revenue:** data.sec.gov (company concept and company facts), results dates from 8-K filings.
- **Files:**
  - `get_data.py`, `get_missing_ma.py`;
  - `extraction/` (A and B, plus `ma_2023_extra.csv`);
  - `revenue.py` → `revenue.csv`;
  - `build_ggr.py` → `ggr_quarterly.csv`;
  - `score.py` → `periods.csv`, `scores.csv`, `score_first_run.txt`, `score_corrected_run.txt`;
  - `checks.py`.

## Added 23 December 2026: the company's own guidance

This study left out DraftKings' yearly revenue guidance, although our rules count guidance as a simple forecast. In November it pins down October to December: the middle of the range less the nine months already reported.

| Quarter | Guidance for the year | Implied quarter | Reported | Guidance's miss | Our miss |
|---|---|---|---|---|---|
| Oct to Dec 2023 | US$3.67 to 3.72 billion | $1,260m | $1,231m | 2.4% | 2.1% |
| Oct to Dec 2024 | US$4.85 to 4.95 billion | $1,525m | $1,393m | 9.5% | 6.6% |
| Oct to Dec 2025 | US$5.9 to 6.1 billion | $1,935m | $1,989m | 2.7% | 2.1% |

Our method was closer all three times, twice only narrowly, so the verdict does not change. For October to December 2026 guidance (US$6.35 to 6.55 billion) implies $2,032m. The live forecast must beat both that and the fixed benchmark. Sources: DraftKings' third-quarter releases of 2023, 2024 and 2026 read through Quartr; the 2025 range from press copies of its release found by web search.
