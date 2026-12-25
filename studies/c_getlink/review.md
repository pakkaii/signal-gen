# Independent review: Getlink, quarterly Shuttle revenue (26 December 2026)

**Verdict not agreed: build with caution.** Every score reproduces and all bars are met, but one flipped quarter fails the 70% bar. Code: `review.py`; output: `out_review.txt`.

## What matches

| Check | Result |
|---|---|
| Forecasts and rivals, own code | 385 of 385, largest gap EUR 0.05m (rounding) |
| Score lines in `out_first.txt` | 176 of 176 |
| Counts and printed date, notices | 35 of 35 |
| Counts, revenue releases | 9 of 9 on disk; three Quartr rows match the next year's notices |
| Shuttle revenue | 48 of 51 read again; Q2 2017 follows from the nine months |
| Release dates on disk | 39 of 39 |
| Quarterly exchange rates | 64 of 64 |

No forecast used anything dated after its notice, or the year-ago figure at the new rate.

## Which verdict?

`DEEP_TEST_PROTOCOL.md`, rules after the Steam review counts test: "If one flipped period fails a bar, or the wins include launch periods the forecast itself missed by half, say so and hold at caution." Weichai, Humana and Icelandair were held for this.

| Quarters | Ours | Hardest named rival there | Won |
|---|---|---|---|
| Counted (23) | 1.61% | all vehicles, 2.90% | 17 (74%); one flip gives 16 (69.6%) |
| Without Q1 2017, the most helpful | 1.67% | all vehicles, 2.78% | 16 of 22 (73%) |
| Last 8 | 1.83% | year ago with the pound, 2.61% | 6 |
| 2024 on (11) | 2.03% | all vehicles, 2.32% | 7 (64%) |
| 2016 to 2019 (12) | 1.22% | year ago x latest growth, 2.92% | 9 (75%) |

Q2 2026 was won by 0.03 points. Since 2024 our miss is only 12% smaller. Overall it is 45% smaller, so not a skip.

## Rivals

- **The named hardest is right** on the counted quarters. None from the protocol is missing.
- **The 3% rival cannot decide,** but only one rate is reported. With 2% it misses by 1.60% (last 8: 1.16%), and we win 11 of 23 and 2 of 8.
- **A version needing no hindsight does as well.** All vehicles x the average price growth of the last four reported quarters misses by 1.52% (last 8: 1.37%). We were closer in 11 of 23. Built after the score, it cannot decide either.

| Where the edge comes from | Miss |
|---|---|
| Year ago with the pound | 4.19% |
| + counts only | 2.82% |
| + price step only | 3.78% |
| + both | 1.61% |

From 4.19% to 1.61%, counts give about 1.8 points and price 0.8. Against the hardest rival, which has the counts, price gives 1.2 of 1.3.

## The 2018 and 2016 quarters

- **Q2 and Q3 2018:** the frozen notice rule leaves them out. The store has no July 2018 folder, and October's starts on the 26th. With assumed dates we win 19 of 25 (76%), and one flip leaves 72%. Finding those two notices would be the best case for "worth building".
- **Start in Q3 2016:** committed three hours before the score. It did not help: with assumed dates we win both earlier quarters.

## Problems, by importance

1. The verdict, the 3% rival and the source of the edge (above).
2. **"About 500 other companies' files" is wrong:** 902 were opened, plus 4 without readable text.
3. **The "published" column did not always match the first print:** three quarters of 2015 differ by 0.1 to 0.3.
4. **An unreported correction:** the October 2015 release prints 2,204,022 cars for nine months. The study uses 2,024,022, which is right: the next notice agrees.
5. **Q4 2018 date:** the notice says "Thursday 22 January 2019", a Tuesday. The lead is 12 or 14 days.

## Order, sources, privacy

- Rules and scorer were committed before any revenue release reached the disk. Inputs and score came one second apart, so git alone cannot rule out an earlier score.
- The licence is quoted correctly and kept to. No personal details beyond the public commit identity.

## Exact changes needed in `results.md`

1. Verdict: "**Verdict: build with caution.** All the bars are met (17 of 23, 73.9%), but one lost win makes it 69.6%, and the project holds such a pass at caution. Independently reviewed: see `review.md`."
2. Doubt 1, first two sentences: "**Against the hardest forecast, which already uses the counts, nearly all the edge is price growth.** Against a year ago with the pound, counts give about 1.8 points and price 0.8."
3. Doubt 1, after "4 of 8).": "With 2% it misses by 1.60% and 1.16%, and we win 11 and 2."
4. Doubt 1, end: "All vehicles x the average price growth of the last four quarters needs no hindsight and misses by 1.52% (built by the reviewer)." Add it under Next.
5. Doubt 3 (from longer runs): "67%" becomes "about 63%"; "95%" becomes "93%".
6. Below the first table: "Both rivals are the hardest on the 23 quarters, not on each row."
7. Not counted: add "With both: 19 of 25 (76%); one flip would leave 72%. The gap was in the store's listings before the second amendment."
8. Figures: replace "wherever both were seen" with "except in 2015, restated by 0.1 to 0.3". Add problem 4.
9. Timing: Q4 2018, "12 or 14", with the reason.
10. Sources: "about 500" becomes "about 900".

## Not checked

The 2016 and 2017 yearly totals (603 and 604) and the Quartr pages.
