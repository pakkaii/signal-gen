# Independent review: Hoa Phat, quarterly revenue from tonnes sold (2 January 2027)

**Agree. The word is skip.** I did not make this study. I rebuilt the score with my own script (`review.py`, output `out_review.txt`), from the frozen files and the local tables.

## The score, rebuilt

| 14 quarters, none from 2020 to 2023 | Share of the average quarter | Share of the quarter itself |
|---|---|---|
| Our average miss | 7.9% | 7.5% |
| Hardest of the 191 simple forecasts | 7.9% (last quarter x half the steel price change) | 6.7% (half last quarter, half average of the last two, x the same) |
| Won, and last 8 | 7 of 14, 4 | 8 of 14, 4 |
| With one input put right (below) | 7.9%, won 6, last 8: 3 | 7.5%, won 7, last 8: 3 |
| Word | skip | skip |

- Every number in `out_first.txt` that I rebuilt agrees. The tester's scorer still prints the same file, and the five input fingerprints match.
- Each measure's hardest forecast, tried on the other measure, also gives skip.
- Without the six quarters seen on both sides (8 left): 6.4% against 5.1%, and 6.0% against 6.3%, 4 won each time. Too few to judge.

## Is skip safe?

Yes. "Caution" needs a miss at least 10% smaller than the hardest. Ours is 1% smaller on one measure and 12% larger on the other.

- **Only one input breaks a frozen rule.** For April to June 2019 the tester subtracted two rounded totals. The frozen order puts the sum of the three months first, and all three were in print by the notice. The two differ by less than 2%. Put right, it costs the idea one win on each measure.
- **Five other readings of the inputs (this one included), in all 32 mixes:** never better than skip on the share of the quarter itself (at best a miss 5% smaller). Two mixes reach caution on the other measure. The lower word counts.
- **One quarter left out, with the input put right:** skip every time, on both measures.
- **Half the change in tonnes** would give caution, but it was tried after the score. It cannot raise the word.

## The steel price given to the rivals

Fair. The steel and iron ore steps, in full and by half, are named in the freeze (2388575), before the inputs (f2ece67) and the score (a7c3dca). Readings printed after the quarter's end are left out. The step does not decide the word: without any price, last quarter simply repeated misses by 8.3% and 6.8%, and our formula wins 6 of 14 against it. That is skip too.

## Pages opened

I opened all 23 saved news pages in the study folder, the 13 notices the scout had saved, and the saved news lists. Of the long pages I read only the first part, where the figures stand.

- **Whole quarter:** yes for all 14, stated or worked out from months or running totals.
- **Same products:** construction steel only up to 2019; billet sold separately is named apart and stays out. From 2025 every notice uses one total: construction steel, high-quality steel, hot-rolled coil and billet. No forecast crosses the two groups.
- **Revenue:** group revenue before deductions, as first printed in the company's news. Quartr's revenue for January to March 2026 agrees with it. For July to September 2026 Quartr shows a slightly lower figure, which looks like revenue after deductions. One doubt: for October to December 2019 the news figure is lower than the year's rounded total less the first three quarters. Using the latter does not change the word.
- **Days:** all 14 notices came at least 5 days before revenue, and the quarter before was always in print.
- **Count of 14:** right under the frozen rule. January to March 2026 meets the five days exactly but falls to the first-quarter rule, also frozen. The tester shows it changes nothing.
- **Left-out quarters:** by the rule, with one gap. The lists from 1 November to 27 December 2016 were never read, so "never given" in the freeze is too strong for nine months of 2016. With tonnes worked back from later prints, the two quarters concerned leave the word at skip.

## Mistakes corrected in results.md

1. April to June 2019: the tonnes should be the sum of the three months.
2. Nine months of 2016: "not found", since two months of lists were not read.

## Where private figures stand

| Place | What |
|---|---|
| Commit 2388575, `requests_log.csv` (cleaned) | 12 news addresses with their titles. Seven hold tonnes, one more a growth rate. Taken out of the file in a69265d, and of the history before publishing. |
| `results.md` and `checks.txt`, commit 7fae9c7 (cleaned) | Borderline: the lines that add January to March 2026. Set beside the 14-quarter averages, they let a reader work out roughly how large that one miss was, without its sign. Taken out before publishing. |
| `../idea_scout/stockpile_round2_2026-12-24.csv`, line 59 (already pushed) | Tonnes for July to September 2026, quoted from the press, and a press address with tonnes in it. Not from Hoa Phat's pages, but the same figures. |

The other tracked files of this folder hold no tonnes, forecasts or signed misses by quarter. The history was cleaned afterwards, on 2 January 2027, before any push.

## Doubts that remain

- Tonnes from 2025 are rounded to 0.1 million, so a quarter can be off by up to 2%. Several revenue figures are rounded too.
- The accounts were not opened, because the file server refused.
- The news was fetched before the freeze. That its digits were hidden rests on the tester's word and on the scripts, which do hide them.
- The freeze, inputs and score lie within six minutes, so the time stamps prove the order but little else.

## Slips of this review

- My first Quartr call went out beside another command, not alone as asked. It was answered normally. I made 2 calls in all.
- No other web request was made.
