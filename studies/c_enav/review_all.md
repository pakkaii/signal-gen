# Independent review of ENAV's enlarged score (25 December 2026)

**Verdict agreed: build with caution.** Every number rebuilds. The inputs match ENAV's own reports. Three points in `results.md` need correcting, and several need clearer wording. Code: `review_all.py`; output: `out_review_all.txt`.

## What matches

- **Forecasts:** all 481 in `periods_all_public.csv`, rebuilt from the raw files with separate code: 0 different. Running `score_all.py` again in a copy gives exactly the committed `out_first_all.txt`.
- **Live script check:** 364 values rebuilt, 0 differ.

| Main formula against | All 23 | New 12 | Last 8 | Without the 5 seen |
|---|---|---|---|---|
| Hardest simple forecast (a year ago x price x last traffic growth) | 20, 0.57% v 2.40% | 10, 0.74% v 2.53% | 7, 0.41% v 2.22% | 15 of 18, 0.51% v 2.10% |
| Company numbers put in | 19, 0.57% v 1.98% | 12, 0.74% v 2.83% | **4**, 0.41% v 0.81% | 14 of 18, 0.51% v 1.72% |
| Year ago x latest growth | 17, 2.83% | **7, 2.01%** | 7, 4.05% | 13 of 18, 2.73% |
| Regulator's traffic plan | 19, 2.64% | 9, 2.64% | 7, 2.08% | 15 of 18, 2.79% |

- **Revenue:** all 12 new year-to-date figures, and the 8 of 2015 and 2016, stand on the stated page of the saved report. It is the same line as in 2020 to 2026: "en-route revenues" (called "route revenues" in 2016), with exempt flights and the balance on lines of their own.
- **Release dates:** all 12 agree with ENAV's press releases, results notices or reports.
- **Unit rates:** 2015 to 2019 agree with the charges ENAV prints. **Planned units:** 2017 and 2018 agree with Eurocontrol's old issues. For 2016 (not used in any counted forecast) and 2019 I found no second source.
- **Company remarks:** all five read in the saved documents (2.8%; 3.2% to 5.4%; first-half level, 8.7%; first-half level, 7.4%; January 2018, 7.6%). I found no missed number, and none for the first two quarters of 2019.

## January 2018

**The replacement is right.** Today's file is too low in that month for all 35 zones compared, by 5% to 18%. From February to September 2018 no zone differs by more than 0.21%. ENAV's own printed totals settle it:

| Our units against ENAV's printed total | With the October 2018 issue | With today's file |
|---|---|---|
| Q1 2018 | 0.00% | -2.70% |
| Full year 2018 | 0.01% | -0.48% |

ENAV also printed growth of 7.6% for January 2018, which only the older value gives.

**Decided beforehand: yes, by the files.** The rule was committed at 21:40:44; the first 2018 report arrived at 21:44:45. One caveat: the first frozen file already held Q1 2019 revenue (EUR 124.1m, "up about 2.9%"), which gives Q1 2018 as about EUR 120.6m. So "before any 2018 revenue was read" is a little too strong. Leaving Q1 2018 out as well gives 14 of 17 and 13 of 17.

**Does a verdict turn on it?** The final one does not. The first line does, and `results.md` misses this. With today's value the hardest simple forecast changes to the regulator's plan (2.60% against 2.63%), and we win only 16 of 23 (69.6%), just under the bar. With company numbers in, it is then 14 of 23. `results.md` kept the old rival and reports 19 and 16.

**Other months:** nothing else of note. Between issues, November 2016 differs by 0.39%, August 2016 by 0.31% and September 2016 by 0.09%. No old issue covers October 2018 to December 2019, but ENAV's printed totals agree within 0.01%.

## Units for 2016 and 2017

They come from Eurocontrol's issue of 15 October 2018, and 2015 from the issue of 14 August 2017 (Internet Archive copies). `results.md` does not say so. Those are later prints, but the same numbers were public in time: the issue of 13 March 2017 already holds all of 2016, and the issue of 14 August 2017 holds January to July 2017 within 0.03% of the values used. What is not proven is that the third month was out by the 25th, as the study says.

## The verdict

- **Simple forecasts only:** all bars for "worth building" are met, and still met with one win flipped.
- **ENAV's numbers in:** 19 of 23 and a clearly smaller miss, but 4 of the last 8 where 5 are needed. That gives caution.
- **The second line should decide.** The project's rule counts company guidance as a simple forecast, and this mixed rival has the smaller miss (1.98% against 2.40%). The frozen amendment only said "given both ways", but it noted before scoring that this line could give caution at best.
- **Hardest rival on the new 12 alone:** year ago x latest growth (2.01%; 7 of 12, or 58%, under the bar). On all 23 it is third. The choice does not change on all 23, on the old 11 or without the quarters seen. Against that rival we win 17 of 23 (74%).

**"4 of the last 8" is not robust.**

| Reading | Won of 23 | Last 8 |
|---|---|---|
| As frozen | 19 | 4 |
| Q2 2026 at 5.1% | 18 | 3 |
| Q1 2025 at 7.1%, or Q4 2025 at 5.9% (each alone) | 20 | 5 |
| Both of those | 21 | 6 |
| All three | 20 | 5 |
| One number per quarter: early traffic, else guidance for the year | 19 | 4 |
| One number per quarter: early traffic, else growth still needed | 20 | 5 |

The Q1 2025 loss is by 0.02 points. The frozen rule also takes the closest company number after the fact, which no real forecaster could do. Caution still stands: wherever the count is 5, one flipped quarter undoes it.

## Corrections for `results.md`

1. **January 2018,** replace "With today's value instead: 19 of 23 at 0.77% against the simple forecast, 16 of 23 with ENAV's numbers. The verdict is the same." with: "With today's value the hardest simple forecast becomes the regulator's plan, and we win 16 of 23 (69.6%, just under the bar) at 0.77% against 2.60%; with ENAV's numbers 14 of 23. The verdict is still caution."
2. **Same section,** replace "7% to 11% too low for five other countries checked" with "5% to 18% too low for all 34 other zones compared". Replace "decided before any 2018 revenue was read" with "decided before any 2018 report was opened; Q1 2018 could be worked out from a Q1 2019 figure already seen".
3. **Dated proof row,** add: "On these 6 the regulator's plan was the hardest (1.04%), and we won only 3."
4. **Add where the units come from:** "2016 and 2017: Eurocontrol's issue of October 2018; 2015: its issue of August 2017. Issues printed in 2017 show the same values within 0.4% in any month."
5. **Two different sets are called "All 23".** In the first table, rename the row "All 23" (0.66%, 22 of 23) to "2021 to 2023 and 2024 to 2026 together".
6. **"Within 0.4% on average"** is the old 11 quarters. Write "within 0.6% (0.57% over 23 quarters)", with 2.40% for the simple forecast.
7. **New 12 alone:** add that 7 of 12 is 58%, under the 70% bar.
8. **Add a doubt:** the two largest misses are first quarters (1.75% in 2017, 1.85% in 2019), when the new year's rate changed the share ENAV keeps. The share ran from 0.871 to 0.899 in 2016 to 2019, not only 0.892 to 0.914.
9. **"Why only 11 quarters"** and "Q4 2026 would be the 12th quarter" are out of date. Head them "Before the owner's ruling".
10. **"Not yet independently reviewed":** replace with "Independently reviewed: see `review_all.md`".
11. **"Only results-date notices were opened before the rules":** add "and ENAV's lists of document and press-release titles".
12. **"Eurocontrol's units are not published here, monthly or quarterly"** is not quite true. `out_first.txt` and `out_first_all.txt` print the ratio to four decimals beside the revenue. With the rate ENAV prints, quarterly units can be worked back to about 0.01%. `checks_all.py` also lists ten totals from ENAV's documents. The main session should decide before the next push; `out_first.txt` is already on the public branch.

**The top verdict line is right.** I would add the reason: "Build with caution: 4 of the last 8 against ENAV's own numbers, 5 needed."

## Order of work and rules

- **Git order holds:** rules and scorer 21:40:44, first report downloaded 21:41:06, inputs 21:51:34, score 21:51:43. No frozen file, scorer or input was changed later. As before, git shows the order of files, not of reading.
- **Rules broken by the study:** none that changes a number. The Internet Archive's terms were not read before downloading, which the study says itself.
- **This review:** no web request and no Quartr call. The 2025 and 2026 remarks were not read again; I relied on `review.md` for them.
