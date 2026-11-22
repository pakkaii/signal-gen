# Rio Tinto, deep test: do ship counts at its two ports forecast the iron ore shipments it reports?

Rio Tinto mines iron ore in the Pilbara (north-west Australia) and loads all of it onto ships at two ports it runs itself, Dampier and Cape Lambert (the port's official name is Port Walcott). About 16 days after each quarter it reports how many tonnes it shipped. IMF PortWatch, a free IMF service built on ship-tracking radio signals, estimates for every port and day how many ships called and how many tonnes they carried away. This test asks whether those estimates give Rio's figure before Rio does.

## Verdict

**build with caution: the forecast is accurate (it misses by about 1.2 million tonnes on a figure of about 82, against 3.2 for the simple forecast) and has a real but short lead of 5 to 10 days; it falls short of "worth building" only on the count of quarters won outside 2020 to 2023 (6 of 11).**

Named before the holdout (the last eight quarters, hidden until one final run): PortWatch tonnes times the four-quarter average ratio. Nothing is fitted.

| | Quarters won / tested | Average miss v the simple forecast's (points of growth) | The same in million tonnes |
|---|---|---|---|
| All tested (Q1 2020 to Q3 2026) | 20 / 27 | 1.24 v 4.13 | 1.03 v 3.23 |
| Outside 2020 to 2023 (all from 2024 on) | 6 / 11 | 1.43 v 3.26 | 1.18 v 2.63 |
| Holdout (Q4 2024 to Q3 2026) | 5 / 8 | 1.48 v 3.52 | 1.22 v 2.82 |

Right side of the simple forecast 89% of the time; all 9 big-move quarters won. The plain solo version (last quarter's ratio) happens to clear every bar (24 of 30; outside 2020 to 2023 10 of 14; holdout 6 of 8, 1.37 v 3.52), but it was not the one named, so it does not decide the verdict. The lost quarters are those where shipments barely changed from a year earlier, so "same as a year ago" was right by default (Q2 and Q3 2025: growth of -0.5% and -0.2%).

**Versions tried:** 4 formulas and 1 fitted model, each at 4 points on the timeline, against 3 simple forecasts. One run before the holdout; the holdout was scored once.

## Terms

- **Shipments (100% basis):** all tonnes loaded onto ships from the Pilbara system, including the roughly 15% that belongs to Rio's joint-venture partners. Rio's own share was 82% to 87% of it (`reported_share.csv`).
- **Dry bulk:** loose cargo such as ore or salt, carried in bulk carriers. **Calls:** ship visits.
- **Growth:** the quarter against the same quarter a year earlier, percent. **Miss:** average absolute error. **Win:** a quarter where the forecast was closer than the simple forecast.
- **Simple forecast:** "same as a year ago" (growth of zero). Before the holdout it was much the hardest (4.2 points, against 7.7 for "same as last quarter" and 7.4 for "same growth as last quarter"), and still was on the holdout (3.5 v 11.1 and 4.9).
- **Ratio:** Rio's reported tonnes divided by PortWatch's tonnes. **No-fit:** a formula with nothing estimated.

## Stage 0: what was confirmed

- **PortWatch.** Dampier is `port276`, Port Walcott `port981`. Daily from 1 January 2019, no gaps, split by ship type. **Lag measured on 22 November 2026:** the newest day was 13 November and the service was last edited on 17 November, so a day is 4 days old when published and up to 11 days old just before the next weekly refresh. The test uses 11 days throughout. Whether past days are revised could not be measured from one download (the source list says they are).
- **What else uses the ports.** Port Walcott: nothing visible. Non-bulk calls were 0 to 18 a year and none in 2022 to 2025. Dampier: about 400 tanker calls a year (gas and condensate), which the dry-bulk filter removes, and salt, which is dry bulk and cannot be separated. Rio's reports show Dampier Salt (68% Rio) producing about 2 million tonnes a quarter across three sites (2018 and 2019 reports); how much leaves through Dampier is not in the documents read. At most that is 2% to 3% of the two ports' tonnes. No other miner's ore was confirmed or ruled out from a company document.
- **Counted event against reported figure.** They coincide. Rio's footnote says shipments include "material shipped from the Pilbara to our portside trading facility in China", so a tonne counts when it leaves, not when it is sold on. From Q1 2026 the same line is headed "sales" with the same footnote and continues the series.
- **Rio's history.** Read by script from the quarterly production reports filed with the US regulator (SEC form 6-K): 42 quarters, Q2 2016 to Q3 2026, with the filing date as release date. **Quartr was not needed.** The July 2020 filing is images only, so Q2 2020 (86.7) is the printed nine-month total less the first and third quarters. 2015 and early 2016 reports print only a global figure in the headline table and were left out; the test needs 2018 onward.
- **Guidance (not a bar):** Rio guides annual shipments only, 323 to 338 million tonnes for 2025 and for 2026.

## First check: does PortWatch see Rio's shipments?

| Signal (31 quarters) | Ratio, median (first four → last four) | Ratio movement: v last quarter / v a year ago / v its four-quarter average | Correlation of growth | Of changes in growth |
|---|---|---|---|---|
| Tonnes, both ports | 1.05 (1.05 → 1.07) | 1.3% / 1.2% / 1.1% | 0.94 | 0.96 |
| Calls, both ports | 0.169 million tonnes a call (0.168 → 0.174) | 1.5% / 1.1% / 0.9% | 0.93 | 0.96 |
| Tonnes, Dampier alone | 2.36 | 4.1% / 3.1% / 3.3% | 0.68 | 0.77 |
| Tonnes, Port Walcott alone | 1.88 | 2.0% / 2.4% / 1.5% | 0.84 | 0.91 |

Yes, and closely. The ratio moves about 1.2% a quarter, while shipments typically differ from a year earlier by 3.5% and from the previous quarter by 5.8%. So the stop rule ("the ratio moves more than the figure") was not triggered. PortWatch reads about 5% low: it estimates cargo from each ship's size and how deep it sits, and it is the steadiness of that gap that matters. Each port alone is much worse, because Rio moves trains between the two.

**One warning sign:** the ratio for the newest quarter (Q3 2026) is 1.106, the highest of all 31 (the next highest is 1.08, and the range before 2026 was 1.02 to 1.08). Either PortWatch undercounts recent months until it revises them, or something changed at the ports. If it is the first, a live forecast would run low.

## Results

Each cell: wins against "same as a year ago" / quarters, average miss in points of growth.

| Forecaster | Before holdout | Holdout | All | Outside 2020-23 (= 2024 on, for all but solo) |
|---|---|---|---|---|
| Solo: tonnes × last quarter's ratio | 18/22, 1.48 | 6/8, 1.37 | 24/30, 1.45 | 10/14, 1.47 |
| **Tonnes × four-quarter ratio *(named)*** | 15/19, 1.15 | 5/8, 1.48 | 20/27, 1.24 | 6/11, 1.43 |
| Tonnes × year-ago ratio | 14/19, 1.48 | 4/8, 1.99 | 18/27, 1.63 | 5/11, 1.90 |
| Calls × four-quarter cargo per call | 17/19, 1.04 | 6/8, 2.35 | 23/27, 1.43 | 7/11, 2.22 |
| Ridge on growth of tonnes and calls (information) | 5/7, 1.13 | 5/8, 2.36 | 10/15, 1.79 | 7/11, 1.98 |
| Simple: same as a year ago | 4.22 | 3.52 | 4.03 | 3.23 |
| Simple: same as last quarter | 7.70 | 11.10 | 8.61 | 9.06 |

- **The plain solo signal carries the result.** Smoothing the ratio helped before the holdout (1.15 v 1.48) and not on it (1.48 v 1.37); it was closer than solo in 16 of 27 quarters. Treat the two as equal.
- **The year-ago ratio is the worst of the three,** although the ratio looked slightly seasonal before the holdout. It is also the same sum as "growth of the signal applied to last year's figure", so the design's forecasters (3) and (5) are one.
- **Ship counts flipped:** best before the holdout (1.04), worst on it (2.35). Under the protocol a record that flips is not counted. Cargo per call rose from 0.168 to 0.174 million tonnes (bigger ships), which a count cannot see.
- **Ridge** (a fitted linear model that shrinks weak inputs) added nothing.
- **By era, named forecaster:** 2020 to 2023, 14/16 (1.12 v 4.73); 2024 on, 6/11 (1.43 v 3.26). Recent years are calmer, so the simple forecast is harder to beat.
- **Weather check** (Open-Meteo's archive of daily wind gusts at both ports, a different category of data): days with gusts of 75 km/h or more mark the cyclone quarters (6 days in Q1 2019, 2 in Q1 2020, 3 in Q1 2025, 6 in Q1 2026), but PortWatch already shows those as days with no bulk carrier (10, 6, 7 and 6). Storm days have no relation to the forecast's miss (correlation 0.0). Nothing to add.

## Lead and timeline

Named forecaster, average miss v the simple forecast's (all tested; holdout):

| Days before release | Share of the quarter public | All 27 | Holdout |
|---|---|---|---|
| 30 | 74% | 3.31 v 4.13 (16/27) | 4.55 v 3.52 (3/8) |
| 14 | 91% | 1.54 v 4.13 (18/27) | 2.01 v 3.52 (4/8) |
| 7 | 98% | 1.30 v 4.13 (20/27) | 1.59 v 3.52 (5/8) |
| 1 | 100% | 1.24 v 4.13 (20/27) | 1.48 v 3.52 (5/8) |

Rio reported 14 to 21 days after quarter end (median 16). The forecast is as good as it gets about 7 days before the release. **Lead by script: 5 days at worst (the full quarter public, with the 11-day lag), about 10 days if the weekly Tuesday refresh seen today is regular. By hand: the same.** Thirty days out, with the last three weeks of the quarter missing, it is no better than the simple forecast.

## Fortescue (not tested)

Fortescue loads at its own berths inside Port Hedland, which it shares with BHP, Roy Hill and others. PortWatch gives only the port total (482 to 546 million tonnes a year, against Fortescue's roughly 190, at 46.8 in its latest quarter). A berth-level count needs a live ship-position feed with no history, so there are no quarters to test; it is on the collector list. The Rio result is encouraging for it, since PortWatch-style tonnes tracked a single shipper to about 1.2%. The cruder test (port total times Fortescue's share) and the check of Port Hedland against BHP plus Fortescue were not run: their reported histories were not collected.

## Limits and next steps

- **Today's revised data, not what was public at the time.** This is the main caveat, and the Q3 2026 ratio suggests it matters. Save PortWatch weekly (added to `studies/collector_list.csv`) and re-score after four quarters.
- Only 11 quarters fall outside 2020 to 2023, one short of 12.
- The lag was measured once. The 6-K filing date stands in for the release date (it matched 14 October 2026).
- A 5 to 10 day lead on a 1.2 million tonne miss is useful only if the market's expectation is further off than that; analyst estimates were not checked.
- Unverified: whether the Pilbara Ports authority publishes monthly tonnes for these ports sooner.

## Deviations from the design

- Reported history starts in Q2 2016, not 2015. Peers (BHP, Fortescue) not collected.
- The publication lag is a fixed 11 days (worst case), not a per-date vintage.
- Forecasters (3) and (5) turned out identical; four no-fit versions were scored, not five.
- Sources outside the source list: SEC EDGAR (Rio's filings), Open-Meteo archive (weather).

Scripts: `get_data.py`, `make_reported.py`, `analyse.py` (`--no-holdout` hides the last eight quarters), `append_collector.py`, shared `studies/deep_helpers.py`. Outputs: `reported.csv`, `reported_share.csv`, `features.csv`, `sees_company.csv`, `deep_summary.csv`, `timing.csv`, `forecasts.csv`, `weather_check.csv`, `analyse_output.txt`, `analyse_output_no_holdout.txt`.

## Independent review, 22 November 2026

Three reviewers were asked to break this result. All three ended at **build with caution**, with medium confidence, and found no use of future data. What they added:

- **The plain version does not "clear every bar" on a like-for-like basis.** Its 24 of 30 includes three 2019 quarters the named version cannot be scored on. On the same 27 quarters it won 22, and 8 of 11 from 2024 on, which is one quarter short of the 12 the rule needs. The two versions are equivalent; both are caution.
- **Since 2024 the gain comes from four big-move quarters** (won 4 of 4, miss 1.2 against 7.0 points). On the other seven it won 2 and was worse than "same as a year ago" (1.56 against 1.11).
- **The forecast has run low on the last eight quarters** (average 1.2 million tonnes low, almost all bias), and the newest quarter, Q3 2026, is its largest miss (82.1 forecast against 85.7 reported). Ship calls at Dampier fell 12% on a year earlier in the ship data while Rio's figure rose, which points to missed ships, not late revision.
- **Real-time accuracy is unproven.** Only today's revised ship data exists. If first-published values ran 2% low for a few months, the last-eight result would drop to 4 of 8.
- **A possible definition break:** from Q1 2026 Rio labels the line "sales", not "shipments". The footnotes read the same, but it is not proven continuous.
- **The lead is 3 to 10 days,** not 5 to 10.
- Against a harder simple forecast (the average of the same quarter one and two years earlier) it won 16 of 27, though its miss was still under half.
