# Independent review: Maxim Power

*27 December 2026. Numbers from `review.py`, printed in `out_review.txt`. No web page and no Quartr document was fetched: everything was on disk.*

## Verdict

**Disagree, narrowly: skip.** The score is worked out correctly, and against the 501 simple forecasts named beforehand it does read "build with caution". But those forecasts were not given a free step: the grid operator's published loss charge. With it, the hardest one misses by **9.3%** instead of 10.6%, and the frozen formula wins **8 of 17**. The bar asks for half.

- **Why the step must be given.** The owner's rule of 26 December 2026 (`DEEP_TEST_PROTOCOL.md`): give the simple forecasts "every free step first: published prices and rates". If a review finds one that was left out "and it changes the grade, the verdict changes". The loss factor and its quarterly correction are published rates, in print before the forecast day, and need no meter.
- **Why our formula does not get it.** The verdict is worked out on the formula fixed before the score, never on one picked afterwards. That is lopsided, but it is the written rule.
- **The study had this number and did not say so.** `out_check_loss.txt` prints "main, all 17: 8 of 17 (9.30)". `results.md` showed only the other comparison, where both sides get the step, and concluded that the loss step does not change the verdict.
- **Precedent:** Saga Furs went from 9 of 17 to 8 of 17 the same way and was recorded as skip.

**Doubts about my own finding.** It is as thin as the caution was.

- April to June 2026 and July to September 2026 are each lost by under 0.4 points.
- With the yearly factor but not the quarterly correction, it is 9 of 17: caution.
- Of the 25 hardest forecasts with the step, only 2 give skip, 22 give caution and 1 a pass.
- Leaving out any one of our nine losses brings caution back.

## Which simple forecasts count?

| Measured against | Its miss | We won | Last 8 | Word |
|---|---|---|---|---|
| Hardest single one | 11.8% | 11 | 5 | caution |
| Eight plain ones a person would name | 12.2% | 12 | 6 | passes, held at caution (one flipped win) |
| The same, plus two half-and-half mixes | 11.1% | 10 | 4 | caution |
| **All 501, as frozen** | **10.6%** | **9** | **3** | **caution; skip with one win flipped** |
| Hardest single, with the loss step | 13.0% | 12 | 6 | passes, held at caution |
| **All 501, with the loss step** | **9.3%** | **8** | **3** | **skip** |

Our miss is 7.7% throughout.

**The project's rules mean all 501.** The tester's brief asks for combinations to be named before the freeze, and the frozen file says the smallest average miss decides. Contact Energy (148 rivals) and Bathurst (56) were judged so. Wide searches were set aside elsewhere only when a reviewer built them after the score. It is harsh: a forecast chosen before each quarter by past record alone would have missed by 16.5%, and ours would have won 8 of 13. That is information only.

**A caution that hangs on one win.** The written rule holds a *pass* at caution when one flipped win breaks it. It does not turn a fragile caution into a skip. So without the loss step the right word would be caution, with the fragility stated, as the draft did.

## Rebuilt

- **Hours:** all 17 quarters from the raw files with my own reader. No hour is missing. The days of 23 and 25 hours are right. The two AESO reports agree on the price in all 39,096 hours compared.
- **Scores:** 501 rivals, both hardest ones, every win and miss match `out_first.txt`, old plant included.
- **Revenue:** all 17 figures opened in the saved releases, with the date in each text. Quarters add up to the printed years 2018, 2019, 2024 and 2025. The target is total revenue, must-run pay left in.

## Timing and revisions

- **Meter lag:** rows for 21 December were up on 27 December; an earlier scout found none for 25 December. So a lag of up to about 6 days, seen once, not at a quarter's end. Even with 14 days missing, the wins stay at 9 against the frozen rival.
- **Revisions can be partly bounded.** Today's rows equal the output printed 36 to 80 days after the quarter to about 1 MWh in 16 of 17 quarters; the other is 0.5% apart. Files for July to September 2025 and 2026 saved on 22 and 27 December are the same line for line. What AESO posted in the first weeks is not known. Shifting every meter sum by up to 2% either way leaves 8 or 9 wins against either rival, so noise this small can move the word both ways.

## The loss step

- **The claim holds:** 13 of 17 within 1.2%, seven of them within C$10,000. It cannot count.
- **Was it in print?** Yes, except for January to March 2019. AESO's own page says it could not publish the 2019 factors until 27 June 2019 and corrected them on 16 July. On 20 April 2019 only the 2018 list was out; using it moves that miss from +0.1% to -0.2%. The 2024 factors were posted on 2 October 2023, and later updates concerned other places. I did not see those first lists.
- **Is it fair to freeze now?** Yes, for quarters from October to December 2026 on. It has no fitted number. Its rivals should be all 501 with the same step, plus the frozen formula and "loss step + last must-run pay" as other forms of our own. Past quarters must not be counted.
- **On past quarters it would read caution** (12 of 17, 4 of the last 8), not a pass.
- **Misses since 2025 lean one way.** In four of the last seven quarters revenue was C$0.7m to C$2.5m above the sum. Expect the live forecast to be too low when must-run pay appears.

## What an investor could still learn

This paragraph promised more than the score shows. The meter did see the autumn 2025 stops. But the frozen formula **lost both** of those quarters to the hardest simple forecast, which knew only that a stop was planned from October and assumed four weeks. The meter and the price are also public to everyone the same week.

## Corrected in results.md (dated lines)

1. The loss step does change the verdict when the simple forecasts get it.
2. "Leaving out any one quarter keeps caution" holds only if the rival is not chosen again. Without October to December 2019 it is a skip.
3. AESO did not post the 2018 and 2019 factors ahead of the year.
4. April to June 2025: the release's table prints 21,416, the report of the same day 21,426. The year's total proves the second. No win changes.
5. The investor paragraph, as above.
6. The gaps between commits: 88 seconds from rules to company figures, 62 seconds from inputs to score. Reports, prices and seven months of meter rows were already on disk at the freeze. With nothing fitted this matters little for the formula, but the order rests on trust.

The seven figures seen before were stated openly.

## Privacy

Tracked files hold no hourly or monthly AESO figures, names, email addresses or private paths. AESO is named and "not an official version" is there. The tables are ignored by git.

## My own slips

I read `score.py` before writing my own version, so the rebuild is separate code but not a blind one. I chose the "eight plain ones" after seeing the study's list of scores.

Forecasts of a reported figure, not investment advice.
