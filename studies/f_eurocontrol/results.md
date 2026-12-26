# Eurocontrol's daily flight files, investigated again (16 December 2026)

**Later note (26 December 2026): the passes for Ryanair guests and Wizz Air seats stand on the signal.** For Ryanair, guests a year ago x growth in flights does as well as our formula. See the rechecks of [Ryanair](../recheck_passes/findings/ryanair.md) and [Wizz Air](../recheck_passes/findings/wizz_air.md).

**Question.** The November tests marked this source down because the last one to three days of a month can be missing when a company reports. The owner ruled that this is not a reason to discount a source. So: how good are the forecasts when the last days are left out, and is the source itself sound?

**Short answer.** The source is better than November recorded. It is normally updated every morning, weekends and holidays included; it keeps its history back to January 2020 (with 2019 for comparison); and it covers 59 airports as well as about 50 airline groups. With the last three days of each month left out, the forecasts for Ryanair guests and Wizz Air seats still meet every bar. After three independent reviews both are recorded as **worth building**.

**These are forecasts of reported figures, not investment advice.** Eurocontrol's terms ask for credit and do not allow commercial use; check them before using this for more than personal research.

Eurocontrol is the body that coordinates European air traffic. "Flights" are its daily counts. "Miss" is the average distance between forecast and reported figure, in percent. A "simple forecast" uses past reported figures only; each result is compared with the hardest of six. "Left out" means the last days of the period are hidden and estimated from the same weekdays a year earlier times the growth of the last 14 known days.

## The source: what November got wrong

| November said | Checked now |
|---|---|
| History starts October 2023 and the past year is lost each January | Wrong. Finished years are kept as separate files (37 airline groups and 33 airports from 2020, about 50 and 60 from 2023) (`/Economics/Download/<year>/<year>-Aircraft_Operators.xlsx` and `-Airports.xlsx`), 2020 to 2025, linked from Eurocontrol's own pages. |
| Weekend and holiday updates are unverified | Archived copies and their headers show the previous day's flights on a Saturday 1 January, a Sunday 1 January, a 1 May holiday, a Saturday and a Sunday, and Mondays. The file is normally written about 08:25 Brussels time. All 24 dated copies held the previous day once that morning's file was written. Some 2026 files were written later, up to 12:55. One late file was seen directly (16 December 2026, not yet updated about half an hour after the usual time). |
| Daily airport counts exist only in a monthly file, 16 days late, so airports have no lead by script | Wrong. The daily Airports file covers Athens, Frankfurt, Vienna, Zurich, Copenhagen, both Paris airports and four big Spanish airports. It matches the monthly file on every day compared, except one flight at Paris Charles de Gaulle on 31 December 2021. |

Limits: Aegean, Aer Lingus, Eurowings (2022 to 2023) and TUI counts were restated between yearly files. Ryanair and easyJet were not; Wizz Air was on one day, by 0.15%. Copies of the file saved in March and November 2026 match today's counts for Ryanair and Wizz Air on every day. Malaga starts in 2023, so Aena's earlier counts come from the monthly file.

## Results for airlines

Formulas are the ones fixed in November (`frozen_choices.json`). Months or quarters won / scored; miss against the hardest simple forecast.

| Figure | Cut-off | 2024 on | Last 12 months / 8 quarters | All periods, with 2020 to 2023 |
|---|---|---|---|---|
| Ryanair guests, monthly | whole month | 31/35, 0.52 v 2.14 | 10/12, 0.29 v 1.38 | 70/79 |
| | last 3 days left out | 29/35, 0.58 v 2.14 | 10/12, 0.36 v 1.38 | 70/79, 7.3 v 19.4 |
| | 7 days before the release, file 1 day behind | 28/35, 0.69 v 2.14 | 9/12, 0.40 v 1.38 | 70/79 |
| | 7 days before the release, file 3 days behind | 26/35, 0.80 v 2.14 | 9/12, 0.42 v 1.38 | 67/79 |
| Wizz Air seats, monthly | whole month | 31/35, 0.47 v 3.17 | 11/12, 0.39 v 3.44 | 82/82 |
| | last 3 days left out | 30/35, 0.63 v 3.17 | 11/12, 0.56 v 3.44 | 82/82, 1.9 v 38.7 |
| | 7 days before the release, file 1 day behind | 30/35, 0.76 v 3.17 | 11/12, 0.82 v 3.44 | 81/82 |
| | 7 days before the release, file 3 days behind | 29/35, 0.87 v 3.17 | 10/12, 0.95 v 3.44 | 80/82 |
| Wizz Air passengers, monthly | last 3 days left out | 26/35, 1.46 v 3.29 | 10/12, 1.53 v 4.42 | 57/82, 13.6 v 43.3 (69.5%, just under the bar) |
| easyJet seats, quarterly | last 3 days left out | 10/11, 0.42 v 2.20 | 8/8, 0.43 v 2.02 | 15/15 |
| | last 30 days left out | 8/11, 0.89 v 2.20 | 6/8, 0.82 v 2.02 | 14/15 |
| easyJet passengers, quarterly | last 3 days left out | 9/11, 0.98 v 2.72 | 6/8, 1.11 v 2.87 | 11/15 |
| Lufthansa group flights, quarterly | last 30 days left out | 5/6, 0.55 v 2.37 | 5/6 | none earlier |

**The lead.** Ryanair reports 1 to 5 days after month end (typically 2) and Wizz Air 1 to 4. The owner's rule is that a gap of one to three days does not count against a source, so the rows above show what is lost at each gap.

**Months no earlier test had scored** (3 days left out). The longer history adds them, with the formula already fixed. Almost all fall in 2020 to 2023, when simple forecasts were easy to beat.

| Figure | All newly scored | 2022 and 2023 only | Outside 2020 to 2023 |
|---|---|---|---|
| Ryanair guests | 39/47 | 19/24, 3.95 v 12.34 | 5/6, 0.52 v 1.38 |
| Wizz Air seats | 46/46 | 24/24, 0.84 v 11.83 | 1/1 |
| Wizz Air passengers | 28/50 | 11/24, 11.38 v 10.43 (lost) | 4/6 |

**Reported since the 23 November forecasts were committed:**

| Figure | Forecast 23 Nov | Reported | Same growth as last period | Same as a year ago |
|---|---|---|---|---|
| Ryanair guests, November | 13.87m; 13.8 to 14.0 | 13.8m, inside the range | 13.94m: we were closer | 13.8m as first released: exactly right, beat us |
| Wizz Air seats, November | 6.73m; 6.7 to 6.9 | 6.88m, inside | 7.08m: we were closer | 5.79m: we were closer |
| Wizz Air passengers, November | 6.10m; 6.0 to 6.2 | 5.77m, below the range | 6.30m: we were closer | 5.25m: we were closer |
| easyJet seats, July to September | 30.82m; 30.6 to 31.1 | 31.22m, above the range | 30.71m: we were closer | 30.40m: we were closer |
| easyJet passengers, July to September | 28.59m; 28.2 to 28.9 | 28.56m, inside | 27.96m: we were closer | 28.08m: we were closer |

Wizz Air's passengers missed by about 5.7% because its planes flew emptier, which a flight count cannot see. One month or quarter each settles nothing either way.

## Results for airports (monthly passengers, last 12 months, and outside 2020 to 2023)

Miss is in percent. The last column is for the whole month unless it says otherwise, and ends at a different month for each operator (Paris April 2026, Copenhagen May, Zurich and Aena June, Vienna September, Athens October, Fraport November). One formula for all: passengers a year ago, times growth in flights, times the recent trend in passengers per flight. The whole month is public 3 to 15 days before each operator reports.

| Operator | Outside 2020 to 2023, whole month | Outside 2020 to 2023, last 3 days left out | Last 12 months, whole month (3 days left out) |
|---|---|---|---|
| Athens | 45/67 (67%), 1.83 v 2.55 | 42/67, 1.93 | 10/12, 1.14 v 2.65 (8/12) |
| Fraport (Frankfurt) | 38/59 (64%), 1.52 v 2.36 | 35/59, 1.61 | 9/12, 1.36 v 3.04 (10/12) |
| Vienna | 41/66 (62%), 2.10 v 2.74 | 38/66, 2.23 | 10/12, 1.25 v 2.54 (9/12) |
| Aena (from four airports) | 42/63 (67%), 1.10 v 1.69 | 43/63, 1.08 | 8/12, 0.83 v 0.97 (8/12) |
| Zurich | 37/63 (59%), 1.77 v 2.14 | 37/63, 1.77 | 8/12, 1.45 v 1.95 (8/12) |
| Copenhagen | 34/62 (55%), 1.98 v 2.21 | 36/62, 1.96 | 10/12, 1.64 v 2.98 (10/12) |
| Paris | 32/61 (52%), 1.75 v 1.89 | 31/61, 1.72 | 4/12, 1.61 v 1.52 (4/12) |

November's obstacle (no daily count by script) is gone, but outside 2020 to 2023 none reaches 70% of months won. From 2024 on alone, Athens (25 of 34) and Zurich (22 of 30) do with the whole month. Most airport release dates are estimates. Only Frankfurt had a month newer than the November test (November 2026: forecast within 0.1%); Eurostat had nothing newer and two Athens files were not found.

## Verdicts, after independent review

- **Ryanair guests: worth building.** At least 70% of months won on every view, a smaller miss than the hardest simple forecast, with the last three days left out and up to 7 days before the release.
- **Wizz Air seats: worth building. Wizz Air passengers: build with caution** (57 of 82 months over all periods, and it lost in 2022 and 2023).
- **easyJet (11 quarters outside 2020 to 2023) and Lufthansa (6): promising but too few quarters to trust.** The rule is 12. easyJet reaches it with the quarter to December 2026.
- **Athens, Fraport, Vienna, Aena, Zurich, Copenhagen: build with caution** (smaller miss, under 70% of months won). Copenhagen is the weakest. **Paris: skip** (worse than the simple forecast from 2024 on).

## What the reviewers found

Three reviewers worked separately: one on future data, one on source figures, one on the verdicts. All three left the verdicts as proposed, with Wizz Air limited to seats.

- **No use of future data.** One reviewer rebuilt the Ryanair, Wizz Air and Athens rows from the raw files with their own script and every row matched. Other ways of filling in the missing days (last 7, 14, 21 or 28 days, or growth in the month so far) all still pass.
- **Ryanair figures corrected to the first announcement:** July 2025 was 20.7 million, not 20.8; September 2020 5.1, not 5.2; April and May 2020 0.04 and 0.07. This cost Ryanair one win from 2024 on. Five release dates were also corrected.
- **Four easyJet quarters were on file but not scored.** January to March 2023 comes from the full-year totals less the other three quarters; its release date is assumed.
- **A rule was added after the first run:** where year-ago flights were under half of 2019's, the forecast uses the last known ratio instead of year-on-year growth, and the missing days are filled from the last week. It affects mainly 2021 and early 2022 and nothing from 2024 on. Without it, over all periods: Ryanair 65 of 79, Wizz Air seats 82 of 82, Wizz Air passengers 52 of 82. Both passes hold without it.
- **Company guidance.** On three months, a Wizz Air comment that seats would grow in the "high twenties" percent missed by 1.8% to 2.6% (read as 28%), the count by 0.0% to 0.6%. In November, easyJet's seat guidance was nearly as good as the count (the count won 5 of 8 quarters).

## Cautions

- The last 12 months and 8 quarters were already scored once in November, so they are not a fresh check.
- **Errors in the counts.** If flight counts were wrong by 0.5% at random, Ryanair would still pass 79% of the time; at 1%, only 22%. Wizz Air seats pass 98% of the time at 1%. The saved copies showed no changes for Ryanair and one day, by 0.15%, for Wizz Air.
- **Rounding.** Ryanair reports to the nearest 0.1 million. Rounding alone averages about 0.15% of a month, so part of its 0.58% miss cannot be removed.
- One bug was found and fixed: a file label read as a number dropped the 2019 comparison days. The first output is kept (`airlines_output_first_run_2019_missing.txt`), and so are the outputs from before the review (`*_before_review.txt`).
- These forecasts show closeness to the reported figure, not an advantage over the market. Flight schedules are public and other people can count flights.

Scripts: `source.py` (tidy the files), `timing.py` (publication times), `get_copies.py`, `get_reported.py`, `ez.py`, `get_airports.py` (downloads), `analyse_airlines.py`, `analyse_airlines2.py` (main airline tables), `extra.py` (newly scored months), `analyse_airports.py`.
