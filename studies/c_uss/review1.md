# Independent review: USS auto-auction sales from its monthly car counts

**Verdict: build with caution, close to worth building.** The result meets every frozen bar. The cap in the frozen rules (all of the last 8 quarters were seen first) sets the final verdict. No error found.

## Rebuild
`review1.py` rebuilds every forecast from the extraction files with separate code. No mismatches in 47 quarters.

| | Wins | Average miss | Hardest simple forecast |
|---|---|---|---|
| Outside 2020-23 | 25 of 31 | 0.92% | 2.81% |
| Last 8 (all seen) | 7 of 8 | 1.03% | 2.54% |
| 2015-2019 | 16 of 20 | 0.86% | 3.07% |

The code follows the frozen rules. Last quarter's results were out at least 56 days before every forecast date. The last count was out by day 10 wherever a date exists; 2015Q1 has none, and it is a loss.

## Source figures
All agree with the extraction files; no corrections.
- **2013Q1-2016Q1 fees:** all 42 running totals read again by position on the page. Yearly ones match the printed table ([example](https://www.ussnet.co.jp/en/ir/item/2Q%20FY3-2016%20Consolidated%20Results%20of%20Operations.pdf)).
- **Sales for those quarters:** all 14 Japanese reports ([example](https://www.ussnet.co.jp/ir/item/2q_20151109.pdf)).
- **2016Q2-2026Q3:** all 42 quarters' sales and fees, including [2017Q4](https://www.ussnet.co.jp/en/ir/item/3Q%20FY3-2018%20Consolidated%20Results%20of%20Operations.pdf), [2024Q2](https://www.ussnet.co.jp/en/ir/item/explanation2025_1q.pdf), [2025Q3](https://www.ussnet.co.jp/en/ir/item/explanation2026_2q.pdf) and [2026Q2](https://www.ussnet.co.jp/en/ir/item/260804_3.pdf).
- **Counts:** the quarterly notices show our quarter totals for 2014Q4 to 2026Q3 (the first four as year-ago figures). Earlier counts were not re-read.

**Outside customers:** used on both sides throughout. The three fee lines plus "Other" add up to outside-customer sales, within rounding, in every table. So fee totals are after group eliminations; only per-car fees are before. The target is the segment figure USS stated on the day. It is about 79% of group sales, which USS headlines.

## Was the figure given away early?
No notice found gives segment sales or fees before results. One comes close: on [6 May 2021](https://www.ussnet.co.jp/en/ir/item/210506.pdf), five days before results, USS revised group sales for the year just ended to 74,874 million yen. That covers 2021Q1, outside the headline, and came after the forecast date. After 2017 only the English news lists were checked.

**How much is left to forecast?** Little. USS itself publishes the counts, and last quarter's fee per car does most of the rest. What remains is fee changes and "other" sales, worth about 0.9% on average and up to 3%. That is not "given away" under the protocol, but anyone can do the same sum.

## Weak points
1. **April-June is poor lately.** The forecast won only 1 of the last 5 (2022-2026) and was low in all five, by 2.1% to 2.7% in 2024-2026. Off-site buyer fees rose in April 2024 and April 2025. In 2026 the miss came from "other", where USS changed a membership fee.
2. **It runs low generally:** 21 of 31 quarters, by 0.5% on average.
3. **The JAA/HAA Kobe purchase bends the comparison for longer than the test removes.** The simple forecast missed by 9.6% in 2017Q4 and 11.4% in 2018Q4. Without 2017Q4-2018Q4: 20 of 26, and 11 of 15 (73%) for 2015-2019, barely over the bar.
4. **Against whichever simple forecast was closest each quarter (hindsight):** 21 of 31 (68%), and 13 of 20 in 2015-2019. Miss 0.92% against 1.85%.
5. **2015-2019 was not wholly unseen:** sales for 2016Q4-2018Q4 had been viewed, though not scored.

## What holds up
- No win is under 0.3 points; two are under 0.5 (2018Q2, 2025Q3). Failing would take four flips.
- Day 20 gives the same record; the shortest lead falls from 23 to 13 days.
- Without 2017Q3-Q4: 23 of 29.
- Against last quarter 27 of 31, year ago 29, two-year average 30.
- Random error of 5% in "other" (it really moves 4.3% a quarter): still passes in 96% of trials. At 10%: 28%.

**The fee split matters.** Last quarter's sales times growth in cars sold wins only 18 of 31 (miss 2.16%). Year-ago sales times yearly growth in cars sold wins 22 of 31, but misses by 2.20% and wins only 12 of 20 in 2015-2019. The split more than halves the miss.

## Next
Score the next four quarters fresh. April-June 2027 is the real test.
