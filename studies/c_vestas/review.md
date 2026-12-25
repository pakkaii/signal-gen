# Review of the Vestas gross margin test (26 December 2026)

**I agree: skip.** On 35 counted quarters the formula missed by 2.94 points against 2.23 for guidance and won 11. The word does not depend on guidance.

## What I rebuilt
`review.py`, written from `frozen_choices.json`; output in `out_review.txt`. All 51 quarters match `out_first.txt` for the actual margin, our forecast, guidance and the slope.

| Rival (counted quarters) | Its miss | We won | Word if it were the only rival |
|---|---|---|---|
| Guidance | 2.23 | 11 of 35 | skip |
| Same as last quarter | 2.75 | 17 of 35 | skip |
| Same quarter a year ago | 2.98 | 12 of 35 | skip |
| Last quarter plus latest change | 4.69 | 24 of 35 | build with caution |
| Newest order price, no delay | 5.00 | 25 of 35 | worth building |

With guidance left out, last quarter becomes the hardest rival and the word stays skip.

## The four questions

**1. Guidance as a gross margin: sound.**
- It takes the middle of the yearly revenue and operating margin range, takes off what is already reported, adds back last year's fixed costs for the same remaining quarters, and divides by the remaining revenue. Before the fourth quarter it adds last year's seasonal gap. Nothing is fitted.
- For every counted quarter the notice used is dated before the forecast day (list in `out_review.txt`). I checked in the reports that guidance was left unchanged in August 2017, November 2018, November 2019 and November 2024, and that the November 2025 and 2026 changes are dated right.
- Other sensible ways of doing the sum give a miss of 1.67 to 2.35. Taking the low or high end of the range gives 2.47 or 2.49. We lose to all of them. The frozen version is not the harshest.

**2. Nordex: not run, and `results.md` already says so twice** ("Not done" and "Rule slips"). This breaks the frozen plan, but the frozen rules say Nordex could not change the verdict. It matters only for reach: the result speaks for Vestas, not for turbine makers in general. The line "it needs about 40 reports" was not checked.

**3. The fit uses earlier quarters only.** My script stops if a margin used in the fit was printed on or after the forecast day; it never did. Even the best single slope chosen with hindsight (0.15) misses by 2.90.

**4. Americas shares: one is wrong, and it was not on the tester's list of weak ones.**
- April to June 2024 is entered as 1,936 MW. The [report](https://web.quartr.com/m/sources/s66788566662) gives the Americas 178 MW; 1,936 is onshore Europe, Middle East and Africa. The share is 5%, not 54%.
- The printed twelve-month totals show it: 7,355 and 7,863 MW against 9,113 and 9,621 from `orders.csv`. The totals to September 2025 (4,560) and September 2026 (5,274) match exactly.
- The three "jumbled text" shares (2023 Q2 and Q3, 2024 Q3) are right. So is 2021 Q2.
- Corrected: miss 2.93, 11 of 35, last 8 3.80 against 2.45 and 3 won. Four forecasts move, by at most 0.24 points. The live forecast becomes 16.3%.
- Five uses of a whole-year share came a few weeks before that year's report (fourth quarters of 2015 to 2018). Effect: 0.01 points at most.
- Setting every share to 0, 40% or 100% still gives skip.

I left `orders.csv` as it was, so that the first score can be repeated.

## A harder rival nobody named
**The average of the last four quarters missed by 1.92**, less than guidance (2.23), and was closer in 19 of 35 quarters. We won 11 of 35 against it. Guidance is still much better in the fourth quarter (1.07 against 2.46). I chose this one after seeing the results, so it supports the skip but does not set it.

## Source check
Twelve Vestas documents were opened. Every revenue, gross profit, operating profit, backlog and order price I compared matches, including the quarters with the largest misses:
- **Reports, own quarter:** Q1 2014, Q2 2017, Q3 2018 (no gross profit on the page read), Q3 2019, Q2 2021 (orders only), Q2 2023 (orders and turbine sales), Q3 2023, Q2 2024, Q3 2024, Q3 2025, Q3 2026.
- **Slides:** full year 2024, which print the fourth quarters of 2023 (11.0%) and 2024 (18.1%) directly. The year less nine months gives the same.

Some counted quarters were read from a later report. For Q2 2017, Q2 2024 and Q3 2025 the first print is the same. Q2 2019 was not checked.

## Fragility
- Leaving out any one quarter: always skip, guidance always the hardest.
- Twelve neighbours of the chosen numbers (steel weight, price clauses, how much leaves the backlog, offshore, starting slope, dollar step): always skip, 2.88 to 3.01.
- The 18 quarters worst for us would have to go before the word against guidance changed.

## Order of work
Rules 02:59, figures 03:07:31, first score 03:07:48, write-up 03:08:22. The figures cite about 50 different report pages, entered under eight minutes after the freeze, and the write-up came 34 seconds after the first score. The commits show the order but cannot prove that nothing was read or scored earlier. For a skip this does little harm; a pass would have needed more.

## Mistakes fixed in `results.md`
1. The April to June 2024 share, with the corrected score and live forecast.
2. "Almost no higher margin" now says nothing to about 1 point for a 10% higher price.
3. The slope was not "0.1 to 0.2 since 2019": it was 0.02 to 0.12 in 2020 to 2023.
4. "Everything was in print" now names the small exception.
5. Guidance beat the simple forecasts named beforehand, not every simple one.
6. The list of figures read from later reports was too short.

## Remaining doubts
- Most regional shares up to early 2023 were not checked against the reports. The tests with every share at 0, 40% or 100% suggest an error there would not change the verdict.
- Steel prices are today's file, not first prints. Steel adds nothing to the score.
- No personal details, private paths or barred tables found in the folder. The Eurostat terms are stated as allowing re-use; I did not open that page again.

Quartr: 15 calls, one at a time, none refused. No web pages fetched.
