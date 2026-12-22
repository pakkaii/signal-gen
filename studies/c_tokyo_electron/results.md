# Tokyo Electron: quarterly net sales from Japan's chip-equipment exports (22 December 2026)

**Question.** Tokyo Electron (TEL, Tokyo code 8035) makes chip-making machines, mostly in Japan for export. Japan's customs publishes each month's exports of such machines and parts (customs code HS 8486) about four weeks after the month ends. Do the quarter's first two months forecast TEL's quarterly sales, a month or more before TEL reports?

**Verdict: skip. Tokyo Electron's own half-year and full-year forecasts beat the export form in every quarter they cover (0 of 9), and counting them as the protocol requires leaves 4 of 11 wins outside 2020-23.**

These are forecasts of a reported figure, not investment advice.

## The deciding record (`checks2.py` → `checks2_output.txt`, section A)

TEL publishes a sales forecast ("guidance") for its half-year (April-September) and full year (April-March); minus the quarters already reported, it implies the July-September and January-March figures. The protocol rule "score the company's own guidance as one of the simple forecasts wherever it gives a number" (`DEEP_TEST_PROTOCOL.md`, rules added after the airlines test) applies. So in those quarters the bar is the guidance-implied figure; in April-June and October-December it stays the average of the same quarter one and two years ago (S_avg2y).

| Main test (delivery basis) | Export form won | Form's average miss | Bar's miss |
|---|---|---|---|
| **Outside 2020-23 (Jan 2024 to Sep 2026)** | **4 of 11** | **8.98%** | **10.35%** |
| All main quarters (Apr 2022 to Sep 2026) | 6 of 18 | 9.84% | 10.91% |
| Last 8 (Oct 2024 to Sep 2026) | 3 of 8 | 8.88% | 10.98% |
| "Win over both" (guided quarters must beat guidance and S_avg2y), outside 2020-23 | 4 of 11 | 8.98% | 10.03% |
| Form against guidance alone, the 9 guided main quarters | **0 of 9** | 10.23% | 5.42% |
| Unguided quarters outside 2020-23, against S_avg2y | 4 of 5 | 7.98% | 18.12% |

The bar needs at least 70% wins; 4 of 11 (36%) is not even half, so the reading is skip. All 4 wins are unguided quarters (Apr-Jun 2024, Oct-Dec 2024, Apr-Jun 2025, Apr-Jun 2026).

**The rule conflict.** `frozen_choices.json` said guidance is not a simple forecast for the verdict, citing the brief as revised on 21 November 2026. The protocol rule above predates this freeze and is binding: a frozen choice cannot relax a protocol rule, and this study's own `scout_note.md` said guidance must be scored. The protocol rule overrides the frozen choice.

**Side view only: the frozen exemption.** Against S_avg2y alone the record is 8 of 11 (miss 8.98% v 16.53%) and last 8 7 of 8 (`score_first_run.txt`). Even read this way, the most it could reach after October-December 2026 is plain "build with caution", never "close to worth building":
- the last 8 sit inside the 11, so the holdout is counted twice; the 3 quarters before it were won only once (1 of 3, miss 9.26% v 8.33%);
- a 12th-quarter win gives 9 of 12 (exactly the 9 needed); a loss gives 8 of 12 (67%). The pass hangs on one quarter (`checks2_output.txt` lines 43-44).

**The only open question** is the unguided quarters (April-June and October-December), where the form won 4 of 5 outside 2020-23. Five quarters are far too few, and testing them alone would need a fresh freeze.

## What was tested (frozen before any figure was collected)

- **Figure:** TEL's consolidated net sales per quarter (million yen), as first published, dated to its results release.
- **Signal (X):** Japan's exports of all HS 8486 codes (machines for making chips, wafers and flat screens, and their parts), all countries, by value, summed over the quarter's first two months.
- **Method (no fitting):** sales = X this quarter × (sales a year ago ÷ X a year ago): last year's sales per yen of exports, applied to this year's exports.
- **Forecast date:** the last day of the quarter (assumed; see Lead).
- **Simple forecasts:** last quarter (S_last); same quarter a year ago; a year ago × last quarter's growth; S_avg2y (fixed as hardest on the 10 main quarters before the last 8).
- **The booking change:** until March 2021 TEL booked a sale when the customer accepted the installed machine ("acceptance"); since April 2021, on delivery, which follows export within days or weeks. The main test uses only quarters where both the quarter and the year-ago quarter are on delivery: April-June 2022 to July-September 2026, 18 quarters, 11 outside 2020-23.

## Data

- **TEL:** 51 quarters (2014-2026) from 50 Quartr results documents, linked in `reported.csv` (`checks2_output.txt` line 52); two separate readings agreed on every figure, date and forecast.
- **Slide spot checks:** the 21 quarters whose notes cite TEL's quarterly summary slide all agree within 0.1 billion yen (`extraction/slide_spot_checks.csv`, with links; `checks2_output.txt` line 48).
- **Exports:** e-Stat file downloads (Government of Japan Standard Terms of Use v2.0), 2013 to October 2026; 33 logged requests. Values read as thousand yen give Japan's 2024 exports as 107.09 trillion yen, matching the published total as remembered (unverified).

## Other results

- **Hardest simple forecast:** on the protocol's both-views average (all quarters and outside 2020-23, before the last 8), S_avg2y still wins narrowly, 12.78% against S_last 13.00%; against the hindsight pick S_last the form wins 6 of 11 (`checks2_output.txt` lines 28, 31-32).
- **Noise test:** moving this year's and last year's exports 1-3% in opposite directions gives 5-6 of 11 with guidance counted and 7-8 of 11 against S_avg2y (lines 35-40). The verdict does not hang on small data errors.
- **Acceptance era (2016Q1-2021Q1, shown only):** 15 of 21 against S_avg2y (miss 11.57% v 20.93%); 2016-2019: 14 of 16. In the 12 guided acceptance-era quarters (2015Q3-2021Q1) the form beat guidance only 4 times.

## Lead

- At least **30 days**, median 39, from the assumed forecast date to TEL's results. If the export file came up to 14 days later, the record is unchanged and the lead still at least 16 days (`checks_output.txt`).
- **The forecast date is assumed.** Two posting observations fit it: October 2026's file was posted 27 November 2026, and the e-Stat calendar listed September 2026 detail for 29 October 2026 (`scout_note.md`).

## Checks (`checks.py` → `checks_output.txt`)

- **Bias:** nearly unbiased by era (+1.8% in 2022-23, −2.4% in 2024-26), but too low in 7 of the last 8.
- **Ratio rise:** TEL's sales per yen of exports rose 15-24% year on year in January-June 2026. A possible cause is sales customs does not count, such as sales in Japan and services (unverified).

## Limits

- **Only 11 quarters count (the protocol asks for 12), and 6 were partly seen.** The scout saw TEL's April-September sales for 2025 and 2026, its April 2025-March 2026 total (which fixes October 2025-March 2026) and January-October 2026 exports, so April-June 2025 to July-September 2026 are partly seen. Without them, outside 2020-23 is 3 of 5 (miss 7.11% v 13.90%), last 8 unseen 2 of 2; with guidance counted, 2 of 5 (lines 20-23).
- **Export values are today's revised figures**, not first prints. Exports miss TEL's sales in Japan, machines made abroad and most services, and include rivals' machines.
- **Guidance revisions between releases** are not collected.
- **Acceptance era:** January-March 2014 is a later reprint with an assumed date; one 2015 forecast is unclear and not used (both unverified).

## Forward test

`forecast_live.py` is kept to save the October-December 2026 forecast (an unguided quarter) once November's exports are posted: one observation toward a possible fresh freeze on unguided quarters. It does not change the verdict.

## Review

Two reviewers found, and this version changed:
- **Guidance (blocking):** the protocol makes guidance a simple forecast; the draft excused it. Verdict moved from "promising but too few quarters to trust" to skip.
- **Other fixes:** 6 partly seen quarters, not 2; hardest simple checked on the both-views average; noise test added; acceptance-era labels start 2016Q1 (S_avg2y needs two years back); slide checks listed with links; both posting observations given; ratio-rise cause marked unverified; forward test kept as one observation.
- **Final check:** quarter count corrected to 51; lead wording clarified.

## Files

`frozen_choices.json`, `scout_note.md`, `extraction/`, `build_reported.py`, `get_data.py`, `score.py` → `score_first_run.txt` (only run), `checks.py`, `checks2.py` (also writes `extraction/slide_spot_checks.csv`), `forecast_live.py`.

Credit: Ministry of Finance, Trade Statistics of Japan, via e-Stat.

A run is scheduled for 5 January 2027; Tokyo Electron should report about 5 February (unconfirmed). The result goes on the [scoreboard](../scoreboard/SCOREBOARD.md) but is not counted in its joint test.
