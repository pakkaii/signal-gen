# Airports, deep test: do daily flight counts forecast the monthly passengers airport operators report?

**Update, 16 December 2026.** The airports were tested again in [`../f_eurocontrol/results.md`](../f_eurocontrol/results.md), which replaces the verdicts below. The statement that a script has no daily count before the releases is wrong: Eurocontrol publishes a daily airport file each morning.

Eighth test under version 2 of the protocol. An airport operator's main figure is passengers, published every month. Official daily counts of flights at each airport are free. This test asks whether those counts, complete or part-complete before the operator's own release, forecast the passenger figure. Seven listed operators were pooled: Aena and Athens International Airport (the two ideas under test), plus Fraport, Flughafen Wien, Flughafen Zürich, Copenhagen Airports and Aéroports de Paris.

## Verdicts

**Family verdict: build with caution, and only with a flight count you collect yourself.** Three findings:

1. **By script today there is no lead.** Eurocontrol's file holds daily counts but is published once a month, a median 16 days after month end. Athens, Copenhagen and Zürich always report first; Aena, Fraport and Vienna report first in 86% to 95% of months.
2. **A daily count does exist before every release** (the adsb.lol tracker archive publishes each day the next day), but it is about 3.5 GB a day and was not downloaded. The backtest below uses Eurocontrol's daily counts as a stand-in for it.
3. **The plain formula fails; a seasonal one works.** The forecaster the design named (flights times last month's passengers per flight) lost to the simple forecast at six of seven operators. A second formula from the design (flight growth times the recent trend in passengers per flight) beat the simple forecast at all seven, before the holdout and on it. The naming rule did not allow it, so it is reported as a challenger declared before the holdout, not as a pass.

Each line: months won / tested and average miss against the simple forecast's (points of growth), outside 2020 to 2023; then the holdout (each operator's last 12 months, hidden until one final run). "Named" is the forecaster the rule picked; "challenger" is the seasonal formula. Lead assumes a daily count that is public the next day.

- **skip: Aena (Spanish network passengers).** Named (plain): 25/63, 2.46 v 2.08; holdout 5/12, 1.70 v 1.01. Challenger: 46/63, 1.07 v 2.08; holdout 7/12, 0.83 v 1.01 (one month short of the bar); big-move months 19/21. Lead 11 days with a daily count; none by script.
- **build with caution: Athens International Airport.** Named (plain): 31/67, 2.83 v 3.01; holdout 5/12, 2.61 v 2.80: a smaller miss but fewer than half the months won. Challenger: 42/67, 1.99 v 3.01; holdout 10/12, 1.20 v 2.80. Lead 5 days with a daily count; **no lead by script** (Athens reports on day 5 to 7).
- **skip: Fraport (Frankfurt passengers).** Named: 30/67, 3.38 v 3.08; holdout 5/12, 2.81 v 4.18. Challenger: 46/67, 1.63 v 3.08; holdout 9/12, 1.52 v 4.18; big-move months 23/23. Lead 12 days with a daily count.
- **skip: Flughafen Wien (Vienna passengers).** Named: 15/66, 5.22 v 2.95; holdout 4/12. Challenger: 41/66, 2.25 v 2.95; holdout 10/12, 1.21 v 2.44. Lead 14 days with a daily count.
- **skip: Flughafen Zürich.** Named: 15/63, 5.34 v 2.32; holdout 4/12. Challenger: 35/63, 1.87 v 2.32; holdout 8/12, 1.52 v 2.09. Lead 9 days.
- **skip: Copenhagen Airports.** Named (pooled ridge, picked by the rule): 25/50, 3.49 v 2.75; holdout 3/12, 6.21 v 3.34. Challenger: 37/62, 2.08 v 2.65; holdout 8/12, 1.82 v 3.34. Lead 3 days.
- **skip: Aéroports de Paris (Charles de Gaulle plus Orly).** Named: 30/61, 2.64 v 2.33; holdout 6/12, 2.28 v 1.83. Challenger: 37/61, 1.81 v 2.33; holdout 6/12, 1.66 v 1.83. Lead 15 days.

All seven challenger results would read "build with caution" (a smaller miss on every view, but under 70% of months won at six of seven). If every month were a coin toss, 0.001 of the 7 named forecasters would clear the win-count bars, and none did. For the challenger, 1.4 of 7 operators would win 8 of 12 holdout months by chance; 5 did. **Versions tried:** 7 forecasters (4 formulas, 2 pooled models, 1 script-only formula) on 7 operators, at 6 points on the timeline; two runs before the holdout; the holdout was scored once.

## Terms

- **Flights / movements:** take-offs plus landings. **IFR:** flights under air traffic control, which is all airline traffic. **Passengers per flight ("the ratio"):** monthly passengers divided by monthly flights.
- **Growth:** the month against the same month a year earlier, percent. **Miss:** average absolute error in points of growth. **Win:** a month where the forecast was closer than the simple forecast.
- **Simple forecasts:** "same growth as last month" and "same as a year ago". "Same growth as last month" was the harder one for every operator before the holdout (2.3 to 3.1 points outside 2020 to 2023, against 3.8 to 9.2).
- **No-fit:** a formula with nothing estimated. **Pooled ridge:** one linear model across all operators that shrinks weak inputs towards zero.
- **Holdout:** each operator's last 12 months (this replaces "eight quarters" for a monthly figure). The windows end between April and October 2026, where each operator's data ends.

## Stage 0: timing and access

| Source | Script? | When public | History |
|---|---|---|---|
| **Eurocontrol performance data**, daily airport traffic | Yes, keyless, yearly CSV files on www.eurocontrol.int. Terms: copy with credit, "not used for commercial purposes". The portal ansperformance.eu refuses scripts | **Once a month, whole months only.** 22 dated releases: 11 to 21 days after month end, median 16. The file of 16 November 2026 ends on 31 October | January 2016 on. The 2016 to 2023 files have not changed since March 2024; the last three years are rewritten monthly, so recent months can be revised |
| **adsb.lol** daily archive | Yes, keyless, open licence (ODbL). **Not downloaded: about 3.5 GB a day** | Each day the next day (20 November appeared 21 November, 05:14 UTC) | March 2023 on; arrivals and departures must be worked out from aircraft tracks |
| **Eurocontrol flight list** (from OpenSky), one row per flight with the airline | Yes, keyless, about 20 MB a month | Months late (January 2026 dated 20 May 2026) | January 2022 on |
| **OpenSky Network** | No: history needs an account. Not used | | |
| **Eurostat** monthly passengers by airport | Yes, keyless. Reported history only | 2 to 7 months late | 2015 on |

Operators' releases, and how much of the month's flight count is public before them (median Eurocontrol day 16; "daily count" means public the next day):

| Operator | Reports, days after month end | Eurocontrol file out first | Daily count public 14 / 7 / 3 / 1 days before the release |
|---|---|---|---|
| Copenhagen | 4 (1 release dated) | never | all but 11 days / all but 4 / all / all |
| Athens | 6 (8 dated: 5 to 7) | never | all but 9 days / all but 2 / all / all |
| Zürich | 10 (2 dated: 10, 11) | never | all but 5 days / all / all / all |
| Aena | 12 (3 dated: 12 to 14) | 5% of months | all but 3 days / all / all / all |
| Fraport | 13 (6 dated: 11 to 15) | 9% | all but 2 days / all / all / all |
| Vienna | 15 (6 dated: 12 to 18) | 14% | all / all / all / all |
| Paris | 16 (4 dated: all 16) | 27% | all / all / all / all |

No operator is "no lead" under the owner's rule, because a daily count exists before every release. Through Eurocontrol's file alone, all seven are no lead in most months. Full table: `timing.csv`.

**Reported history.** Fraport: its own monthly files, 2016 to October 2026, by script. Athens: its own monthly PDF for 2025 and 2026, Eurostat before. The other five: Eurostat. Checks against the operators' own figures (`eurostat_check.csv`):

- Fraport: 125 months, every one within 0.56%, growth within 0.18 points.
- Zürich: January to May 2026 within 0.07%.
- Aena: Eurostat's Spanish airports sum to 0.37% under Aena's Spanish network; the 26 airports present in both sources every month carry 97.3% of it.
- Athens: 0.5% to 1.1% under in 2025, but **1.9% and 2.5% under in January and February 2026**. Athens' own table was used for 2025 and 2026.
- Vienna: within 1% in 5 of 6 months of 2026; January is 1.7% under. Eurostat's newest months run low, which adds up to a point of noise to recent Vienna growth.

## First check: do flights see the passengers?

Full months, outside 2020 to 2023 (`sees_company.csv`):

| Operator | Passengers per flight, 2017 → 2025 | Seasonal swing | Ratio moves month to month | Trend in the ratio changes per month | Passenger growth changes per month | Correlation of growth | of changes |
|---|---|---|---|---|---|---|---|
| Aena | 130 → 139 (+7%) | 17% | 2.0% | 0.8 points | 1.7 points | 0.89 | 0.76 |
| Athens | 116 → 120 (+4%) | 16% | 2.5% | 1.9 | 2.4 | 0.83 | 0.65 |
| Fraport | 138 → 137 (-1%) | 19% | 2.9% | 1.5 | 2.1 | 0.85 | 0.86 |
| Vienna | 105 → 127 (+22%) | 29% | 4.5% | 1.3 | 1.9 | 0.90 | 0.56 |
| Zürich | 114 → 121 (+6%) | 26% | 4.8% | 1.3 | 1.5 | 0.70 | 0.57 |
| Copenhagen | 114 → 125 (+10%) | 31% | 4.1% | 1.7 | 1.9 | 0.83 | 0.27 |
| Paris | 144 → 153 (+6%) | 11% | 2.1% | 1.7 | 2.1 | 0.60 | 0.72 |

- **The flight count itself is exact.** Eurocontrol's Frankfurt count matches Fraport's own reported movements with a median gap of 0.00% and never more than 0.46%, over 130 months.
- **Passengers per flight is not steady.** It swings 11% to 31% between winter and summer and moves 2% to 5% from one month to the next, more than passenger growth itself changes (about 2 points). That is why the plain formula fails.
- **Against the same month a year earlier the ratio is much steadier,** drifting upwards as planes get bigger and fuller (22% at Vienna, where low-cost airlines grew). The trend in that drift still changes by 0.8 to 1.9 points a month, nearly as much as growth does. Aena, a sum of 26 airports, is the steadiest (0.8); the single airports are noisier.

## Results

Wins against the simple forecast / months, and average miss v the simple forecast's, all seven operators together (`summary.csv`; per operator in `analyse_output.txt`):

| Forecaster | 2017-19 | 2020-23 | 2024 to holdout | Holdout | Outside 2020-23 |
|---|---|---|---|---|---|
| Plain: flights × last month's ratio *(named for six)* | 73/231, 4.30 v 2.53 | 271/336, 19.9 v 89.5 | 56/134, 3.58 v 2.90 | 32/84, 3.13 v 2.53 | 161/449, 3.87 v 2.64 |
| **Seasonal: flight growth × ratio trend *(challenger)*** | 146/231, 1.81 | 204/336, 73.2 | 80/134, 2.10 | 58/84, 1.40 | 284/449, 1.82 |
| Flights × twelve-month ratio | 82/231, 4.95 | | 61/134, 3.93 | 26/84, 3.73 | 169/449, 4.42 |
| Flight growth alone | 93/231, 3.01 | | 74/134, 2.48 | 46/84, 1.93 | 213/449, 2.65 |
| Pooled ridge, all months *(named for Copenhagen)* | 94/147, 1.56 | | 40/134, 5.15 | 28/84, 3.64 | 162/365, 3.36 |
| Pooled ridge fitted without 2020-23 | 94/147, 1.56 | | 97/134, 1.90 | 60/84, 1.39 | 251/365, 1.64 |
| Script-only: last month's flight growth × ratio trend | 121/231, 2.35 | | 77/134, 2.61 | 51/84, 2.22 | 249/449, 2.41 |

- **Plain formula:** poor outside the shutdown years (36% of months won). It was the best formula in 2020 to 2023, when flights collapsed and recovered and anything tied to the actual flight count beat a forecast built on growth rates.
- **Seasonal formula:** 63% of months won outside 2020 to 2023 with a miss about 30% smaller; 69% and 45% smaller on the holdout. It called the right side of the simple forecast 78% of the time and won 131 of the 150 biggest-move months. It was closer than the plain formula in 344 of 449 months.
- **What each addition contributed.** Smoothing the ratio over twelve months made things worse (it ignores the season). Dropping the ratio (flight growth alone) gave back the simple forecast's accuracy. The pooled model fitted on all months was wrecked by the shutdown years; fitted without them it matched the seasonal formula (1.39 v 1.40 on the holdout), so fitting added nothing. No sixth, company-level input exists free: scheduled seats are a paid product (added to the collector list).
- **By script only** (Eurocontrol's file, so last month's flights): a hair better than the simple forecast (2.41 v 2.64), and worse than it with 2020 to 2023 included. Not worth building.
- **Fraport's holdout** contains a strike month (April 2026, passengers down 11%), which flights caught. There the other simple forecast was the harder one (2.92); the seasonal formula still won 9 of 12 against it.
- **Quarterly read** (the quarter one day before its third month is reported, so two months are already known): seasonal formula 91 of 148 quarters outside 2020 to 2023; clear only for Aena (17/21, 0.23 v 0.41) and Fraport (17/22, 0.37 v 0.92). Little is left to forecast by then.

## Lead and timeline

Seasonal formula, average miss outside 2020 to 2023, by days before the release (`timeline.csv`):

| Operator | 30 days | 21 | 14 | 7 | 1 | Simple |
|---|---|---|---|---|---|---|
| Aena | 1.70 | 1.40 | 1.21 | 1.07 | 1.07 | 2.08 |
| Athens | 2.87 | 2.37 | 2.09 | 2.06 | 1.99 | 3.01 |
| Fraport | 2.43 | 2.00 | 1.73 | 1.63 | 1.63 | 3.08 |
| Vienna | 2.57 | 2.65 | 2.26 | 2.25 | 2.25 | 2.95 |
| Zürich | 2.15 | 2.00 | 1.88 | 1.87 | 1.87 | 2.32 |
| Copenhagen | 4.64 | 2.30 | 2.16 | 2.01 | 2.08 | 2.65 |
| Paris | 2.40 | 2.04 | 1.81 | 1.81 | 1.81 | 2.33 |

The forecast is final the day after the month ends. **Lead by script: none** (the official file comes after the release). **Lead with a collected daily count:** 3 days (Copenhagen) to 15 (Paris). For Aena and Fraport a running count already beats the simple forecast about twelve days into the month (40% of the month counted), which is the owner's "part of the period" case.

## Limits and next steps

- **The backtest's flight counts are official ones published later, not tracker counts.** Whether a count built from adsb.lol tracks matches Eurocontrol's is untested. Its archive starts in March 2023, so a direct backtest would have about 40 months, none before 2023.
- The counts are as last published, not as first published. Recent months may have been revised.
- Thirty releases are dated (27 of them inside the tested months); every other month uses the operator's typical gap. Copenhagen rests on one dated release.
- The challenger was not the named forecaster. Its holdout result is honest (it was declared before the run) but should be re-scored on the next six months before anything is built.
- Next: build the daily collector for the 33 airports and check it against Eurocontrol for a few months; start saving each operator's release and Eurocontrol's file dates (four rows added to `studies/collector_list.csv`).

## What this implies for the related ideas

- **Lufthansa (group flights and passengers, quarterly; not tested).** The timing is the reverse of the airports': Lufthansa reports 34 days after the quarter, and Eurocontrol's file for the third month arrives about day 16, so the whole quarter's hub flights are public by script about 18 days before. Lufthansa reports its own number of flights, so the test is a count against a count, and the Frankfurt check shows the official count is exact. The catches: hub totals include other airlines, the per-airline flight list arrives months late (usable for a backtest from 2022, not for a lead), and passengers again need the seasonal ratio. Worth a test of group flights against hub flights.
- **Fraport and Flughafen Wien (their ideas name movements as well as passengers).** Movements can be forecast almost exactly from a daily count, 12 to 14 days early, but not by script. Passengers behave as above.

## Deviations from the design

- **Reported history is Eurostat for five operators,** not their own releases (press releases and PDFs; effort capped). Their panels end where Eurostat ends: April 2026 (Paris) to September 2026 (Vienna).
- **A challenger was declared before the holdout, outside the naming rule.** The rule needs a challenger to beat the plain formula on both views. In 2020 to 2023 growth ran to thousands of percent, and that view alone blocked the seasonal formula although its miss outside those years was 25% to 64% smaller than the plain one's at all seven operators.
- The holdout is each operator's own last 12 months, so the windows differ.
- Athens' 2025 and 2026 months were switched to its own table after the first pre-holdout run, when the Eurostat gap was found.
- "Recent trend in the ratio" was fixed as the average of the last three reported months before any results.
- No tree models (ridge only, as the design asked). Flights for Aena cover 26 of its Spanish airports.
- While probing, the 98 MB Excel version of the Eurocontrol file was fetched once and discarded.

Scripts: `get_data.py`, `operators.py`, `make_hand_csvs.py`, `build_panel.py`, `features.py`, `analyse.py` (`--no-holdout` hides the last 12 months), `append_collector.py`, shared `studies/deep_helpers.py` and the PDF reader in `studies/f_korea_exporters/pdftext.py`. Outputs: `panel.csv`, `flights_daily.csv`, `features.csv`, `summary.csv`, `verdicts.csv`, `timing.csv`, `sees_company.csv`, `timeline.csv`, `quarterly.csv`, `forecasts.csv`, `scope_changes.csv`, `airports_map.csv`, `eurostat_check.csv`, `release_dates.csv`, `eurocontrol_release_dates.csv`, `own_figures_check.csv`, `own_ytd_check.csv`, `analyse_output.txt`. Sources outside the source list: Eurostat (`avia_paoa`), the operators' own sites, the GitHub commit log of Eurocontrol's portal (publication dates).

## Note added 23 November 2026, from the airlines test

Eurocontrol also publishes a daily airport file (`https://www.eurocontrol.int/Economics/Download/Airports.xlsx`: departures plus arrivals per day at 59 airports, current year only, written the next morning). It matched the monthly airport file on all 7,560 airport-days compared and lists Athens, Copenhagen, Zurich, Vienna, Frankfurt, Paris, Madrid, Barcelona, Palma and Malaga. So the finding above, "by script today there is no lead", may no longer hold for those operators. It has not been re-tested, and weekend updates of the file are unverified. The file is on the collector list.

