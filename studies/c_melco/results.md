# Melco Resorts: does Macau's monthly gaming revenue forecast Melco's quarter?

## Verdict

**worth building:** the Macau market total times Melco's share from the quarter before beat the simple forecast in 24 of 32 quarters outside 2020 to 2023 (average miss 5.1 against 17.3 points) and 37 of 48 overall, for both the Macau figure and the group total. The edge comes mostly from 2014 to 2019 (18 of 21). Since Q3 2024 it won only 4 of 9, the same as Galaxy, so watch it before relying on it.

**Recorded in `ideas.csv` as build with caution (review note, 20 Nov 2026).** The win counts meet the bar for "worth building", and the 24 of 32 record is very unlikely to be luck (sign test p = 0.004). But almost all of the edge comes from 2014 to 2019, when the Macau market swung hard. In the calm quarters since Q3 2024 it is a coin toss (4 of 9, worse median miss), and Galaxy, tested with the same signal, was recorded as build with caution for the same reason. If it wins most of the next four quarters, move it up.

## What was tested

- **Figures:** quarterly operating revenue (called "net revenue" before 2018) of Melco's Macau properties: City of Dreams Macau, Studio City, Altira and Mocha. The group total is the second figure. All in US$ million.
- **Signal:** Macau's monthly gross gaming revenue (GGR: what all casinos keep from bets), from the regulator DICJ, summed over the quarter.
- **Target:** year-on-year growth. Both values come from the same release, so they are on the same accounting basis.
- **Periods:** reported Q3 2014 to Q3 2026 (49 quarters). Tested Q4 2014 to Q3 2026 (48 quarters; 32 outside 2020 to 2023).

**Changes to the property set:**
- Studio City opened on 27 October 2015. It counts as zero before then, so growth from Q4 2015 to Q3 2016 includes the new property.
- Grand Dragon Casino was counted in "Mocha and Other" from 27 June 2022 and closed in September 2025.
- Three Mocha clubs closed between September and December 2025 under the gaming law, and three remain. Mocha fell from about US$30m to US$15m a quarter, which takes about 1.4 points off Macau growth from Q4 2025 to Q3 2026.
- The group total also added City of Dreams Manila (2015), Cyprus (2018), City of Dreams Mediterranean (2023) and City of Dreams Sri Lanka (August 2025).

## Data used

- **Macau monthly gaming statistics** (CSV Name): DICJ yearly tables, January 2010 to October 2026, `https://www.dicj.gov.mo/web/en/information/DadosEstat_mensal/<year>/report_en.xml`. These are re-downloaded the same way as in the Galaxy test.
- **Melco's 6-K filings** (outside source: the company's own SEC filings): all 320 filed from October 2014 to November 2026, from https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=1381640&type=6-K. The earnings releases are exhibit 99.1. Each value's URL is in `reported.csv`.
- **Studio City International Holdings 6-Ks** (outside source), 145 filings from 2018 to 2026, CIK 1713334. They were used only for the lead check.
- **Galaxy's figures:** `studies/c_galaxy/reported.csv`, used for the share comparison.

## Method

1. `get_data.py` downloads everything. `build_reported.py` reads each quarter's own release: the property paragraphs, plus the group total from the income-statement table, because the text rounds it to US$0.01 bn.
2. The release date is the earlier of the press-release dateline and the 6-K filing date.
3. Forecasts of growth, using only data public before the release (3 methods tried):
   (a) **market growth:** Melco grows as fast as the market.
   (b) **last quarter's share:** this quarter's market total times last quarter's ratio of Melco revenue to the market.
   (c) **fitted line:** a straight line between market growth and Melco growth, fitted on earlier quarters only.
4. Simple forecast: "same year-on-year growth as last quarter". Misses are in percentage points (pp).

## Results

Forecast (b), last quarter's share, against the simple forecast:

| Cut | Figure | Signal closer | Average miss, signal vs simple (pp) | Median miss |
|---|---|---|---|---|
| All quarters | Macau | 37 of 48 | 7.3 vs 46.9 | 5.4 vs 10.7 |
| Without 2020-2023 | Macau | 24 of 32 | 5.1 vs 17.3 | 4.8 vs 6.7 |
| Without Q1 2020 to Q2 2024 | Macau | 22 of 30 | 5.0 vs 8.0 | 3.9 vs 6.4 |
| 2014-2019 | Macau | 18 of 21 | 4.9 vs 8.8 | 3.4 vs 7.0 |
| Q3 2024 on | Macau | 4 of 9 | 5.3 vs 6.1 | 6.3 vs 5.5 |
| All quarters | Group | 34 of 48 | 7.9 vs 32.1 | 5.7 vs 9.0 |
| Without 2020-2023 | Group | 24 of 32 | 4.6 vs 12.7 | 4.0 vs 6.7 |
| Q3 2024 on | Group | 4 of 9 | 3.8 vs 5.4 | 3.3 vs 3.8 |

The cut without Q1 2020 to Q2 2024 also removes 2024, when the simple forecast carried forward the 338% recovery growth.

The other two failed. On Macau, (a) market growth won 25 of 48 and 14 of 32 without 2020-2023 (miss 9.5 vs 17.3); (c) fitted line won 20 of 41 and 8 of 25. On the group, (a) won 20 of 48 and 12 of 32; (c) 24 of 41 and 10 of 25. Correlation of market growth with Melco's growth: 0.93 all quarters, 0.83 without 2020-2023 (group 0.96 and 0.80). The chance of (b)'s 24 of 32 by coin-flip luck is 0.004 (sign test), which survives having tried three methods.

**Share moves.** Melco's Macau revenue ran at 10.8% to 15.2% of the market GGR outside 2020 to 2023. It moved 0.66 pp a quarter on average (largest 1.83 pp), which is 5.0% of its level (largest 13.8%). Over Galaxy's window (2018 on, without 2020 to 2023) the figures are:

| Measure | Average move per quarter | As % of level |
|---|---|---|
| Melco revenue ratio | 0.65 pp | 4.8% |
| Galaxy GGR share | 0.85 pp | 4.1% |
| Galaxy net-revenue ratio | 0.73 pp | 3.7% |

Melco's share moves slightly more than Galaxy's in relative terms. (b) looks better for Melco mainly because its history includes 2014-2016, when the market swung hard and carrying forward last quarter's growth failed at the turns. Share drift still bites: in Q3 2026 Macau revenue fell 13.0% while the market fell 3.8%; (b) said -5.8%, the simple forecast -8.8%.

## Lead

- DICJ posts each month's total in the first day or two of the next month, so the quarter's market total is ready about 2 days after quarter end.
- Melco releases a median of 37 days after quarter end: 34 to 36 days for Q1 to Q3 and 50 days for Q4, with a range of 24 to 60. The lead is therefore a median of 35 days (22 to 58).
- **Earlier disclosures:** none found that gives the number.
  - Melco gives no monthly figures, no revenue guidance and no preliminary results.
  - The "earnings release date" 6-Ks give only the date.
  - Five bond-offering 6-Ks (July 2020, January 2021, February 2022) had "preliminary quarter information" sections. These gave only qualitative comments and cash balances.
  - Studio City International's results came out 0 to 4 days after Melco's (median 1), never before.

## Limits and next steps

- The recent record is weak: 4 of 9 since Q3 2024. The win rate rests on 2014 to 2019.
- The ratio includes non-gaming revenue and is net of rebates. Melco's property tables (rolling-chip volume × win rate, mass drop × hold) could rebuild true GGR and give a cleaner share.
- Luck (win rates) moves Melco's revenue, and the market total cannot see it.
- Files: `reported.csv`, `reported_yearago.csv`, `comparison.csv` (quarter by quarter) and `analyse_output.txt` (the outputs of `analyse.py` and `lead.py`).
