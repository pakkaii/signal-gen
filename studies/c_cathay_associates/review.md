# Review of the Cathay associates test

2 January 2027, by a reviewer who did not make the study. Scripts: `review.py`, output `out_review.txt`. No web or Quartr requests were made.

## Result

**I agree with "build with caution".** One sentence was too kind and is corrected in results.md: our miss is about a third smaller than the hardest simple forecast's, not half.

| 23 counted halves | Ours | Hardest simple forecast | Won | Last 8 | Grade |
|---|---|---|---|---|---|
| Share of the average half | 29.3% | 43.5% (study: 53.3%) | 13 (study: 18) | 3 (study: 4) | caution |
| Share of the half itself, with the floor | 32.7% | 48.1% | 13 | 3 | caution |

## What I rebuilt

- I wrote the scorer from `frozen_choices.json`. Cathay's line was read again from its 34 papers: no value or date differs. All 31 forecasts match.
- **The floor in the second measure was fixed before the score.** It is in the freeze commit 1103df5, and neither that file nor the scorer has changed since. With the floor at a tenth, a quarter, three quarters or all of the average half, the grade is still caution.
- **Why the first measure differs.** The frozen rules also name "the mean of the two hardest" forecasts. The study picked that pair separately for each measure. The pair picked on the second measure is harder on the first one too, but was not tried there.
- **2011 to 2016, unseen (12 halves):** caution. Our miss 26%, the hardest 40% and 45%, won 7 and 8.
- **Since 2024 (5 halves):** our miss 55% and 64%, the hardest 28% and 27%, won 2. Against plain "year ago" we won 3 of 5, with a miss of 55% against 159%. The hardest one is picked afterwards from over 300 on five halves, so luck flatters it.
- **Second halves only (from the study's own output):** no edge, 22.1% against 21.6%.

## Papers opened

- **Air China, 12 reports:** the yearly papers of March 2012, 2024, 2025 and 2026, the first-quarter papers of April 2014, 2024, 2025 and 2026, and the nine-month papers of October 2018, 2023, 2024 and 2025. Each figure is the profit to shareholders under Chinese rules, as used. For the nine papers from October 2023 on I also checked the date printed at the end. All 51 figures were found by script in the paper of their day.
- **Cathay, all 34 papers by script, with the passages on associates read:** row, stake and delay. The stakes used match the print. The newest one (12.85%, 9 June 2026) is rightly not used for January to June 2026.
- **The delay:** every one of the 34 papers says Air China is counted three months in arrears. The words "adjusted for significant events" stop after March 2022.
- **Does the line hold the same things?** The row is the same. Its contents are not quite: besides the changes named, Cathay's share of Air China Cargo fell from 49% to 34.78% (October 2019), 24% (September 2021) and about 21% (from December 2024). Now added to results.md.
- **Exchange rate:** averages rebuilt from the European Central Bank file. No difference.

## Simple forecasts nobody had named

I scored about 1,900 more: the year-ago half moved by Cathay's new stake, by oil one to three months earlier, or by Cathay's own last profit; the year-ago half shrunk by its past record; the single that had been best so far; uneven mixes of two; and equal mixes of three.

- **The word stays caution** with all of them in the pool. The hardest then misses 42.8% and 45.9%, and we win 13 and 15.
- One of them alone would give "skip": two thirds of the year-ago half, moved by oil. We beat it in only 11 of 23. It is not the hardest (49.8% and 58.4%), so it does not decide.
- **Cathay's own early words** cannot be scored. Of the 28 traffic notices and 6 other notices on disk, those of January 2023, July 2023 and July 2026 mention the associates' results, without a figure, and all come after our forecast day.
- **Air China's early profit notices** cover a whole delayed half only three times in the counted halves. They are the same signal about two weeks sooner, not a rival.
- **Not scored:** China Eastern's profit. The papers on disk start in 2014, too late for most of the 23 halves.

## How easily the word changes

- Leaving out each half in turn: caution 22 times, "worth building" once, never skip.
- Stake a half-year or a year earlier, Air China's part alone, cross-holding taken out, no currency, last-day currency: all caution.
- Others as in the last half only: skip. Averages of the last 2, 3, 6 or 8: caution, each with 12 wins.
- **Two more lost halves would make it skip.** That is a thin margin.

## Wording

- Small line (4% to 5% of today's profit): said plainly, in the verdict.
- Bookkeeping: said plainly, in the verdict.
- Edge gone since 2024: was only further down. Now in the corrections under the verdict.
- Permission for the Hong Kong exchange: stated, with the note that the tester has not seen it.

## Period figures in tracked files and unpushed commits

I searched the tracked files and all five unpushed commits of this folder for every half-year and yearly figure of the line and every Air China figure used. There is no table by period, and there are no forecasts or signed misses. What stands there:

- `results.md`, paragraph "The line is small today" (commit 82e67bc): the line and Cathay's profit for the full years 2018 and 2025.
- `results.md`, `input_notes.json` and, in part, `frozen_choices.json`: Cathay's stakes by date. These are holdings, not results.
- `input_notes.json` (4e112ac): in words, how the first half of 2012 was restated.

The owner may want the two yearly figures out before a push. I left them.

## Doubts

1. Freeze, inputs and first score lie within four minutes. The order of commits is right, but it cannot prove that nothing was looked at earlier. The study says so.
2. The remainder has grown since 2024, when we were too low by HK$105 million on average. An average of four halves follows such a change slowly.
3. Up to March 2014 the stake counts from the day Cathay printed it, not the day it changed. In 2010 it was 19.3% for a time, while 18.1% was used. Small.

Forecasts of a reported figure, not investment advice.
