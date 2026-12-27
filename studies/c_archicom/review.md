# Independent review: Archicom, revenue from its own count of flats handed over

*28 December 2026. Numbers from `review.py`, printed in `out_review.txt`. Nothing was downloaded and Quartr was not used.*

## Verdict

**Worth building.** I agree with the word, against a harder simple forecast than the test had named. It is fragile.

**Why, in two sentences.** Archicom prints how many flats it handed over 41 to 94 days before its results, and a flat only becomes revenue when it is handed over. Using that count our fixed formula missed by 12.9% on average, while the best simple forecast without it missed by 38.1%.

| Share of the average quarter | Hardest forecast | Our miss | Its miss | Won | Last 8 | Word |
|---|---|---|---|---|---|---|
| 37 forecasts frozen first | half target, half average of last 4 | 12.9% | 43.9% | 18 of 21 | 7 | worth building |
| First score, with the 17 on plans | half plan or target, half average of last 4 | 12.9% | 43.7% | 17 of 21 | 6 | worth building |
| The same, one input corrected | the same | 12.9% | 43.5% | 17 of 21 | 6 | worth building |
| **Grade A, the verdict:** with my 37 | **half target, half average of last 8** | **12.9%** | **38.1%** | **16 of 21** | **7** | **worth building** |
| Grade B, beside it | our formula with Echo's flats left in | 12.9% | 24.3% | 7 of 21, ten exact ties | 6 | skip |

**How much is bookkeeping: nearly all.** Our forecast explains 95% of the ups and downs of revenue, own flats alone 69%, the best simple forecast 38%. What is left to forecast is revenue per flat. Brokers do the same sum. Only 9 of 21 forecasts were within 10%, 16 within 20%.

## Which measure decides?

**Both, and the lower grade stands.** `c_polish_flats/frozen_choices.json` says so, and this study copied it word for word. As a share of the quarter itself the hardest forecast is the middle value of the last eight quarters: 17.2% against 68.0%, 18 of 21, last eight 7. Same word. The share of the average quarter is the stricter one here.

## How thin is it?

I committed my list and the way of judging (`review_candidates.md`, 3067138) before scoring. By then I had read the draft, and the tester had already scored six of my forms, so the choice was not blind.

- **The average of the last six quarters was on the frozen list.** Alone it would give caution (44.2%, 14 of 21). The rule takes the smallest miss, so it does not decide. In the first score it was half a point away.
- **On the first list three others stood within a point of the hardest:** half target with the last four (18 of 21), the average of the last eight (17) and the average of the last six (14). Only the last gives caution.
- **On the full list nothing is within one point of the hardest.** Next come flats sold 4 to 11 quarters before (39.2%, 19 of 21) and half target with the last six (39.4%, 15 of 21, which the one-flip rule turns into caution).
- **Seven of all 91 forecasts would give caution as judge.** All but one of them use the six-quarter average. None gives skip. The fewest wins are 14 of 21.
- **So the word depends on which of several close averages comes first. The size of the gain does not:** our miss is a third of the smallest.

**What I added:** target or plan mixed with averages of two to eight quarters, averages with the free flat-price step, the usual share of each quarter, a plain quarter of the target, flats sold one to three years earlier, longer averages and middle values. **Missing:** flats under construction due for completion. No saved paper gives them by quarter.

## One flipped win, and quarters left out

| | Result |
|---|---|
| One win fewer | 15 of 21 and 6 of the last 8: still a pass (first list: 16 and 5) |
| Two wins fewer | caution |
| Any one quarter left out, first list | caution without the last quarter of 2025 only (13 of 20 against the six-quarter average) |
| Any one quarter left out, full list | no change |
| Any two left out | caution in 24 of 210 pairs (first list), 108 of 210 (full list) |
| Without the second quarter of 2024 and the first of 2025, our two worst | caution, 14 of 19 |
| First count instead of the corrected one | caution, 15 of 21 |
| Without the 2025 land sale and the four quarters after it | worth building, 15 of 16 |

**Same treatment as Develia?** Develia fell for two reasons: one flipped win undid it, and a required forecast had been left out that was harder and won too often. Neither holds here. The rule gives Lokum's and Atal's word, with much less room.

## Echo's flats

- **The split is printed in the same notice** in all 11 counted quarters since 2024, and in both notices of late 2023. The 2017 to 2019 notices have no such flats.
- **It was fixed first:** commit 3c48fa1, pushed at 23:51:14, 20 minutes before the inputs were committed. The tester had read a checker's note with own and total counts, so it was not blind. The reason is sound: those flats never enter Archicom's revenue.
- **With all flats left in: caution** (12 of 21, 24.3%, last eight 4). The choice makes the pass.

## Quarters nobody had seen

Only 8. Against the hardest forecast for those eight we won 5 (6 by the other measure). Against the hardest of all 21 we won 4, with two losses by half a point or less. Since 2024 we won 10 of 11, and all of those had been partly seen. The formula has no fitted number and came from another study, which limits the harm.

The tester's count of 8 holds: their listing script hides the 2019 half-year and nine-month growth rates.

## What I checked

1. **Score rebuilt with my own code.** 37 forecasts and all 54 simple forecasts (1,998 numbers): no difference.
2. **Notices:** I read every notice with a count, 2017 to October 2026, by eye. All 21 counted ones agree with the table, and so do the split and the corrected count of October 2018.
3. **Revenue:** 24 running totals and 4 growth rates read by eye in papers on disk. None differs. Quarters are running totals less earlier ones.
4. **Timing:** the exchange's own time stamp gives the day used in all 21. The earliest gap is 41 days. No figure in any base was printed later than the notice.
5. **Order:** rules 23:36:11 (local time), inputs 00:11:40, first score 00:13:07, draft 00:14:40. The scorer changed once, to add the 17 forecasts on plans. All 79 fingerprints fit today's files.

## Mistakes found

1. **The company's own target for 2025.** On 30 May 2025 it said 62% of the 2,400 planned flats were its own. The test estimated that share instead. Only the second quarter of 2025 changes; no wins move.
2. **"All other named guesses give worth building"** overlooked the one-flip rule. Two more would be held at caution.
3. **The harder mixes were called possible grounds for caution but not judged.** Judged by the rule, the hardest gives worth building.

`results.md` is corrected for all three.

## Before anything is pushed

- **`out_first.txt` gave away recent revenue by quarter.** Its last line lists averages of the last 2, 3, 4, 5, 6 and 8 quarters, from which at least six quarters can be worked back. I moved it to `data/` and committed `out_first_public.txt`, the same without that line. Two brokers' averages typed in `checks.py` moved to `data/` too; its output is unchanged.
- **The old versions were in two local commits,** 83431f3 and 2fa4b88, never on the remote. On 28 December 2026 the main session rewrote them before the push, so the figures are in no published version. Commit ids in this folder are the new ones.
- No other committed file holds a table of flats or revenue. `results.md` states a few single counts.

## Could not be confirmed

- Company slides on Quartr: own flats printed with results, the quarterly plans, the 2026 target, the brokers' averages and the results date in March 2027.
- The second and third quarters of 2018 and the first three of 2024 one by one. Their totals fit.
- That the revenue table was not looked at before the freeze.
- What else is in revenue. In the first quarter of 2025 other income was most of it.

Forecasts of a reported figure, not investment advice.
