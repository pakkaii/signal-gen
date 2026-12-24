# Independent review: Dom Development, TVS Motor, Hypoport

The reviewer did not write the tests and scored them with their own code (`review.py`, written from the frozen text without using `score.py` or `trio_score.py`). "Miss" is the average miss in percent of the actual figure. Win counts and misses are for quarters outside 2020-23 unless stated.

## Verdicts

| Company | Verdict | Won | Miss, ours v hardest simple forecast | Last 8 |
|---|---|---|---|---|
| Dom Development | Pass, with caveats | 28 of 31 | 8.04 v 31.04 (same quarter last year) | 6 of 8, 10.00 v 18.35 |
| TVS Motor | Pass | 25 of 31 | 1.71 v 6.43 (last year plus recent growth) | 8 of 8, 1.35 v 4.10 |
| Hypoport | Caution | 19 of 33 | 4.77 v 6.59 (last quarter) | 8 of 8, 2.32 v 7.63 |

## 1. Rescoring

All 47 Dom, 47 TVS, 49 Hypoport and 51 Hypoport (side run) quarters give the same forecasts, actuals and dates as the first outputs, apart from rounding. Every win count and average miss agrees. The hardest simple forecast was chosen as the rules say, and it is also the hardest on all outside quarters.

## 2. Inputs against the documents

**Dom.** All revenue figures 2012Q1 to 2026Q3 agree with the reports or the company's own workbook, and all flat counts agree with the notices. No year-to-date figure was used as a quarter and no restated figure was found.
- The 2021 annual report was approved on 17 March 2022; the table says 18 March. No effect.
- Unverified report dates: 2020Q4 (assumed), 2022Q4, 2023Q4 and 2025Q4. The lead is 68 days or more in each case, so they cannot matter.
- 2024Q4 counts 300 institutional flats (1,981); 2025Q2 leaves out 97 (611). This choice is written only in a comment in `make_dom.py`. Without the 300 the score is 28 of 31, 7.99; with the 97 it is 28 of 31, 7.83.
- 2017: the four quarters add up to 2,890, the year was printed as 2,929. The 39 are probably the business bought in June 2017 (unverified).

**TVS.** All revenue figures 2013Q1 to 2026Q3 were found in the company's releases.
- 2022Q4 (6,545) and 2025Q2 (10,081) come from the next year's release, because the own release is not held. `revenue_tvs.csv` does not say so, although the frozen text asks for it. Their dates (24 January 2023, 31 July 2025) are unverified.
- The net figures for 2016Q3 to 2017Q2 were printed a year later. They were not public when the forecasts leaning on them are dated. This is disclosed in the amendment; see the tests below.
- 516 of 531 monthly unit figures were matched by script and the rest by hand. March 2019 is in no held document: unverified. April 2022 domestic is 180,533 in the table, 180,553 in the next year's release: trivial.
- 2025Q1 revenue includes a full year of a government incentive booked in one quarter.

**Hypoport.** Group revenue 2013Q4 to 2026Q3, the event dates, all volumes and dates, and segment revenue 2014 to 2025Q3 agree with the releases.
- Segment revenue for 2025Q4 (104.4), 2026Q1 (127.2) and 2026Q2 (116.0) is in no held document: unverified. With the 2025Q3 segment share instead, the result is 19 of 33, 4.74.
- 2025Q1 mortgage volume should be 20.38 in the 2025Q2 forecast, not 20.26: the frozen text asks for the restated figure, and the July 2025 release implies it (38.35 less 17.97). The forecast becomes 144.7 instead of 145.3 (actual 145.8). Average miss 4.78, last 8 2.38. Still a win.
- 2023Q4 uses the new segment (54.3), printed in the same release, where the frozen text taken literally gives 60.0. With 60.0: 19 of 33, 4.73.

## 3. Was anything known earlier?

- **Dom:** no revenue figure and no revenue guidance in any held notice. The January 2023 notice names a land sale of PLN 90m (inside 2020-23).
- **TVS:** no monthly release mentions revenue or a revenue target.
- **Hypoport:** 2016Q1 and 2016Q2 revenue came out on the same day as the volumes. They are rightly counted as lost. From April 2026 the early stock-exchange notices give gross profit and EBIT, not revenue, so the revenue lead of 25 to 26 days overstates how early news on the quarter arrives (about two weeks).
- Dom's price index is today's version. It is lagged six quarters, and the score without it is better, so later revisions did not create the result.

Only held documents were searched. Press interviews and presentations elsewhere were not.

## 4. Order of work

- The rules and the scorer were committed before the figures. The TVS and Hypoport amendments and inputs were committed before their first scoring.
- **Dom's inputs were not.** The first output is timed 14:32:41, `make_dom.py` was first committed at 14:34:49, and `dom_flats.csv` and `revenue_dom.csv` are still uncommitted. File times (14:32:23 and 14:32:26) put them just before the scoring, but git cannot prove it.
- The Hypoport change-of-basis rule gives the simple forecasts figures printed days after the forecast date. That helps the rivals. With the two left-out quarters back in: 21 of 35, 5.26 v 7.06, still caution.

## 5. Fragility

| Test | Won | Miss, ours v simple | Last 8 |
|---|---|---|---|
| Dom without 2017 | 24 of 27 | 8.30 v 32.50 | 6 of 8 |
| Dom without 2017 and 2018 | 20 of 23 | 8.69 v 34.61 | 6 of 8 |
| Dom, 39 flats put in 2017Q4 | 28 of 31 | 7.82 v 31.04 | 6 of 8 |
| Dom, price lag 4 to 8 quarters | 27 to 29 of 31 | 8.04 to 8.27 v 31.04 | 5 to 7 of 8 |
| TVS without assumed dates | 20 of 26 | 1.68 v 5.94 | 6 of 6 |
| TVS without hand-read months | 17 of 22 | 1.74 v 6.24 | 6 of 6 |
| TVS without hand-read or missing months | 12 of 17 | 1.98 v 6.15 | 3 of 3 |
| TVS, excise quarters gross as first printed | 28 of 31 | 2.26 v 7.54 (last quarter becomes the hardest) | 8 of 8 |
| TVS without 2016Q3 to 2017Q3 | 21 of 26 | 1.57 v 5.94 | 8 of 8 |
| TVS without 2016Q3 to 2018Q3 | 18 of 22 | 1.59 v 5.49 | 8 of 8 |
| Hypoport before 2020 | 10 of 24 | 5.61 v 5.95 | |
| Hypoport before the last 8 | 11 of 25 | 5.55 v 6.26 | |
| Hypoport from 2024 | 9 of 9 | 2.51 v 8.31 | 8 of 8 |

- One or two fewer wins: Dom has 6 to spare overall but only 1 in the last 8, so two fewer there would fail. TVS has 3 to spare in both. Hypoport stays at caution with two fewer and becomes skip with three fewer.
- Dom's assumed dates cannot change its result (lead 68 days or more).

## 6. Skill or bookkeeping?

**Dom.** The count of flats handed over does the work. Revenue is booked at handover, so this is close to accounting, but the count is public weeks before the revenue. The price term adds nothing: without it 29 of 31, 7.56, last 8 7 of 8, 6.42. The simple forecasts are very weak because handovers are lumpy. Against last year's quarter times growth in flats our form wins only 17 of 31, 8.04 v 9.42, and loses the last 8 (3 of 8, 10.00 v 5.37).

**TVS.** Mostly volume. Plain units times last quarter's revenue per unit gives 22 of 31, 2.02, and would pass by itself. The weights and the currency term cut the miss by 0.3 points; against plain units our form wins 18 of 31. Last year's quarter times unit growth gives only 18 of 31, 4.42. The forecast is too low in 23 of 31 quarters and 7 of the last 8.

**Hypoport.** The direction from last quarter is right in 27 of 33 quarters, but a wrong size often costs the win. Using total volume (18 of 33, 4.69) or moving the whole group (17 of 33, 4.86) is as good. Last year's quarter times volume growth is worse than the simple forecast (13 of 33, 8.04).

## 7. Caveats that must be printed

- **Dom:** the skill is the handover count, not the price term; rivals are weak; the last-8 miss is 10%; institutional flats distort (2024Q4 was 26% too high); inputs were not committed before scoring.
- **TVS:** four quarters use net figures printed a year later; two revenue figures come from the next year's release with unverified dates; March 2019 units unverified; the forecast tends to be low; most of the skill is unit volume.
- **Hypoport:** no edge before 2020; all the strength is from 2024 on, nine quarters; revenue counting changed in 2025; early notices in 2026 give profit first; three segment figures unverified. It is not "close to worth building": it is 5 wins short.
