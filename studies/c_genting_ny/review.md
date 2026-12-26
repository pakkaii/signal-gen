# Independent review: Genting Malaysia and New York's casino reports (26 December 2026)

**Agree: skip. The margin is clearer than the tester wrote.** By the frozen rules ours misses by 4.46% against 4.42% and is closer in 14 of 21. The simple forecast contained a wrong date. With the right one it misses by 3.86%, and ours is closer in 13 of 21 and 4 of the last 8.

Script: `review.py`, written from the frozen file without using the tester's code. Output: `out_review.txt`. No new web pages were opened: everything needed was already saved.

## 1. The two left-out quarters

- **Fixed in time.** Both are named, with reasons, in the rules commit (14:38 UTC). The first score came at 14:55. The frozen file and the scorer have not changed since. The casino opening (28 April 2026) was dated in the state's own file. For the Catskills purchase the rules gave "mid-May", and said the day was not known.
- **The verdict follows the 21 quarters: skip.**
- **What the other choice shows.** With both back (23), ours misses by 5.0% against 7.1%, closer in 16. With the right month it is 4.7% against 6.6%, closer in 15. Both are "build with caution".
- **It rests on one quarter.** With only Q2 2025 back, it is 4.4% against 4.4%, a skip. Q2 2026, when the simple forecast was 54% too low, does all the work. This does not change the verdict.

## 2. The hardest rival

- **Fair:** it uses no New York data.
- **Mistake found.** It assumed Catskills and Hudson Valley joined in mid-May 2025. Genting's Q2 2025 report (28 August 2025) says the purchase closed on **31 May 2025** and that they count **from June**. That was in print before the 20 October forecast date, and in a file the tester had saved. The rival's Q3 2025 miss falls from 15.7% to 4.0%.
- **A second route agrees.** The same report prints the new casinos' revenue for June. Three times that gives a 3.88% miss, again 13 of 21.
- **Smoother averages.** Three and six quarters were not named before the scores, as the brief asked. Scored now, the averages of two, three, four and six miss by 9.7% to 11.7%, or 5.5% to 7.0% when they know the changes. None is harder.

## 3. The formula that never ran

- The back-up rule was frozen, and ran in 39 of 39 quarters. New York was 1.001 to 1.32 times the year-ago segment. The write-up says this openly near the top.
- **Not shown by the tester:** the swap can be calculated without the back-up rule. It misses by 3.89% and is closer in 15 of 21 against the 4.42% rival. That would read "worth building", held at caution. Against the corrected rival it is 3.89% to 3.86%, 14 of 21: a skip. It was never named before the scores, so it cannot lift the verdict.
- The side version called "main, first two months" is in fact this swap. It is not our main formula.

## 4. Inputs rebuilt

- **New York:** 186 months, five files. I took net win less the education and administration parts, a different route from the tester's. The largest difference is US$1 in a month, for both the main and the Nassau file.
- **Exchange rates:** 64 quarters match.
- **Reported figures:** 47 reports read again by script. In 40 the press-release text gives the same figure. In seven more it is in the report's table (Q4 2015 to Q1 2017, Q3 2026). The printed results day matches in all 47. The Q3 2013 page, a picture, was checked by eye. The other three pictures (Q1 to Q3 2012) were not, but their figures are printed again a year later.
- **First prints:** each figure comes from that quarter's own report. All 42 that can be checked were printed again unchanged a year later.
- **Not provable:** old state files exist only as they stand today.

## 5. Verdict and how firm it is (point 19)

| Test | Frozen rival | Corrected rival |
|---|---|---|
| Counted 21 | 4.46 against 4.42, 14 won: skip | 4.46 against 3.86, 13 won: skip |
| One win flipped | skip | skip |
| One quarter removed | seven quarters change it | none changes it |
| Last 8 | 5.01 against 4.78, 5 won | 5.01 against 3.31, 4 won |
| All 39 | 4.94 against 6.05, 23 won | 4.94 against 5.75, 22 won |

All 39 would read "build with caution" on either rival. That set includes the two left-out quarters and years when the segment was small, so it does not decide.

## 6. The lesson for a newcomer

Results.md lacked one, so I added a short part. Until April 2026 the state's payments were larger than Genting's whole US and Bahamas revenue, so Genting cannot have booked them whole. As a full casino it seems to book all takings: in Q3 2026 the state's files add up to 92% of the segment. Neither annual report says how the old payments were booked. A clean test needs twelve quarters of the full casino: with Q2 2030 for year-ago comparisons, Q3 2029 for a change on last quarter.

## Changed in results.md, each marked

The headline margin and corrected rival; the joining date; the 23-quarter scores; the swap without its back-up rule; the averages of three and six; the label of the first side version; the newcomer part; the slips.

## Smaller slips

- Inputs and first score were committed 67 seconds apart. That is allowed, but it leaves little proof that nothing was looked at in between.
- Privacy and terms: no personal details, and the company and state tables stay local.

Forecasts of a reported figure, not investment advice.
