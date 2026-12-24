# Independent review: Cross-Harbour, driving school fees

The reviewer did not write the test and scored it with their own code (`review.py`, written from the frozen text without using `score.py` or `trio_score.py`). "Miss" is the average miss in percent of the actual figure. Counts are for half-years outside 2020 to 2023 unless stated.

## Verdict: skip under the frozen marks. Agreed, but it sits on the line with caution.

| | Won | Miss, ours v hardest simple forecast | Last 8 |
|---|---|---|---|
| Main form | 8 of 17 | 4.72 v 5.67 (same as last half) | 6 of 8, 4.95 v 7.86 |

The miss is 17% smaller, which is enough for caution. Only the win count fails, by one. A pass needs 12 wins. The best variant I tried has 11, and it was found after the score.

## 1. Rescoring

All 25 half-years give the same forecasts, simple forecasts, actuals, public dates and leads as `out/periods.csv`, apart from rounding. "Same as last half" is the hardest simple forecast before the last 8 and on all 17.

## 2. Inputs against the documents

- **Fees:** 25 of 29 figures were found by script in the company's own document, and from 2016 each was found again a year later. The June halves of 2014 and 2015 were read from the page images and agree, as does June 2013 as a comparison figure. June 2012 (used only in one weak rival) was not checked.
- **Tests:** rebuilt from the raw government files. No difference.
- **Weights:** applied as frozen.
- **2019 results text** says HK$456.7m where the table says 454.7m. The table is right to use: the next year repeats it.

## 3. Was everything public on the forecast date?

- From 2020 the last archive copy before each results date was used. I followed the rule from the archive's list and got the same files and dates.
- Before 2020 the delay of 62 days is assumed. With 56 or 75 days the score is the same; with 85 days it is 8 of 17, 4.79.
- June 2026 rests on an assumed public date for May. The archive has no copy between 29 June and 29 October 2026. In earlier years May was up between 26 July and 2 August, so this is likely but unverified.
- Before 2020 today's file is used. No month before 2024 changed between the held copies, the first of which is from October 2019. Whether counts were changed before that cannot be checked.

## 4. Order of work

- Rules and scorer were committed at 18:37:30, the input tables at 18:45:33. The output folder was made at 18:45:41.
- `out_first.txt` and the score files are timed 18:46:10, the same second as the later checks. So the file kept is from a repeat run, not the first one. Scorer and inputs were committed and unchanged, so the content must be the same.
- The wording let through by masking and the seen June 2026 figure are disclosed. Without that half: 7 of 16, 4.93 v 5.69.
- Later variants were kept out of the verdict.

## 5. The points asked about

**Second school.** The annual texts support adding it: the New Kwun Tong school opened in the second half of 2019 and is counted in the fees. Leaving it out of the count gives 8 of 17, 5.21 v 5.67: still skip.

**Weights.**

| Change | Won | Miss | Verdict would be |
|---|---|---|---|
| Motorcycle part 0, 0.2, 0.6 or 1 | 8 of 17 each | 4.74 to 4.87 | Skip |
| Combined test 1 | 11 of 17 | 5.04 | Caution |
| Combined test 1.5 | 8 of 17 | 4.71 | Skip |
| Combined test 2.5 | 9 of 17 | 4.93 | Caution |
| Bus and lorry 1 | 9 of 17 | 4.67 | Caution |
| Bus and lorry 3 | 8 of 17 | 4.77 | Skip |
| Every test 1 | 9 of 17 | 5.55 | Skip (miss not 10% smaller) |

**Missing-month rule.** It was applied as frozen. One month less gives 10 of 17, 4.33, which would be caution. The scaled June month is not the problem: with the real June count, as if it were known, it is still 8 of 17, 4.60.

**June half of 2017.** Lost with 7.00% against 6.93%. The forecast was HK$127 thousand short of winning. A count 0.073% higher would do it: about 17 test parts out of 23,939 in January to May 2017. The count is read from today's file, so a tiny later correction could decide it. That cannot be checked. By the rule it is a loss.

## 6. Fragility

| Test | Won | Verdict would be |
|---|---|---|
| One or two more wins | 9 or 10 of 17 | Caution |
| One, two or three fewer wins | 7, 6, 5 of 17 | Skip |
| Fees per test from the last half only | 9 of 17, 4.38 v 5.67 | Caution |
| Without the second half of 2019 | 7 of 16, 4.92 v 5.34 | Skip |

About half of the reasonable changes give caution and half give skip. None gives a pass. For use it makes no difference: before 2020 the form won 4 of 12 with the same miss as its rival (5.57 v 5.61), and all the gain is in five half-years since 2024.

## 7. Sentences in results.md to correct

- The row "Combined tests count 1, not 2" is mislabelled. That run also cut buses and lorries to 1 and used today's file. Changing combined tests alone gives 11 of 17, 5.04, so the numbers shown still hold.
- "First output: `out_first.txt`" should say it is a repeat of the first run (point 4).
- "We won five of the six halves in which fees moved most" picks halves by what happened. Say so, or drop it.
- "Skip, one win short of caution" is right and should stay at the top.

## 8. Caveats that must be printed

- The skip rests on one half-year lost by 0.07 points, in a count that cannot be checked as first published.
- Small changes in the weights, set from general knowledge, move it between skip and caution, never to a pass.
- Public dates before October 2019 and for May 2026 are assumed.
