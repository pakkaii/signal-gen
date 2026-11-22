# Sands China: does Macau's monthly gaming revenue forecast Sands China's quarter?

> **Independent review, 22 November 2026:** downgraded to "build with caution": against "same revenue as last quarter", which this test did not score, the forecast won 18 of 31 quarters outside 2020 to 2023 and 4 of the last 8. See `studies/REVIEW_OF_PASSES.md`.

## Verdict

**worth building:** for total net revenues, the Macau market total times Sands China's share from the quarter before beat both simple forecasts in at least 77% of quarters, with or without 2020 to 2023 (24 or 25 of 31 without; 39 or 40 of 47 with), and it held up recently (7 and 6 of the last 9). Casino revenue on its own is weaker against "same as a year ago" (22 of 31, and 5 of the last 9), so treat that figure as build with caution.

## What was tested

- **Figures:** Sands China's quarterly total net revenues and its casino revenue, in US$ million. Both come from parent Las Vegas Sands' (LVS) earnings releases.
- **Signal:** Macau's monthly gross gaming revenue (GGR: what all casinos keep from bets), from the regulator DICJ, summed over the quarter.
- **Target:** year-on-year growth, current quarter against the year-ago value in the same release.
- **Periods:** Q1 2015 to Q3 2026, 47 quarters (31 outside 2020 to 2023). Q3 and Q4 2014 are used only as starting values.

**Property changes:**
- The Parisian Macao opened on 13 September 2016. Growth from Q4 2016 to Q3 2017 includes it. The share forecast picks it up one quarter late (Q4 2016 forecast 13.8% against 11.6% actual).
- Sands Cotai Central was renovated and rebranded The Londoner Macao from 2020 to 2022. Its premium tables were closed in Q4 2020.
- From 2024, the Sheraton towers were converted into the Londoner Grand. Up to 2,550 rooms were out of service (Q3 2024).
- The releases list no satellite casinos, and none closed. All revenue comes from five properties plus ferry and other.
- A US accounting change (ASC 606) in 2018 restated the 2017 comparisons: net revenues fell 2.1 to 2.6% and casino revenue about 10%. Growth inside each release is on one basis. Only the Q1 2018 share forecast mixes the two bases (casino forecast 30.1% against 18.8% actual).

## Data used

- **Macau monthly gaming statistics** (CSV Name): DICJ yearly tables, January 2010 to October 2026, `https://www.dicj.gov.mo/web/en/information/DadosEstat_mensal/<year>/report_en.xml`. These are re-downloaded the same way as for Galaxy and Melco.
- **LVS 8-K filings** (outside source: SEC EDGAR, keyless): all 193 filed from October 2014 to November 2026 (CIK 1300514, https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=1300514&type=8-K). Each value's URL is in `reported.csv`.
- **Galaxy and Melco figures** (`../c_galaxy/reported.csv` and `../c_melco/comparison.csv`), used for the share comparison.

## Method

1. `get_data.py` downloads the data. `build_reported.py` reads each release.
   - **Net revenues:** the "Macao Operations" segment row from Q3 2016 (exact to $1m). Before that, the "Sands China Ltd." headline and its stated % change. Outside 2020 to 2023 the two agree within 0.9% (mean 0.4%).
   - **Casino revenue:** summed over the property tables.
   - **GGR estimate:** rebuilt from rolling-chip volume × win rate, non-rolling drop × win rate, and slot handle × hold. It is used for the share comparison only.
2. Two signal forecasts were tried, each against both simple forecasts:
   - (a) **market growth:** Sands China grows as fast as the market.
   - (b) **last quarter's share:** the quarter's market total times last quarter's ratio of Sands China revenue to the market.
3. Simple forecasts: "same year-on-year growth as last quarter" (S1) and "same as a year ago" (S2: zero growth). Misses are in percentage points (pp).

## Results

Forecast (b), last quarter's share. Each cell shows quarters closer, then average miss, signal vs simple:

| Cut | Net vs S1 | Net vs S2 | Casino vs S1 | Casino vs S2 |
|---|---|---|---|---|
| All (47) | 39; 6.8 vs 109.3 | 40; 6.8 vs 90.7 | 39; 10.6 vs 310.7 | 38; 10.6 vs 194.1 |
| Without 2020-23 (31) | 24; 3.8 vs 16.7 | 25; 3.8 vs 12.8 | 25; 4.3 vs 21.6 | 22; 4.3 vs 14.0 |
| 2015-19 (20) | 15; 3.2 vs 6.9 | 17; 3.2 vs 14.2 | 16; 3.8 vs 7.5 | 15; 3.8 vs 15.4 |
| Last 10, Q2 2024 on | 8; 4.0 vs 10.3 | 7; 4.0 vs 7.1 | 8; 4.8 vs 11.9 | 6; 4.8 vs 7.9 |
| Last 9, Q3 2024 on | 7; 4.3 vs 7.7 | 6; 4.3 vs 7.1 | 7; 5.2 vs 9.4 | 5; 5.2 vs 7.8 |

- **Medians:** net without 2020-23, 2.6 against 7.1 (S1) and 11.6 (S2). Last 9 quarters, 3.6 against 7.5 and 4.9.
- **Chance of luck:** 24 of 31 has a sign-test p of 0.002, which survives the four versions tried.
- **Forecast (a), market growth:** it won 20 and 21 of 31 for net, but only 4 of 9 recently against both simple forecasts. It is not usable.
- **Correlation of market growth with net growth:** 0.93 without 2020-23, 0.97 in 2015-19, and 0.62 in the last 9 quarters. For casino revenue it is 0.91 and 0.67.
- **Largest recent miss:** Q2 2026. The forecast said +9.0%, but revenue came in at -0.4%, because Sands China's share fell 2.2 pp.

**Market share** (outside 2020 to 2023):

| Measure | Level | Average move per quarter | As % of level |
|---|---|---|---|
| Sands China rebuilt GGR share | 21.6-25.7% | 0.88 pp | 3.7% |
| Sands China net revenue / market GGR | 22.0-25.9% | 0.88 pp | 3.6% |
| Sands China casino revenue / market GGR | 17.3-21.5% | 0.81 pp | 4.2% |
| Galaxy GGR share (2018 on) | 17.3-24.0% | 0.85 pp | 4.1% |
| Melco revenue / market GGR | 10.8-15.2% | 0.66 pp | 5.0% |

Sands China's share moves about as many points as Galaxy's, but less relative to its size. That is why carrying it forward works better than for Galaxy or Melco. Non-gaming income (malls, rooms) steadies the net figure. The rebuilt GGR share averaged 22 to 25% in every year outside 2020 to 2023.

## Lead

- DICJ posts each month's total on the first day or two of the next month, so the quarter's total is ready about 2 days after quarter end.
- LVS releases a median of 23 days after quarter end (range 17 to 34; Q4 26). The lead is therefore about 21 days.
- Sands China files on HKEX at the same time, the next Hong Kong morning (idea's link; not re-checked).
- **Earlier disclosures:** all 144 other 8-Ks were scanned (`lead_output.txt`).
  - LVS gives no revenue guidance or quarter-to-date figures in normal times.
  - Two bond-offering 8-Ks gave Sands China's monthly net revenues mid-quarter: April 2020 (1 June 2020) and July to August 2021 (8 September 2021). Both fall in the excluded years.
  - The hold (luck) comments come only inside the earnings release.

## Limits and next steps

- The last 9 quarters are few: 6 of 9 against "same as a year ago" is not significant on its own (p 0.25). Watch the next four.
- Luck (win rates) and the Londoner works move share, and the market total cannot see either.
- The rebuilt GGR could serve as a cleaner share base.
- Files: `reported.csv`, `reported_wide.csv`, `comparison.csv`, `summary.csv`, `analyse_output.txt`, `lead_output.txt`.
