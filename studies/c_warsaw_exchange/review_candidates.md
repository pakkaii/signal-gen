# Reviewer's list of missing simple forecasts, written before any of them is scored

*28 December 2026. I have read the tester's code, scores and results. None of the forecasts below has been worked out by me, and none is in `score.py` or `checks.py`.*

## Rules I hold myself to

1. **A forecast added here can lower a verdict. It can never raise one.**
2. The verdict is the fixed main formula against the hardest forecast that does not use the signal. If a natural forecast from list 1 gives a lower word than the tester's hardest, the lower word stands.
3. Everything is scored on the 23 counted quarters fixed in `frozen_choices.json`.

## What counts as the signal here

**The value of shares traded in the quarter that is being forecast is the signal. The share index and the number of trading days are free.**

- Point 3 of `TEST_BRIEF_R11.md`, written before this test, says so in words: "money traded on an exchange, is a signal". The owner's decision in `RULES.md` speaks of a published *price*.
- The Hong Kong exchange test (`c_hkex`) had the exchange's own turnover as its signal and compared it with plain forecasts without turnover. A price-only index step was not offered there; it is here, so this test is the harder one.
- Deutsche Boerse and Japan Securities Finance were only ever listed as ideas. No test of either exists in this project, so they set no precedent.
- **The other reading is shown too.** Others also print Warsaw's turnover every day. If it were free, the plainest use of it (last quarter x turnover growth, one for one) would be the rival. That is the tester's A1, already scored, and I saw its result (2.3%, our formula closer in 8 of 23): skip. I will print this beside the verdict.

## List 1: forecasts without this quarter's trading (can lower the verdict)

Shares. "Days x index" means trading days times the average level of the WIG index, both against the base quarter; "0.75" means three quarters of the move.

1. Last quarter x change in the index at the END of the quarter; same x days; each whole and 0.75.
2. Year ago x days x index; whole and 0.75.
3. Half last quarter, half year ago, each x days x index at 0.75.
4. Average of the last 2, 3 and 4 quarters, each first moved by days x index; whole and 0.75.
5. Last quarter x usual season x index; whole and 0.75.
6. Last quarter x days x index with the fraction learned from earlier quarters only.
7. **The pace of the last month before the quarter.** Trading per day in the final month of the previous quarter against that quarter's average. It is turnover, but it was in print before the quarter began, so it says nothing about the quarter itself. Last quarter x this ratio x days; the same x index from that quarter's end; half of this pace step; and at 0.75.
8. The middle one of: last quarter x days x index, year ago x days x index, average of the last 4.

Commodities (already skip, so these can only confirm it): 7 in MWh, line by line; average of the last 2; middle of last quarter, year ago and average of 4.

## List 2: forecasts that use part of this quarter's trading (second grade only)

9. First two months only, x days: last quarter x (trading per day in months 1 and 2 / last quarter's), whole and 0.75. Months 1 and 2 are the quarter less its last month.
10. Last month of the quarter only, the same way.
11. All trading, blocks included, only from the "total" row that others also print.

## Named, but not on disk

- Turnover of other exchanges (Vienna, Prague, Frankfurt, Euronext). It is money traded elsewhere, a fair rival, and no file is here.
- The daily index. Only quarter-end levels are in the files, so "average level" is the mean of two points. A true average might be a little harder.
- Price swings (volatility), which drive trading. Not on disk.
- **Announced fee cuts.** The two fee decisions on disk (1616/2025 and 473/2026) set the *listing* fees of exchange-traded funds to zero. Neither touches the fee on share trading. The decision said to do that (1617/2025) never arrived. So the free step is "no known change" and this rival equals last quarter.
