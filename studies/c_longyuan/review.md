# Independent review: China Longyuan Power, quarterly revenue from its own monthly output notices (25 December 2026)

**The first score reproduces exactly, and the frozen rules give build with caution.** The formula won 26 of 40 counted quarters (65%) against the hardest simple forecast, "same quarter a year ago", with an average miss of 7.4% against 9.1%. It failed the last 8: 3 won, average miss 19.0% against 11.9%. The caution verdict rests on 2012 to 2019. I would not run it as a live forecast yet.

## What was checked

| Check | Result |
|---|---|
| Output, all 63 quarter-end notices | Read again from the saved PDFs with a different PDF reader. Total, wind and coal match the printed rows in all 63. "Rest" is total less wind less coal; it matched its own printed row, or the sum of solar and other, in the 22 notices where that could be read automatically. |
| Restated past output | None. From 2011 to 2024 every year-to-date figure is printed again, within 1 MWh, as the year-ago figure in the next year's notice. |
| Coal to the sale | Correct. The year to date stops at 7,162,990 MWh in September 2024, so output is zero from October 2024. Revenue still includes RMB 261m of coal in 2024Q4, 2.4% of that quarter, which the formula cannot see. |
| Revenue | 14 year-to-date papers compared by part with Quartr's copies (2011 to 2025, first print or unrestated comparative): all match. The 2014 and first-half 2016 group totals also match. |
| Results dates | All papers from 2020Q4 on match Quartr's dates. In six earlier papers (2011Q3, 2013Q3, 2016Q3, 2019Q1, 2019Q3, 2020Q1) HKEXnews is 1 to 3 days later than Quartr. The study uses the exchange's own time stamp, which is right. With Quartr's dates every lead is still at least 13 days. |
| Freeze | Rules and scorer were committed at 04:06, revenue at 04:17:05, score at 04:17:17. Neither rules nor scorer changed afterwards. |
| Score | `review.py`, written from the frozen words before the score and without importing `score.py`, gives the same 56 forecasts, misses, wins and leads. |

No input error was found, so no message was sent to the author before the score.

## The verdict bar

| Main formula against | Won | Average miss | Last 8 won | Last 8 miss | Result |
|---|---|---|---|---|---|
| Same quarter a year ago (hardest on all counted quarters) | 26 of 40 | 7.4% v 9.1% | 3 | 19.0% v 11.9% | caution |
| Year ago x latest growth (hardest before the last 8) | 24 of 40 | 7.4% v 9.1% | 3 | 19.0% v 19.3% | caution |

- **Rival chosen as frozen:** yes. The two selection methods differ, so the formula was held to both, as the rules say.
- **Without 2026Q3** (partly seen before the freeze): 26 of 39, 7.5% against 9.3%; the 7 quarters left of the last 8: 3 won. Same verdict.

## Problems, most serious first

1. **No edge shown since 2024.** Against "a year ago" the formula won 4 of 11 from 2024 on, with a miss of 15.8% against 10.6%. In the last 8, the average of the past two years (8.4%) was far better than the formula (19.0%).
2. **One odd quarter spoils four forecasts.** In 2024Q4 wind revenue per MWh came out at RMB 572, against 398 to 440 in the four quarters before. The figure is correctly derived: it is the 2024 total less nine months. Later papers restate the nine months up by RMB 382m for purchased companies; that explains only a small part of the jump, and the yearly paper gives no reason for the quarter. The formula reads each quarter three times (one, four and five quarters later), so it missed by 35%, 45%, 31% and 27% in 2024Q4, 2025Q1, 2025Q4 and 2026Q1.
   - Leaving those four out is hindsight and changes no verdict. It would give 3 of the other 4 recent quarters won, 3.6% against 6.7%.
   - Even then, from 2024 on it only ties "year ago x latest growth": 3 of 7, 5.0% against 5.0%.
3. **The price correction did not help overall.** The side version without it won 31 of 40 against "a year ago" and 28 of 40 against "year ago x latest growth", missed by 5.1%, and won 5 of the last 8 against both. It would pass the bar, but it was a side version, so it cannot rescue the verdict. It is worth following on new quarters, but it is no clear winner lately: from 2024 on without the four spoiled quarters it missed by 6.1%, against 5.0% for the main formula.
4. **Little margin on the caution bar.** Without its two best quarters the formula's lead in average miss falls from 18% to 11%; the bar is 10%.

## Do falling market prices since 2025 break it?

Not shown. Wind revenue per MWh fell from about RMB 435 in the first nine months of 2024 to 376 to 419 since. The company says its average wind tariff fell from RMB 527 to 475 per MWh with tax in 2025, partly from more market sales. In the four recent quarters not touched by 2024Q4 the formula missed by 0.4%, 1.6%, 7.4% and 4.8%. The largest came in 2026Q2, when the price fell fastest. Four quarters are too few to settle it.

## Timing

- The last notice came before the results in all 40 counted quarters: shortest 14 days, median 28.5, longest 81. Both dates are HKEXnews time stamps, so the lead is shown, not assumed.
- **By quarter:** 14 to 23 days for January to March and July to September; 34 to 54 for April to June; 63 to 81 for October to December.
- **Earlier revenue notice:** none found among the 1,999 filings listed on HKEXnews. The two profit pre-announcements (January 2022 and 2023) give profit only. The company's filings on Chinese bond and Shenzhen sites were not checked.
- **Guidance:** none found. All half-year and yearly papers from 2009 to 2026 were searched by script for a revenue or output target with a number; the hits were national statistics and single wind farms.

## Smaller notes

- `volumes.csv` is kept out of the repository, so the committed inputs alone cannot reproduce the score.
- The formula was scored on 2020 to 2023 for information: 7 of 16 won, 10.3% against 12.3%.

## Next step

Follow the version without the price correction, unchanged, beside the main formula from 2026Q4 on, and judge both after four new quarters. 2026Q4 uses none of the 2024Q4 figures.

## results.md

Read after it was committed; its figures match mine. One correction made there: "profit warnings" became "profit pre-announcements", because the January 2022 one announced a rise. Its line saying the reviewer agreed was written from an unfinished draft of this file; the finished review does agree.
