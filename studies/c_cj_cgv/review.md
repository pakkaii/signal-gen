# Independent review: CJ CGV, Korean cinema revenue (27 December 2026)

**I agree with the verdict: build with caution.** It rests on 12 wins of 22, not 17.

| Main formula against | Wins | Last 8 | Average miss |
|---|---|---|---|
| A5, hardest single rival as frozen | 17 of 22 | 7 | 5.6% against 9.3% |
| A7, level with A5 within rounding | 15 of 22 | 7 | 5.6% against 9.3% |
| Half A2, half A6: hardest mix of two named rivals | **12 of 22** | **6** | **5.6% against 8.5%** |

`review.py` is my own script. It reads the saved KOBIS pages again and matches the tester's tables on every day and month. It gives the same first score.

## 1. Hardest rival
- By the frozen rule it is A5, and the grade is "worth building", also with one win flipped.
- I tried all 45 half-and-half mixes of A1 to A10. Fourteen are at least as hard as A5. The main formula reaches 70% against only three of those.
- Against the hardest mix the grade is caution, with one win flipped too, and with any single quarter left out. It is thin: two flipped wins would make it a skip.
- I picked this mix knowing the results, so it may lower the verdict and never raise one. Plain "year ago" (A2), named beforehand, also leaves 12 of 22.
- The averages of three, four and six quarters were not named, against point 12 of the brief. None is harder than A5.

## 2. Reported revenue
- **Documents checked:** 20 saved articles and releases, and three decks on Quartr (Q4 2024, Q4 2025, Q3 2026). All agree with `revenue.csv`. The quarters add up to the printed totals for 2023, 2024, 2025 and the first nine months of 2026.
- **Definition:** the Q3 2026 deck prints 2019 profit and margin that fit the 2019 press figure. An advert business joined in 2022. No year-ago comparison crosses that date.
- **Figures worked back:** four year-ago bases (April 2016 to March 2017) come from growth rates printed a year later. The original figures were in print in time, so neither side gains knowledge of the result. We cannot check whether they were restated.
- **Without those four quarters:** 13 of 18 against the hardest named rival (now A6), 12 of 18 against the hardest mix. Caution.
- **Without every quarter that touches such a figure in any forecast:** only 10 remain, too few to grade.
- **Lower 2018 figure as a base:** 16 of 22 against A5, 11 of 22 against the mix. Still caution, at the edge.

## 3. Seen beforehand
- The scout and the checker had seen the reported figure for 19 of 22 quarters, and 6 of the last 8. A seventh follows from a year's total.
- `frozen_choices.json` names only one of the last 8. The tester did keep to the brief and did not read that list.
- The house rule caps a pass at caution from 3 of the last 8. **So a pass was not possible, whatever the rival.** Nothing in the main formula is fitted, which limits the harm.

## 4. KOBIS timing and sampling
- **In print in time:** the site says a day's numbers are updated until the next morning. The forecast date is two days after the quarter ends.
- **Late corrections:** not measured, as the pages were read once. Two market totals quoted at the time, one for 2025 and one for 2026, are within 0.2% of today's.
- **This matters for the count.** With takings 1% lower at the time, the wins against A5 fall from 17 to 13. Against the hardest mix they stay at 12 or 13.
- **Sampling is fair:** one Friday and Saturday a week, 8 to 10 days in every month, the same way in both years. Fridays, Saturdays, odd weeks or even weeks alone give 16 or 17 wins against A5, and 12 or 13 against the mix.

## 5. Eras
- 2020 to 2023 is not scored. The 2023 figures serve only as bases, the same for both sides.
- Three rivals (A4, A8, A9) lean on 2022 in the 2024 quarters, which weakens them. With that removed, the hardest mix misses by 8.0% and the main formula wins 14 of 22. Caution.
- Without 2024: 15 of 18 against A5, 13 of 18 against the hardest mix.
- 2017 to 2019 alone is weak: 5 of 11 against "year ago". Most of the gain comes from 2024 on.

## 6. What the idea is worth
- The chain share adds nothing reliable. National takings carry the result.
- The simplest version (N11) wins 16 of 22 against the hardest mix, 15 with one flipped. It was named as a rival and is the best of 11, so it cannot raise the verdict. It is the one to follow live.

## 7. Private figures in git
- KOBIS totals, or figures that rebuild their growth, are in committed files. The file and line list went to the coordinator. I did not remove any: first scores must not change, and history needs a separate clean-up before a push.

## 8. Slips and corrections
- Two commits fell in the same minute (box office data, then the first score).
- Corrections are listed at the end of `results.md`: hardest rival, figures seen, commit time, missing averages, KOBIS's parent's policy, the 2018 base.
- My own: I did not open the other decks on Quartr. No request went to KOBIS or any other site.
