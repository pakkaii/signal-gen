# Independent review: known parts of next quarter's revenue (26 December 2026)

**Verdict: I agree with caution, at its lowest edge.** The frozen rule is met and every number reproduces. Three things belong beside the word:
- The verdict falls to skip if any one of 15 of the 27 calendar quarters is left out.
- Against the hardest rival with the same working-day step the edge is 2.7%, which is a skip.
- Since October 2024 there is no edge at all.

I keep "caution" because that rival was not named before the score, and earlier reviews here left the frozen verdict alone in such cases. If you want the day-step rival to decide, the word is skip. Collecting purchases by name is not worth building.

Code: `review.py` (own calendar, own table arithmetic, reads only the notes in `in/` and the ECB file). Output: `out_review.txt`.

## Rebuild
161 company-quarters, 2.63% against 2.96%, 91 won, 4 of 6 groups beaten on their own. None of the 483 forecasts compared differs from the first print by more than 0.1%. `score.py` run again gives `out_first.txt` exactly.

## Fragility, main formula against R3

| Change | Ours v R3 | Gap | Word |
|---|---|---|---|
| Averaged by company (frozen) | 2.63 v 2.96 | -11.0% | caution |
| Averaged by company-quarter | 2.62 v 2.95 | -11.0% | caution |
| Averaged by calendar quarter | 2.62 v 2.94 | -10.9% | caution |
| Without Indutrade | 2.56 v 2.72 | -5.8% | skip |
| Without Loomis | 2.83 v 3.12 | -9.1% | skip |
| Without any other one company | | -10.8% to -16.6% | caution |
| Without 2017 | | -7.4% | skip |
| Without 2019 | | -11.2% | skip (3 of 6 groups) |
| 2024 on | 2.36 v 2.49 | -5.3% | skip |
| Last 8 quarters | 2.02 v 1.96 | +2.8% | skip |

- **One calendar quarter left out:** the gap stays between 9.2% and 12.2%, but 15 of 27 give skip. Three fall below 10% (April to June 2017, July to September 2018, April to June 2024). In the other twelve Securitas, beaten in 14 of 27 quarters, drops to a tie, so only 3 of 6 groups are beaten. The way of averaging does not change this.
- **Quarters redrawn at random:** skip in 59% of draws under the whole rule. The 39% in `results.md` counts only the 10% test.

## Harder rivals

| Rival | Its miss | Our gap | Word |
|---|---|---|---|
| **R3 with the same working-day step** | 2.70 | -2.7%, 82 of 161 won, 3 of 6 groups | skip |
| The same, last 8 quarters | 1.96 | +2.8% | skip |
| Average organic growth of the last two quarters, with last purchase effect | 2.91 | -9.6% | skip |
| The same, average of four quarters | 3.04 | -13.6% | caution |
| Four quarters, with working days | 2.91 | -9.6% | skip |
| Last quarter's total growth unchanged | 3.58 | -26.5% | caution |

The two-quarter average is slightly harder than R3, but I found it by trying several, so it is only a warning. Not tested: last quarter's order intake, which Indutrade prints.

## Order and frozen rules
- **Fixed before the score: yes.** The bar, the pool rule (average of six company averages) and leaving out 2020 to 2023 are in the first commit (67ce31f, 03:41). That file never changed. The first score is 04:12:41, one second after the last inputs, so git shows the order but cannot rule out an earlier run.
- **The half-euro reading was taken back before the score: yes** (in 6ebbb60, gone in 0151791). It would have given 11.8%, so going back did not help the tester.
- **The final inputs do not follow the frozen text everywhere.** Two departures remain, both listed in the amendment:
  1. **Loomis "other countries" as euro.** The frozen text says "Other = US dollar". The reason given is sensible (it is mostly the Europe segment), but alone it carries the verdict over the line: in dollars the gap is 9.9%, a skip.
  2. **The purchase cut.** The frozen text counts deals by the first day owned. The code uses a print date, set to the month's end if only a month is known. The amendment says the two are the same; they are not. It drops a deal 88 times, some named in the very report used (Wapro, bought 6 July 2017, is in Lagercrantz's report of 19 July). This hurt the tester: the frozen cut gives 13.1%.
- **Is the amendment neutral?** Taken together it did not help. With both frozen readings: 2.74 v 3.11, gap 11.9%, 92 won, 5 of 6 groups, and only 1 of 27 quarters left out gives skip. Without Indutrade it is still a skip (6.6%), and against R3 with working days the gap is 4.3%, also a skip.

## Figures against company documents (14 Quartr calls, one at a time)
- **April to June 2017, all six groups:** revenue, year-ago revenue, organic growth, purchase effect and report date all match. That is the quarter that matters most for the verdict. Printed currency effects also match for Loomis (+119), Securitas (+712) and Lagercrantz (+14).
- **2026:** Indutrade and Loomis July to September, Loomis April to June and Lagercrantz January to June match. Loomis January to March 2026 is 7,491 in its own report; the file has 7,490, a rounding from subtraction.
- **Year-ago figures:** many were read from the report a year later or worked out by subtraction, not from the first print. The nine I checked for 2023 (Securitas, Addtech, Lagercrantz) equal the first prints. Addtech's 2015 figures without AddLife: three of four seen in the report of spring 2016, in print in time.
- **Not checked:** most other quarters, the purchase lists and most sales tables.

## Currency weights
- **Securitas:** Argentina is inside Ibero-America, counted as euro. By the tester's own deal note it had SEK 2,564m of yearly sales, about 18% of that segment in 2022. It was sold in July 2023, but the 2022 table still counts it until the forecast for January to March 2025.
- **Loomis:** its 2018 annual report (page 96) says Argentina, Chile and Turkey sit in the Europe segment; the sales split (page 97) matches the file. Shares for Turkey and Argentina were not printed on the pages I read, so I could not weight them properly.
- **Size of the error:** our currency step is too high by 1.6 points (Securitas) and 1.1 (Loomis), more in 2016 to 2019 (2.2 and 1.3).
- **It does not decide the verdict.** Both sides use the same currency step. With the printed currency effect put in for both, the gap is 13.2% against R3 and 4.0% against R3 with working days.

## In print on the forecast day?
- **Exchange rates:** yes. The last daily rate is published on the quarter's last working day.
- **Working days:** yes, holiday law. Two real holidays are missing (31 October 2017 in Germany, 24 December 2025 in Poland); adding them changes nothing.
- **Last quarter's report:** yes, in all 161.
- **Sales tables:** print dates are assumed, but each table is first used two months later, so this is safe. Exception: Indutrade January to March 2016 uses the 2015 report, whose date was not read. Leaving that quarter out changes nothing.
- **Purchases:** the print dates are cautious. One small slip: a Loomis line dated February 2018 (SEK 64m a year) includes a December purchase. Without it the result is the same.
- **Shortest lead** 12 days, middle 27.

`live.py` only reads and prints. It gave `out_live.txt` again and changed no file.

## Corrections made in results.md
1. Leaving out one calendar quarter: 15 of 27 give skip, not only April to June 2017.
2. Leaving out Loomis is also a skip (9.1%). This was missing.
3. The random redraw: skip in 59% under the whole rule.
4. The two departures from the frozen text, and what they do.
5. "Not yet reviewed" replaced.
