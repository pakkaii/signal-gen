# Independent review: Vilvi Group

*27 December 2026. Numbers from `review.py`, printed in `out_review.txt`. Nothing was downloaded.*

## Verdict

**Skip.** The first score is worked out correctly, but its list of simple forecasts lacked a natural one. Take last quarter's margin and add half the change in cheese price against milk price, with milk a month late. That needs only public prices, and it misses by 3.28 points against our 3.14. We are 4% better; the bar asks for 10%.

| Reading | Hardest simple forecast | Our miss | Its miss | Won | Last 8 | Word |
|---|---|---|---|---|---|---|
| First score, frozen list | last quarter + usual season | 3.14 | 3.91 | 35 of 56 | 7 | caution |
| **Score 1, the verdict: prices allowed** | **last quarter, half the cheese-to-milk change, milk late** | **3.14** | **3.28** | **33 of 56** | **5** | **skip** |
| Score 2, beside it: no prices | half "last quarter + season", half year ago | 3.14 | 3.71 | 31 of 56 | 5 | caution, thin |

- **Why it counts.** The project's rule says simple forecasts get public prices and every step of arithmetic ours has. The frozen list gave them "half the move" in one place and "milk a month late" in another, never both together. The rule also says a rival found in review changes the verdict if it changes the grade. SK hynix, Saga Furs and Maxim Power were treated the same way.
- **It is not one lucky rival.** Two others from my list also give skip alone: the same change with a share learned from the past (3.39), and the same change on the average of four quarters (3.48).
- **The other view.** That rival looks like our own formula with three steps removed. If prices were treated as the signal, it would belong in the second grade and the word would be caution. The project settled this on 26 December: a public price is a free step.

## The two rivals the tester found late

1. **Half the cheese-to-milk change, milk late: natural.** It joins two steps already in the frozen list.
2. **Half "last quarter + season", half average of the last four: a mixture.** The season sits on one half only. I do not use it (3.52, 24 of 56 won, skip).

The consistent version of the second, with season on both halves, is natural and also gives skip on its own (3.77, but only 27 of 56 won). It does not decide score 2, because the rule picks the smallest miss and 3.71 is smaller. **So score 2's caution is thin.**

I committed my list of 17 natural rivals and 2 mixtures (`review_candidates.md`, f587c3d) before scoring them. Eight of the 19 had already been scored by the tester, and I had seen those results, so for them my label is not blind. Averages of three, four and six with season are weak (4.44 to 4.69). So is the same quarter averaged over two or five years (4.92, 4.54). Milk alone, late, with a learned share: 3.72.

## Rebuilt

- **Margins:** all 79 quarters read again with my own reader, always as differences of year-to-date figures. All agree with the study, except two that differ by about 0.01 point or less, from rounding in the reports.
- **Read by eye in the report text, 20 quarters:** 2008 (all four), January to September 2009 (three), and the first quarters of 2011, 2015, 2016, 2019 and 2024; second quarters of 2018 and 2019; fourth quarters of 2016, 2017, 2018, 2019, 2024 and 2025. All match. One report (January to March 2009) prints a gross profit that does not equal its own sales less cost; the study uses sales less cost, 0.3 points higher.
- **Prices:** rebuilt from the Commission's spreadsheet; no difference beyond rounding.
- **Score:** 35 of 56, 3.14 against 3.91, last eight 7. The same as `out_first.txt`.

## Order

Rules 575f563 (22:08:07), first report download six seconds later, inputs 45362e2 (22:34:15), first score f747989 (22:36:00), local time. The frozen file, scorer, prices and first output have not changed since, and the two fingerprints in `inputs_check.json` fit today's files (with Unix line ends). Some reports from the earlier check were already on disk at the freeze; the tester says their digits were masked. That rests on trust.

## Timing

- **The cut-off holds.** It is one month after the quarter. Every report with a believable date came at least 57 days after the quarter.
- **Four dates are not first dates, or not certain.** January to March 2008 went up in one batch with the 2007 reports. January to March 2016 went up with the half-year. October to December 2019 is dated 28 April 2020 and may be a later copy. April to June 2019 was called unknown, but the exchange's second file for it is dated 30 August 2019.
- **One input is not proven:** the margin of January to March 2016 is dated after the forecast day for the next quarter. Without that quarter and the end of 2019, no word changes.
- **Prices in print:** the file of 23 December 2026 holds milk to November and weekly prices to 20 December. So today everything is out by the cut-off. I could not confirm the same speed for 2008 to 2013.
- **EU averages worked out again from 2016.** The file says so itself: without the UK, and with new weights. The step into January to March 2016 joins old and new numbers; leaving it out changes nothing, and neither does leaving out 2016 to 2019 for the verdict. (Score 2 falls to skip without those four years.)
- **Noise test:** with every price moved at random by 1%, score 1 stays skip in 494 of 500 tries. With 3% it does not hold: mostly caution, because the simple rule leans harder on each price. Such large changes seem unlikely for a quarter's average, but I have no old file to compare.

## Robustness

The hardest rival is chosen again each time.

| Quarters | Score 1 | Score 2 |
|---|---|---|
| 2010 to 2019 (40) | skip: 16 won, 2.97 against 2.85 | skip: 22 won, 2.97 against 3.04 |
| 2010 to 2025 (48) | skip: 27 won, 2.88 against 3.02 | caution: 27 won, 2.88 against 3.27 |
| 2024 to 2025 (8, too few to judge) | 6 won, 2.43 against 2.88 | 7 won, 2.43 against 3.59 |
| Without our two best quarters | skip: 31 of 54 | skip: 29 of 54, 4% smaller |
| One win more or less | skip | caution |
| Any one quarter left out | skip, all 56 | caution 55 times; skip without April to June 2009 |

Mean gain: 0.14 points with a standard error of 0.17 (score 1); 0.58 with 0.52 (score 2). Neither is clearly different from luck.

## Corrected in results.md

1. Verdict, from "build with caution" to skip.
2. Side score's hardest rival: 3.71, not 3.91. The tester had scored it afterwards, but the draft did not mention it.
3. Report dates: the 24 to 88 days included later uploads.
4. The live forecast is now marked as a first look only, since the verdict is skip.

## Not confirmed

First release days; prices as first printed; how fast the old prices appeared. Pieno zvaigzdes was not reviewed.

## My own slips

I read the tester's code and results before writing mine, so the rebuild is separate but not blind. My reader first took last year's column for January to March 2019, which gave a wrong first run (3.31); I found it by comparing with the study and corrected it from the report. No rival or rule was changed after that.

Forecasts of a reported figure, not investment advice.
