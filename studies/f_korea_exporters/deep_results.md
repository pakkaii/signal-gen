# Korean exporters, pooled deep test: does customs export data forecast reported revenue?

**Later note (26 December 2026): SK hynix is lowered to "build with caution".** A simple forecast left out here, last quarter's revenue x the change in DRAM export prices in won, was beaten in only 13 of 23 quarters, though our average miss is 35% smaller. See the [recheck](../recheck_passes/findings/sk_hynix.md).

> **Later note ([source check of 25 December 2026](../SOURCE_CHECK_2026-12-25.md)):** SK hynix's pass stands. Using only export figures that the Bank of Korea's calendar shows were already out, it won 22 of 23 quarters outside 2020 to 2023 and all of the last 8.

Fourth test under version 2 of the protocol. South Korea publishes what it exports, by product, within two weeks of each month's end. This test asks whether that count forecasts the revenue of Korean exporters whose product can be picked out of the records: memory chips (SK hynix, Samsung's memory division), instant noodles (Samyang Foods), cosmetics (APR) and cars (Hyundai).

## Verdicts

**Family verdict: worth building for the two memory-chip makers, using the plain solo signal; not testable yet for noodles and cosmetics.** "Korea's chip export value this quarter, in won, times the company's ratio to it last quarter" was closer than the simple forecast in 54 of 70 company-quarters (average miss 11.8 points of growth against 31.1), in 33 of 40 outside 2020 to 2023, and in 18 of 22 on the holdout (the last eight quarters, hidden until one final run; 17.3 against 47.8). It called the right side of the simple forecast 84% of the time and won every big-move quarter (24 of 24). The catch is access: the customs detail that completes the quarter 10 to 14 days before the release has to be downloaded by hand, and the company-level history for noodles and cosmetics sits in filings a script may not read without a registered key.

Named before the holdout:

- **Full-lead forecaster:** ridge regression on all inputs (it beat solo by more than 5% of the miss on both views before the holdout, the rule set in advance).
- **Peer forecaster:** solo adjusted by a least-squares fit on Micron's quarter (it ends a month earlier) and the other Korean chip maker's result when already out.

Each line: verdict against the simple forecast, quarters won / tested and average miss against the simple forecast's; outside 2020 to 2023; the holdout; then against the solo signal; then the lead.

**Solo signal (customs × last quarter's ratio, nothing fitted)**

- worth building: SK hynix (revenue): 30/38, 9.4 v 28.3; outside 2020-23 19/23, 8.9 v 32.4; holdout 7/8, 11.4 v 43.9. Direction 87%, big moves 13/13. Lead 10 days (minimum 7) with the customs file of the 15th.
- worth building: Samsung Electronics, memory division (sales): 21/26, 15.3 v 39.5; outside 11/11, 22.3 v 70.2; holdout 8/8, 27.1 v 78.6. Lead 14 days. Only 11 quarters outside 2020-23, and the figure is printed to one decimal of a trillion won.
- not testable: Samyang Foods (overseas sales): only 12 quarters of the figure could be read by script (the company's slide decks from 2024), giving 6 testable quarters, all inside the holdout. For information: solo 3/6, 12.0 v 12.1, a coin toss.
- not testable: APR Corp (overseas revenue): listed in February 2024, so at most about 11 quarters of growth exist, and the figures are in slide decks and filings that were not collected. The cosmetics export series is downloaded and ready.
- no lead: Hyundai Motor (monthly global sales): the company publishes the month's sales on the first or second working day; the customs detail by product arrives on the 15th. Only the 10-day and 20-day counts come earlier, and they are not available to a script (see Stage 0). Not modelled.

**Full-lead forecaster (ridge)** — every line is "worth building" against the simple forecast, which is the solo signal's doing; the test that matters is against solo:

- skip (against solo): SK hynix: closer than solo in 16/38, 9.3 v 9.4; holdout 3/8, 14.8 v 11.4 (worse).
- worth building (against solo): Samsung memory: 19/26, 10.1 v 15.0; outside 8/11, 18.1 v 22.3; holdout 5/8, 15.6 v 27.1.
- Samyang: 4/6 against solo, 10.8 v 12.0; too few to count.
- Family: build with caution against solo: 39/70, 9.7 v 11.7; outside 24/40, 11.8 v 13.0; holdout 12/23, 13.8 v 17.1.

**Peer forecaster (Micron and the other chip maker)**

- build with caution (against solo): SK hynix: 18/38, 7.9 v 9.4; holdout 6/8, 6.8 v 11.4. Micron files about a month before SK hynix reports, so no lead is lost.
- skip (against solo): Samsung memory: 13/26, 15.7 v 15.0; holdout 4/8, 28.2 v 27.1.

If every quarter were a coin toss, 0.01 of the 2 testable companies would clear the win-count bars by chance. **Multiple-testing warning:** 16 forecasters, each also refitted without 2020 to 2023 (32 fits), plus one rerun before the holdout to fix the peer model's training rows. Only the named ones and solo count.

## Terms

- **Customs export value:** what exporters declare at the border, by product code (HS code, the worldwide product list). Chips are HS 8542, memory chips 8542.32, instant noodles 1902.30, cosmetics 3304, cars 8703.
- **Ratio:** company revenue divided by Korea's export value of its product, both in won. **Solo signal:** this quarter's export value times last quarter's ratio; it assumes the ratio does not move. **Ratio movement:** the change in the ratio since last quarter (what the models try to forecast).
- **Growth:** revenue against the same quarter a year earlier, percent. **Miss:** average absolute error in points of growth. **Win:** a quarter where the forecast was closer than the simple forecast.
- **Simple forecast:** "same growth as last quarter". It was the harder one before the holdout (23 against 46 points for "same as a year ago") and on it (48 against 118).
- **Walk-forward:** each quarter is forecast by a model fitted only on earlier quarters. **Ridge:** a linear model that shrinks weak inputs towards zero. **No-fit:** a formula with nothing estimated.

## Stage 0: what a script can reach

| Source | Result |
|---|---|
| **UN Comtrade public preview API** | Works with no key: Korea's own monthly exports by HS code and partner, one month per call, 2013 to December 2025. Nothing for 2026 is loaded yet (about five months behind). |
| **Bank of Korea ECOS, demo key "sample"** | Works with no registration, 10 rows a call: export value index by product (chips, noodles, cosmetics, cars; to October 2026), export price index (DRAM, flash memory, noodles, cosmetics), export volume index, won/dollar rate. The value index is built from customs records: against Comtrade its year-on-year growth correlates 0.99 and differs by a median 2.2 to 2.5 points (0.01 for cars). |
| Customs statistics site (tradedata.go.kr), customs.go.kr | Refuse scripts ("automated programs are blocked", HTTP 400). **City and county data, and the 10-day and 20-day counts, are therefore manual only.** |
| Trade ministry release (1st of the month) | Document attachments in Korean; the English site refused the script. Manual. |
| KOSIS, data.go.kr, the filing system (OpenDART) | All need a registered key; the filing viewer's robots file bars scripts. |
| Company sites | SK hynix newsroom feed (every results release from 2012), Samsung slide PDFs (readable from 2019), Samyang decks (2024 on). Samsung's newsroom refused the script, so its preliminary earnings were not collected. |

What would unlock the rest: a free **data.go.kr service key** (customs exports by product, and by city or county) and a free **OpenDART key** (quarterly filings: Samyang's and APR's overseas sales back to 2016). By hand: tradedata.go.kr, export/import statistics, by product or by region (city/county) and product, enter the HS code and the towns (Wonju, Iksan, Miryang for Samyang), download the Excel file each month around the 15th. The menu path could not be confirmed by script.

## The panel

`panel.csv`: SK hynix revenue 2012 to Q3 2026 (from its results releases), Samsung memory sales 2019 to Q3 2026 (slides), Samyang overseas sales Q3 2023 to Q3 2026 (`samyang_overseas.csv`, read from decks). Customs value in dollars is Comtrade to 2025 and the Bank of Korea index scaled to Comtrade for 2026 (`customs_monthly.csv`), converted at each month's average rate. Tested: Q1 2017 to Q3 2026, 70 scored company-quarters (40 outside 2020 to 2023); holdout Q4 2024 to Q3 2026 (22). `scope_changes.csv` excludes SK hynix's Q1 2022, when Intel's flash business (made in China) joined its accounts.

## First check: does customs see the company?

| Company | Ratio (median; first → last) | Ratio movement per quarter | Correlation of growth | Correlation of quarterly changes |
|---|---|---|---|---|
| SK hynix (58 quarters) | 0.32; 0.21 → 0.59 | 5.7% | 0.95 | 0.84 |
| Samsung memory (31) | 0.53; 0.53 → 0.79 | 6.0% | 0.98 | 0.83 |
| Samyang (12) | 0.77; 0.66 → 0.93 | 7.2% | 0.83 | 0.43 |

All three are seen. The two chip makers together are about 85% of Korea's chip exports in won, rising to nearly 140% in 2026: revenue is running ahead of what crosses the Korean border (overseas plants, and sales booked by overseas arms at higher prices). Samyang's own decks say its noodle exports were 48% of Korea's in 2021 and 67% in 2025, so the ratio drifts up by design. A drifting ratio is the solo signal's main weakness.

## Inputs for the ratio movement

Correlation with the ratio movement before the holdout (all / outside 2020 to 2023):

| Input | Why it should help | Correlation |
|---|---|---|
| Own last movement, and a year ago | movements reverse or repeat seasonally | 0.06 / 0.09 |
| Exchange rate change | sales are in dollars | -0.10 / 0.00 |
| China and Hong Kong share of exports; US share | goods shipped to own overseas arms are sold later | 0.28 / -0.08; -0.05 / 0.45 |
| Export price index (DRAM and flash); unit value | company prices move before transfer prices | 0.53 / 0.45; 0.49 / 0.46 |
| Timing: months shifted one earlier | shipped this month, sold next | -0.33 / -0.29 |
| Memory share of chip exports | isolates memory from other chips | 0.61 / 0.14 |
| **Wikipedia views** (company and brand pages) | attention follows demand | -0.01 / -0.41: fails the check |
| Micron's growth minus customs growth | a rival sells the same products | 0.34 / 0.17 |
| Other chip maker's ratio movement, if out | same market | 0.88 / 0.74 (12 quarters) |

Only Wikipedia is company-level alternative data with history, and it does not see the company. No second alternative category has history; app and web ranks are on `studies/collector_list.csv`.

## Results

All companies. Each cell: wins against the simple forecast / rows, average miss; then how often closer than solo.

| Forecaster | Before holdout | Outside 2020-23 before holdout (refit) | Holdout |
|---|---|---|---|
| Simple: same growth as last quarter | –, 23.4 | –, 29.9 | –, 47.8 |
| **Solo (no-fit)** | 36/48, 9.3 | 15/18, 7.9 | 18/22, 17.3 |
| Months shifted one earlier (no-fit) | 38/48, 11.9; 20/50 | 16/18, 11.8; 6/19 | 18/22, 27.4; 8/23 |
| Own history | 35/48, 10.4; 15/50 | 15/18, 7.7; 8/19 | 16/22, 16.7; 14/23 |
| Exchange rate | 36/48, 10.1; 21/50 | 16/18, 8.3; 10/19 | 17/22, 17.4; 14/23 |
| Destination split | 33/48, 10.9; 19/50 | 15/18, 9.2; 11/19 | 17/22, 18.5; 7/23 |
| Price | 37/48, 9.1; 26/50 | 15/18, 8.6; 10/19 | 14/22, 19.6; 12/23 |
| Timing | 37/48, 9.5; 22/50 | 16/18, 7.4; 10/19 | 15/22, 16.0; 11/23 |
| Memory split | 39/48, 8.3; 29/50 | 15/18, 8.1; 8/19 | 17/22, 16.1; 6/23 |
| Wikipedia | 35/48, 10.2; 14/50 | 14/18, 8.9; 5/19 | 17/22, 17.6; 15/23 |
| **Peers *(named, peer)*** | 36/48, 8.9; 21/50 | 15/18, 8.2; 6/19 | 16/22, 16.0; 10/23 |
| **Ridge, all inputs *(named, full lead)*** | 38/48, 7.8; 27/50 | 15/18, 7.3; 9/19 | 18/22, 14.0; 12/23 |
| Lasso / tree / forest / boosting | 8.5 / 10.9 / 8.8 / 8.2 | 7.1 / 7.7 / 7.3 / 7.8 | 15.0 / 18.7 / 15.6 / 14.3 |
| Ridge with peers | 40/48, 7.4; 28/50 | 15/18, 7.0; 9/19 | 17/22, 13.7; 12/23 |

Solo by era, against simple: 2017 to 2019, 10/12 (6.1 v 20.5); 2020 to 2023, 21/30 (10.1 v 19.4); 2024 before the holdout, 5/6 (11.6 v 48.6); holdout, 18/22 (17.3 v 47.8).

- **The solo signal carries the result.** Misses are larger on the holdout because growth itself was 200% to 470% in 2026; the win rate did not fall.
- **Ridge improves the average but not the win rate.** It was closer than solo in 12 of 23 holdout rows; the gain is Samsung's, whose ratio jumped in 2026, and for SK hynix ridge was worse (14.8 against 11.4).
- **What each addition did on the holdout** (solo 17.1 on 23 rows): timing 15.4, peers 15.8, memory split 15.9, own history 16.6, exchange rate 16.8, Wikipedia 16.8, destination 17.7, price alone 18.9. None wins more than 15 of 23. The memory and destination splits had no 2026 data (Comtrade).
- **Peers help SK hynix only:** 6.8 against 11.4 on the holdout, 6 of 8. Worth re-scoring after four more quarters.
- **Direction and big moves:** solo called the right side of the simple forecast in 84% of rows (91% on the holdout) and won all 24 big-move rows; ridge 87% and 24 of 24.

## Lead and timeline

Customs detail for the last month of a quarter is taken as public on the 15th: 10 days before SK hynix reports (minimum 7), 14 before Samsung's full results, about 30 before Samyang. By script alone the last month arrives only at month end (the Bank of Korea index), after SK hynix has reported. The trade ministry's release on the 1st would give chips 24 days ahead, by hand. Samsung's preliminary earnings (about the 7th) give company totals, not memory sales, so they do not remove the lead.

Named full-lead forecast (average miss):

| Days before release | Before holdout | Outside 2020-23 | Holdout |
|---|---|---|---|
| 60 (one month public) | 13.3 | 14.4 | 22.3 |
| 30 (two months) | 10.5 | 11.6 | 16.0 |
| 14 | 9.4 | 9.7 | 14.7 |
| 3 (all three) | 7.8 | 6.8 | 14.0 |

Every stage still beats the simple forecast (23 and 48 points); the forecast is only as good as final once the third month is public.

## Limits and next steps

- Publication dates are assumed from the sources' calendars, not recorded. Customs and index figures are the latest revision, not first prints.
- 2026 customs values are the Bank of Korea index scaled to dollars, within about 2 points of growth of the customs figure.
- Samsung's release dates are the slide file's creation date plus one day; a few early quarters are assumed at 29 to 30 days after quarter end. Samyang's are assumed at 45 days after quarter end where the deck was posted later.
- Two companies carry the family result, and their ratios are drifting up; a ratio that keeps rising makes solo run low.
- Next: the owner registers the two free keys (or downloads by hand) to test Samyang with Wonju, Iksan and Miryang noodle exports and filings back to 2016, and APR; save the 10-day and 20-day counts and the ministry table going forward.

## Deviations from the design

- Three companies, not five to eight: Nongshim, Amorepacific, Cosmax, Kia and APR were not collected (filings need a key; time went on access). Hyundai was judged on timing alone.
- No region-level test and no 10-day or 20-day counts (not scriptable).
- Only one alternative-data category (Wikipedia), and it stayed in the ridge model although it failed the check.
- The Bank of Korea index stands in for customs dollars in 2026; Samsung's preliminary earnings were not collected.
- Samyang's verdict is "not testable" rather than "too few quarters" (the label the rule in `verdicts.csv` prints), because its six quarters show nothing either way.

Scripts: `get_data.py`, `get_skhynix.py`, `get_samyang.py`, `pdftext.py` (a small PDF text reader), `build_panel.py`, `features.py`, `analyse.py` (`--no-holdout` hides the last eight quarters), `append_collector.py`, shared `studies/deep_helpers.py`. Outputs: `panel.csv`, `customs_monthly.csv`, `features.csv`, `summary.csv`, `verdicts.csv`, `forecasts.csv`, `timeline.csv`, `sees_company.csv`, `source_checks.csv`, `scope_changes.csv`, `analyse_output.txt`. Sources outside the source list: Bank of Korea ECOS, company investor-relations sites, SEC EDGAR (Micron); UN Comtrade and Wikipedia pageviews are in the list.

## Update: Samyang Foods and APR (22 November 2026)

The two consumer exporters were "not testable" above because a script could not read their past figures. The owner asked for those figures to be read through the owner's Quartr connection (the companies' own reports and results decks; one page link per value in `samyang_overseas.csv` and `apr_reported.csv`). Every signal is still the free export count. Nothing changed for SK hynix or Samsung (`panel.csv` is byte-for-byte the same).

**What was read.** Samyang: overseas and total sales for 19 quarters, Q1 2022 to Q3 2026 (Quartr holds nothing before the Q1 2023 report, so 2016 to 2021 are still missing). The 12 quarters of the first test agree to within KRW 0.04bn. APR: 15 quarters, Q1 2023 to Q3 2026, four of them from before its 2024 listing; Q3 2026 overseas is 93.5% of revenue. No figure is estimated; nine are the difference of two printed figures (said in each note).

**Verdicts** (solo signal = exports this quarter × last quarter's ratio of sales to exports; named for both before the single holdout run, because neither has 12 tested quarters before it):

- build with caution: Samyang Foods (overseas sales): closer than "same growth as last quarter" in 10 of 14 quarters, average miss 13.4 points of growth against 23.4; outside 2020 to 2023, 7 of 11 (12.7 v 18.4), short of the 70% bar; holdout 5 of 8 (11.0 v 15.1). Right side of the simple forecast 79% of the time; won all 5 big-move quarters. Lead 30 days by hand (minimum 22), 17 by script (minimum 9).
- skip: APR Corp (overseas revenue): 2 of 10 quarters, miss 41.4 against 25.4; holdout 2 of 8 (45.8 v 31.1). Only 10 scored quarters, so this is a short record, but nothing in it is promising. Lead 22 days by hand, 9 by script.

**Does customs see the company?** Samyang, yes but loosely: its overseas sales were 54% of Korea's noodle exports in early 2022 and 93% in Q3 2026 (up about 3% a quarter, as overseas sales arms add their mark-up), and the ratio moves 7.6% a quarter while growth itself changes 17 points a quarter. Quarterly changes correlate 0.52. APR, no: it went from 1.9% of Korea's cosmetics exports to 14.8% in three years, the ratio moves 17% a quarter, and its growth (about 180%) has nothing to do with the national line's (about 20%); the correlation is negative.

**Other no-fit versions** (not counted; Samyang's last six quarters were already scored once with solo in the first test, 3 of 6): four-quarter average ratio, Samyang 11 of 14 (13.4), holdout 6 of 8 (9.6); drift-adjusted, Samyang 10 of 14 (14.9), APR 5 of 10 (33.5, still worse than simple); export growth applied to last year, Samyang 6 of 14, APR 0 of 10; destination split (to Q4 2025 only), Samyang 3 of 4, APR 0 of 7. Twelve versions in all, so the average-ratio result is a lead to re-score, not a finding.

**Limits.** Samyang has 14 scored quarters, three of them before 2024. Release dates for 2022 and the fourth quarters are assumed at 45 days after quarter end. Customs months are taken as public on the 15th (by hand) or the 28th (Bank of Korea index, by script). Cosmetics to Japan and Europe were added from the same keyless source (`get_cosmetics_dest.py`); it has no 2026 destinations.

Scripts: `write_reported_quartr.py`, `build_panel.py` (writes `panel_consumer.csv`), `analyse_consumer.py`. Outputs: `consumer_*.csv`, `analyse_consumer_output.txt`.
