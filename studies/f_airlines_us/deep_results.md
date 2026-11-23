# US airlines, deep test: does the government's flight-by-flight file forecast the number of flights an airline reports?

Tested 23 November 2026, in two sittings (the first was cut off by a server error during the downloads; the second finished them, checked the scripts, froze the choices and scored the holdout). Required company: Southwest Airlines ("trips flown", ideas row 53). Pooled evidence: American (mainline departures), SkyWest, JetBlue, Frontier and Alaska Air Group (departures).

## Verdicts

**Family verdict: build with caution, for Southwest only, and expect a small prize.** Three findings:

1. **A whole-quarter count is almost exact; the part a script can get in time is much weaker.** The Bureau of Transportation Statistics (BTS) file lists every scheduled domestic flight. Counted over the whole quarter it gives Southwest's trips growth to within 0.14 points. But the file comes out once a month, 30 to 104 days late, so before Southwest reports only the first month (13 quarters of 31), the first two (16) or nothing (2) is public. Since 2024 it is usually one month.
2. **From that part, Southwest clears every bar, by the thinnest margin.** One flipped quarter fails the 70% bar; one win was by 0.08 points; the bar is met only with files that appeared a day or two before the release; and it has lost the last three quarters to "same as a year ago", because Southwest's flying has stopped changing.
3. **No free daily count by airline exists with history.** The only keyless one is the adsb.lol tracker archive (public next day, about 3.3 GB a day, not downloaded). The backtest of a "collected daily count" uses the BTS count as a stand-in, so it shows what a perfect collector would be worth, not what a tracker count delivers.

Each line: quarters won / scored and average miss against the hardest simple forecast's, outside 2020 to 2023; then the holdout (Q4 2024 to Q3 2026, hidden until one final run). "Script" is the named forecaster (first months of the quarter, as public the day before the release). "Collector" is the whole quarter's count, for information.

- **build with caution: Southwest Airlines (trips flown).** Script: 11/15, 0.94 v 2.18 points; before the holdout 6/7; holdout 7/8, 1.05 v 2.08. All periods 25/31. Collector: 12/15, 0.14 v 2.18; holdout 8/8. The rule book reads "worth building" on the counts; it is held at caution because the pass hangs on one quarter (see Limits). Lead by script: a median 9 days (1 to 48) from the newest usable file to the release; none in 2 of 31 quarters. With a daily collector: 24 days (20 to 29).
- **skip: American Airlines (mainline departures), by script.** 10/15, 1.66 v 2.07, but it lost the holdout: 3/8, 2.22 v 1.74. Collector: 11/15, 0.69 v 2.07; holdout 7/8, 0.58 v 1.74.
- **promising but too few quarters to trust: SkyWest (departures).** 11 usable quarters outside 2020 to 2023 (12 needed; its 2019 quarters are distorted by the sale of ExpressJet). Script: 5/11, 2.36 v 3.10; holdout 3/8, 2.16 v 3.42: a smaller miss but under half the quarters won. Collector: 10/11, 0.46 v 3.10.
- **promising but too few quarters to trust: Frontier (departures).** 11 quarters. Script: 7/11, 3.87 v 5.63; holdout 5/8, 3.13 v 4.28. Collector: 9/11, 1.91 v 5.63.
- **skip: JetBlue (departures).** Script: 2/11, 3.30 v 2.24. The file sees only about three quarters of JetBlue's flights (the rest are international) and that share drifts. Its 2019 quarters are left out: JetBlue then published its own departures every month.
- **not testable: Alaska Air Group (departures).** Departures are only printed since Q4 2022; the Alaska code in the file is 53% to 63% of the group figure (regional partners fly under other codes), and five quarters are distorted by the Hawaiian takeover. Six usable quarters: 1 won.
- **not testable: Delta, United, Hawaiian** (no flights figure in their releases; the file has no seats to build capacity), **Sun Country** (not in the file), **Spirit** (no results since November 2024), **Allegiant** (not read: request cap; its figure now includes Sun Country).

By chance alone about 0.4 of 6 named forecasters would win 11 of 15; one did. **Versions tried:** 12 no-fit formulas, 2 pooled models and 1 guidance yardstick on 6 companies, at 5 points on the timeline. The pre-holdout run was made four times (once on part of the data as a smoke test, then three times on all of it, the frozen choices identical each time). The holdout run was made twice: the second changed only the width of the live-forecast range, and the score files are byte-for-byte identical.

## Terms

- **Trips flown / departures:** the number of flights the airline operated. **Capacity / seat miles:** seats times miles flown; what airlines guide.
- **Count:** flights in the BTS file for that airline's code, minus cancelled ones. Domestic scheduled flights only.
- **Growth:** the quarter against the same quarter a year earlier, percent. **Miss:** average absolute error in points of growth. **Win:** a quarter where the forecast was closer than the simple forecast.
- **Simple forecasts:** same as last quarter; same growth as last quarter; same as a year ago; average of the last four quarters; average of the same quarter in the last two years. The hardest on each set of quarters is the one to beat. Before the holdout it was "same as a year ago" for Southwest and "same growth as last quarter" for American.
- **No-fit:** a formula with nothing estimated. **Holdout:** the last eight quarters, scored once after every choice was frozen (`frozen_choices.json`).

## Stage 0: timing

The BTS file is posted once a month, whole months only. Publication dates are the folder's date stamps (92 usable, January 2019 on; details and limits in `source_notes.md`): median 57 days after month end; 72 to 75 in 2024 and 2025; 52 in 2026.

| Company | Reports, days after quarter end | Months of the quarter public first: none / one / two (all 31 quarters) | Since 2024 (11 quarters) | Newest file to release, days (median) | Lead with a daily collector |
|---|---|---|---|---|---|
| Southwest | 21 to 30, median 25 | 2 / 13 / 16 | 2 / 7 / 2 | 9 (14 since 2024) | 24 |
| American | 19 to 30, median 23 | 2 / 17 / 12 | 2 / 7 / 2 | 13 | 22 |
| SkyWest | 23 to 37, median 29 | 2 / 12 / 17 | 2 / 6 / 3 | 14 | 28 |
| JetBlue | 22 to 37, median 27 | 2 / 15 / 14 | 2 / 7 / 2 | 13 | 26 |
| Frontier (20 quarters) | 26 to 42, median 32.5 | 1 / 8 / 11 | 1 / 6 / 4 | 8 | 31.5 |
| Alaska (16 quarters) | 17 to 31, median 22 | 3 / 11 / 2 | 3 / 6 / 2 | 14 | 21 |

The whole quarter is never public first. No company is "no lead" under the owner's rule (a third of the quarter is usually public), but both quarters with nothing public were first quarters (2025 and 2026), when the January file came 90 to 97 days late. Full table: `timing.csv`.

**What the companies give away themselves.** Until January 2019 Southwest filed a traffic report 5 to 10 days after each quarter that printed trips flown itself; it stopped, and none since. JetBlue printed monthly departures until early 2020. All of these airlines guide next quarter's capacity (seat miles, not flights), and schedules are on sale months ahead, so most of a quarter's flying is known in advance. What is left to forecast is small: Southwest's trips moved an average 2.2 points from the year before outside 2020 to 2023, and under 0.5 points in each of the last three quarters.

## First check: does the count see the company?

Reported flights divided by counted flights, outside 2020 to 2023 (`sees_summary.csv`, `sees_company.csv`):

| Company | Ratio, lowest to highest | Moves between the four seasons | Moves year on year (points) | Reported growth, typical size (points) | Correlation of growth |
|---|---|---|---|---|---|
| Southwest | 1.023 to 1.032 | 0.5% | **0.14** | 2.2 | 1.00 |
| American mainline | 1.179 to 1.249 | 2.7% | 0.69 | 2.4 | 0.96 |
| SkyWest | 1.037 to 1.052 | 0.6% | 0.46 | 9.1 | 1.00 |
| Frontier | 1.038 to 1.080 | 2.6% | 1.91 | 11.0 | 1.00 |
| JetBlue | 1.331 to 1.415 | 3.3% | 2.43 | 5.1 | 0.97 |
| Alaska group | 1.600 to 1.881 | 9.7% | 5.10 | 2.4 | 0.16 |

- **Southwest passes clearly:** its own trips run 2.3% to 3.2% above the count (its international flights) and that gap moves 0.14 points a year against growth of 2.2. Its own monthly figures for four months of 2018 sit 2.5% to 3.3% above the count (`luv_monthly_check_2018.csv`).
- **American, SkyWest and Frontier pass.** American reports in thousands, which alone adds up to 0.3 points of rounding.
- **JetBlue is marginal and Alaska fails** (dropped, as the protocol requires).
- **Against passengers and seats (Southwest):** passengers per counted flight ranged from 91 to 104, and passenger growth differs from flight growth by 2.2 points a quarter; seat-mile growth by 3.1. A flight count does not forecast passengers or capacity closely: planes are getting bigger and flights longer.
- **Inside the quarter** Southwest's flying is even, but early days are a poor sample: the first 10 days of the quarter lose to the simple forecast (2.48 v 2.18), the first 20 win under half the quarters (7/15, 1.56), the first month wins 8/15 (1.14), the first two months 12/15 (0.43).

## Forecasters (written down before any scoring)

- **By script:** *A_part* (named, default for a count of the same thing): flights a year ago × growth of the public months on the same months a year ago; with no month public, growth of the latest three public months. Also: the same × the recent trend in the ratio (the form that won at the airports); count × last quarter's ratio; count × the four-quarter average ratio; latest three public months always.
- **With a collected daily count:** whole quarter × the year-ago ratio (*C_full*, default), × ratio trend, × last quarter's ratio; first month; first two months; first 10 and 20 days; quarter to date for the timeline.
- **Fitted, information only:** one ridge model across the companies, with and without the flight data.
- A challenger could replace a default only with 12 pre-holdout quarters outside 2020 to 2023; there were at most 7, so the defaults were named for all six.

## Results

Wins / quarters and average miss v the hardest simple forecast on the same quarters (`summary.csv`, `analyse_output.txt`).

**Southwest**

| Forecaster | All | Outside 2020-23 | Before holdout, outside 2020-23 | 2024 on | Holdout |
|---|---|---|---|---|---|
| **A_part (named, script)** | 25/31, 3.12 v 9.28 | 11/15, 0.94 v 2.18 | 6/7, 0.82 v 1.85 | 8/11, 1.22 v 2.75 | 7/8, 1.05 v 2.08 |
| A_part × ratio trend | 23/29, 3.23 v 9.49 | 8/13, 1.13 v 2.38 | 5/5, 1.23 v 2.16 | 8/11, 1.25 | 7/8, 1.07 |
| Count × last quarter's ratio | 24/31, 3.13 | 8/15, 1.12 | 4/7, 1.07 | 7/11, 1.39 | 6/8, 1.16 |
| Latest three public months | 23/30, 5.35 v 9.38 | 7/14, 1.90 v 2.34 | 3/6, 2.55 v 1.98 | 5/11, 2.29 | 5/8, 1.41 |
| **C_full (collector, stand-in)** | 30/31, 0.44 | 12/15, 0.14 | 6/7, 0.17 | 9/11, 0.10 | 8/8, 0.12 |
| Collector, first two months | 26/31, 2.86 | 12/15, 0.43 | 6/7, 0.46 | 9/11, 0.51 | 8/8, 0.40 |
| Pooled ridge with flights / without | 13/19, 3.07 / 6/19, 7.78 (v 5.23) | 8/11, 1.40 / 0/11, 8.31 (v 2.75) | | | 6/8, 1.25 / 0/8, 7.96 |
| Capacity guidance as a trips forecast | | 4/15, 2.87 v 2.18 | 2/7, 3.27 | 2/11, 3.25 | 5/8, 2.52 |

- Hardest simple forecast: "same as a year ago" on every view except the holdout, where it is the two-year average (2.08). Against "same as a year ago" on the holdout the named forecaster won 5/8 (1.05 v 2.47).
- By months public: two months 5/6, 0.38 points; one month 7/7, 0.95; none 1/2, 2.60.
- Sign of the last eleven misses: -++----+++- (no one-sided drift). Right side of the simple forecast 80% of the time; won all 5 biggest-move quarters. It called the right side of the capacity guidance 13/15, but that says little: trips have run about 3 points below guided seat-mile growth throughout.
- The four losses: Q3 2019 and Q1, Q2, Q3 2026. In the last three, trips changed by -0.5, -0.1 and +0.1%, and "same as a year ago" was nearly exact.

**The others** (named script forecaster; collector in brackets)

| Company | All | Outside 2020-23 | Before holdout | Holdout | Last 11 misses |
|---|---|---|---|---|---|
| American | 23/31, 4.86 v 9.61 (25/31, 3.26) | 10/15, 1.66 v 2.07 (11/15, 0.69) | 5/7, 1.01 v 1.74 | 3/8, 2.22 v 1.74 (7/8, 0.58) | -+-++++-+++ : eight of eleven too high |
| SkyWest | 18/27, 4.23 v 10.55 (26/27, 0.86) | 5/11, 2.36 v 3.10 (10/11, 0.46) | 2/3, 2.89 v 2.25 | 3/8, 2.16 v 3.42 (8/8, 0.53) | +-+---+++++ |
| Frontier | 10/16, 3.57 v 5.48 (13/16, 1.72) | 7/11, 3.87 v 5.63 (9/11, 1.91) | 2/3, 5.86 v 9.10 | 5/8, 3.13 v 4.28 (7/8, 1.66) | --+-++-+--+ |
| JetBlue | 11/27, 9.89 v 14.75 (13/27, 7.47) | 2/11, 3.30 v 2.24 (6/11, 2.43) | 0/3, 5.74 v 3.10 | 2/8, 2.38 v 1.91 (5/8, 1.50) | -----+--+-+ |
| Alaska | 2/7, 8.36 v 3.23 | 1/6, 8.95 v 2.37 | 0/2 | 1/4, 2.67 v 1.56 | |
| **All six pooled** | 92/139, 5.35 v 10.20 (113/139, 2.89) | 40/69, 2.86 v 3.78 (53/69, 1.39) | 16/25, 3.97 v 3.89 | 24/44, 2.23 v 3.72 (34/44, 1.13) | |

American's holdout shows the weakness of one month: in Q4 2024 and Q1 2025 the part-period forecast was 4 and 7 points off, while the whole-quarter count was within 0.8.

## What added nothing

- **The seasonal "ratio trend" form** that won at the airports: no better than the plain year-ago form anywhere (Southwest 1.13 v 0.94). The ratio here barely moves, so there is no trend to add.
- **Last quarter's ratio and the four-quarter average ratio:** the same or worse.
- **The first 10 or 20 days of a quarter.**
- **Fitting:** the pooled model with flights was no better than the no-fit formula (Southwest holdout 1.25 v 1.05 on the same eight quarters); without flights it was far worse (7.96), so all the value is in the count.
- **Capacity guidance as a yardstick for trips:** worse than "same as a year ago".
- **TSA screenings, FAA counts:** national or by class of user only; not usable (and both sites refuse scripts).

## Lead and timeline (Southwest, outside 2020 to 2023; `timeline.csv`)

| Days before the release | 60 | 30 | 14 | 3 | 1 | Simple |
|---|---|---|---|---|---|---|
| By script (A_part): miss, wins | 3.30, 3/14 | 2.83, 5/14 | 1.23, 8/15 | 1.01, 10/15 | 0.94, 11/15 | 2.18 |
| Collected daily count, quarter to date | 0.60, 10/15 | 0.33, 11/15 | 0.29, 12/15 | 0.29 | 0.29 | 2.18 |

- **By script** the forecast beats the simple one only from about two weeks before the release, and reaches 70% of quarters only the day before, because several files were posted one or two days before Southwest reported.
- **With a daily count** the forecast would already be good 60 days before the release (about 54 days into the quarter) and final at quarter end, 20 to 29 days before the release.

## Live forecast (a forecast, not a result)

**Southwest, fourth quarter of 2026 (due late January 2027): 352,500 to 366,800 trips flown, that is -1.8% to +2.2% on the 359,032 of a year earlier; centre about 359,600.** No month of the quarter is public yet, so this rests on July to September 2026 (growth +0.3%), and the range uses the 1.9-point miss of that weaker form. The October file should be posted around mid to late December; the forecast should be redone then (`live_forecast.csv`). The simple forecasts say 357,400 to 359,500.

## Limits

- **The pass hangs on one quarter.** 11 of 15 is exactly the 70% bar; Q4 2025 was won by 0.08 points (1.48 v 1.56). Measured three days before the release it is 10/15. And the last three quarters were lost.
- **Only 15 quarters outside 2020 to 2023,** 7 of them before the holdout. Files before 2018 were not downloaded and their publication dates are not recoverable.
- **Counts are as last published;** BTS may have revised months after first posting them. Publication dates are "no later than" stamps.
- **The collector result is a stand-in.** Whether flights counted from adsb.lol tracks match BTS or Southwest's own count is untested; that archive starts in March 2023.
- **The figure itself matters little.** Trips flown is an operating statistic, not revenue; the idea's other half (revenue per seat mile) was not tested here.
- American is mainline only; its regional flights and Alaska's would need the marketing-carrier file (same folder, same dates, not downloaded).

## Deviations from the design

- The test starts in Q1 2019, not 2015 (download guide of about 3 GB; unusable date stamps before 2019).
- www.sec.gov took 449 requests against a guide of about 400 (11 refused: see `source_notes.md`). Frontier read from February 2022; Allegiant and Spirit not read.
- Left out before any scoring (`scope_changes.csv`): SkyWest 2019 (ExpressJet), JetBlue 2019 (own monthly figures), Alaska Q3 2024 to Q3 2025 (Hawaiian).
- Guidance was typed for Southwest only, and its 2025-26 rows were typed after the freeze.
- No tree models; guidance is not an input to any model.
- Earlier figures missing from the releases read (2017, and Frontier and Alaska's first year) are comparatives printed a year later, used only as lagged inputs from the later date.

## Unverified

- T-100's publication lag month by month, and whether its form can be scripted (not submitted).
- The size of BTS revisions; whether any date stamp reflects a re-posting.
- That JetBlue's other 2019 traffic reports and Southwest's other 2018 reports printed the figure (one of each series was read, plus all four Southwest 2018 quarter-end reports).
- FAA's by-airline tables being behind a log-in; adsb.lol's start date.
- Whether Allegiant still publishes monthly traffic.

Scripts: `get_data.py`, `relparse.py`, `build_panel.py`, `make_guidance.py`, `analyse.py` (`--no-holdout` drops the holdout rows on loading), shared `studies/deep_helpers.py`. Outputs: `reported.csv`, `reported_other.csv`, `release_checks.csv`, `releases_read.csv`, `sec_8k_list.csv`, `ontime_release_dates.csv`, `ontime_monthly.csv`, `flights_daily.csv`, `features.csv`, `timing.csv`, `sees_company.csv`, `sees_summary.csv`, `luv_monthly_check_2018.csv`, `guidance.csv`, `scope_changes.csv`, `frozen_choices.json`, `summary.csv`, `verdicts.csv`, `timeline.csv`, `forecasts.csv`, `live_forecast.csv`, `analyse_output.txt`, and the `_no_holdout` versions. Sources outside the source list: BTS TranStats on-time files, SEC EDGAR.

## Independent review, 23 November 2026

Three reviewers tried to break this result. All figures match the company releases on disk (Southwest 35, American 35, SkyWest 35, JetBlue 35, Frontier 20, Alaska 16), five raw monthly files were recounted, and both runs regenerate byte for byte. No verdict changed. What they added:

- **Southwest's holdout headline is overstated.** "7 of 8, 1.05 against 2.08" is against the two-year average. Against the simple forecast fixed before the holdout (same as a year ago) it is 5 of 8, 1.05 against 2.47, with nothing to spare, and against "same growth as last quarter" 4 of 8. The quarter won by 0.08 points (Q4 2025) decides both the 70% bar and the holdout bar. The script's own "worth building" line in `verdicts.csv` should be read as caution.
- **The pass depends on quarters with two months public,** which was the pattern in 2019 (files 35 to 56 days after month end), not today's (43 to 103 days; one month in seven of the last eleven quarters, none in two). With the first month only it is 8 of 15 outside 2020 to 2023 and 3 of 7 before the holdout. With a lead of three days or more it is 10 of 15.
- **The pooled result has no edge against each company's own hardest simple forecast:** 36 of 69 (2.86 against 2.88) outside 2020 to 2023 and 21 of 44 on the holdout, not the 40 of 69 and 24 of 44 quoted, which use one simple forecast for the whole pool.
- **Lagged figures were not date-checked** for Frontier's first four quarters and Alaska's 2023 quarters (comparatives printed up to a year later). All are inside 2020 to 2023 or already not testable, so no verdict moves.
- **The year-ago counts behind the four 2019 quarters come from 2018 files rewritten in April 2023,** not what was public in 2019. The size of the revision is unverified.
- **American's skip is at the harsh end:** against "same growth as last quarter" its holdout is 5 of 8 and three days before the release it is 11 of 15, but it loses the holdout on average miss against two simple forecasts, so skip stands.
- **The analysis script was edited after the freeze and the holdout run twice;** the outputs are identical by checksum according to the tester, but the first output is not on disk.
