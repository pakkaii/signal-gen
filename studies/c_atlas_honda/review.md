# Atlas Honda: independent review (23 December 2026)

**Verdict: the numbers are right and the frozen bar is met in full. Record it as "build with caution, close to worth building".** The written protocol says a result that fails a bar when one period flips is held at caution. The extra condition is met exactly (4 of the 5 unseen quarters in the last 8; 4 needed), so any one of those four wins flipping fails it. The Embraer commercial jets test was held one step lower for the same kind of reason.

Everything below comes from `review.py` (own code, no shared scorer) unless a file is named.

## 1. Rebuild
- All 45 quarters match `periods.csv` and `score_first_run.txt`: forecast, benchmarks, choice of year-on-year growth, win or loss, lead and averages.
- Outside 2020-2023: 22 of 29, average miss 1.49% against 5.68%. Last 8: 6 of 8.

## 2. Source figures
- All 46 first-printed quarters were re-read from the report texts: net sales, quarter column and authorisation date. No mismatch. The April-June, July-September and October-December statements for 16 periods were also checked by eye, and so was the year line for 2019, 2020, 2023, 2025 and 2026.
- Lines labelled only "Sales" are net: they equal the "Sales - net" comparatives, and the directors call the same totals net sales.
- January-March: 2019 is 82,412,548 less 60,537,895; 2025 is 203,894,438 less 146,855,221; 2026 is 273,926,855 less 198,573,553. The annual reports for 2016, 2019, 2021, 2025 and 2026 also print the quarters themselves; the figures agree within PKR 1 million.
- One date is unsettled: October-December 2020 shows 28 and 29 January 2021. It is in the excluded years and changes nothing.

## 3. Motorcycle counts
- All 228 workbook months match. July-September 2026 (150,063, 153,236, 167,100) is the Honda "Sale" row on the rendered PDF page.
- **Revision risk.** The workbook was last saved in August 2026, so it shows the counts as they stood then. What PAMA first printed each month cannot be known from the files here.
- The company's own yearly unit totals (8 years) are within 0.12% of PAMA's. Its own quarterly units for the last two years are within 0.4%; the largest gaps are October-December 2025 (company 1,626 higher) and January-March 2026 (1,251 lower). Using the company's units changes no bar.
- Those company figures were also printed after the fact, so they limit the size of any later correction but do not prove there was none.
- The result is sensitive to count errors. With random errors of 0.5% a month all bars hold in 97% of trials, at 1% in 74%, at 2% in 34%. This matters because the benchmark is often close.

## 4. Look-ahead
- None found on the assumed date. Every input was public by the 12th.
- The 60-day rule touches only the benchmarks of 2015Q3 to 2017Q1, never the signal's own forecast. Any lag up to a year gives the same 22 of 29. Without those seven quarters: 16 of 22 (73%).
- The posting day is an assumption, measured once. All bars hold if PAMA posts by the 24th; at the 25th the 70% bar fails (20 of 29).

## 5. Attack
- **Best simple forecast in each era:** 14 of 18 (2015-2019), 12 of 16 (2020-2023, last quarter's sales), 8 of 11 (2024 on). Against last quarter's sales unscaled, outside 2020-2023: 26 of 29.
- Against whichever of the four simple forecasts landed closest each quarter, chosen after the fact: still 21 of 29.
- **Dropping one quarter:** never below 21 of 28 (75%). Two flips fail the 70% bar. The narrowest win is 2026Q3 (0.13 points, a seen quarter).
- **Prices.** The forecast's miss is, by construction, the change in sales per motorcycle. That averaged 1.5% a quarter outside 2020-2023, against 6.8% for motorcycles. So stable prices are why the miss is small, and the count supplies the rest.
- When motorcycles moved less than 5% it won 10 of 15; when they moved more, 12 of 14.
- When prices rose fast (October 2021 to December 2023), sales per motorcycle moved 7.1% a quarter, all nine forecasts were too low and the miss was 6.6%. It still won 7 of 9, because growth missed by 10.5%.

**Losses outside 2020-2023** (forecast error, growth's error, change in sales per motorcycle):

| Quarter | Forecast | Growth | Per motorcycle | Why |
|---|---|---|---|---|
| 2017Q1 | -0.7% | +0.6% | +0.7% | Growth landed close. Report: better sales mix over the year |
| 2017Q2 | -1.9% | +1.2% | +2.0% | Report: new 150cc model in May 2017, better mix |
| 2018Q4 | +2.5% | +0.1% | -2.5% | Report gives no reason. Guess: cheaper mix or more discounts |
| 2019Q1 | -10.7% | -5.2% | +12.0% | The one real failure. Annual report: selling price increases started to show in this quarter |
| 2024Q2 | +1.4% | -0.1% | -1.3% | Report says better mix than a year earlier; the fall from the quarter before is not explained |
| 2025Q1 | -1.6% | +0.6% | +1.6% | Report: better mix and new model versions in the second half |
| 2026Q2 | -1.3% | +0.9% | +1.3% | Report: better mix (seen quarter) |

That the mix or price remark explains the quarter-on-quarter change is a guess, except in 2019Q1; most remarks compare with a year earlier.

## 6. The frozen bar, and one error in the frozen file
- 76% of 29; 6 of the last 8; smaller miss; shortest lead 12 days outside 2020-2023 (11 in all); unseen 20 of 26 (77%); unseen in the last 8, 4 of 5. All met.
- **The "seen" statement is too narrow.** It says sales per motorcycle was never seen two quarters in a row. The challenge note (`idea_scout/notes/challenge_E.md`) records a chart of all four quarters to March 2017, and yearly totals to March 2019. The file mentions the scout's ten quarters, but only 3 quarters are scored as seen. In fact 13 of the 29 had their sales, or sales per motorcycle, in a scout note before the freeze, and most other 2015-2019 quarters could be worked out by subtraction.
- The form was therefore chosen knowing that sales per motorcycle was flat from 2014 to 2018 and jumped in 2019.
- This does not change the count: quarters in no scout note, 13 of 16 (81%). From 2024 on, not seen: 6 of 8.

## What would settle it
Score October-December 2026 and the next three quarters live, saving PAMA's file on the day it appears.
