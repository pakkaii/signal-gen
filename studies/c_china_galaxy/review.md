# Independent review: China Galaxy, 28 December 2026

**I disagree with "build with caution". My verdict: skip.** The sums are right. The bar was too low: harder simple forecasts were missing from the list.

Own code: `review.py`, output `out_review.txt`. All rivals below were found after the score.

## What I rebuilt
- **Score:** the same. 13 of 22 won, 4 of the last 8, 8.2% against 12.5%.
- **Turnover, all 24 quarters, from the 1,471 saved pages:** the same totals. A shares of Shanghai and Shenzhen only. 1,457 trading days have their own date for both exchanges. The 14 closed days repeat an older date and are not counted. No day is counted twice.
- **Reported figures:** opened nine results reports and all five early profit notices. All figures agree. Release dates of 14 documents match the exchange's own list of notices; the others rest on the date in the link. The first half of 2018, read by eye from a scan, equals nine months less third quarter in a later report.
- **Order:** rules, inputs, totals and score have separate commits in that order.

## Why it drops to skip
1. **A mix our brief asks for was not named:** half the company's early profit notice, half the average of the last three quarters with market value; where there is no notice, that average alone. The brief of 28 December (points 1 and 2) asks for such mixes and for both ways of measuring a miss, the lower verdict counting. That brief is younger than this study's rules. But the older one (round 8, points 4 and 12) already asked for named forecasts to be combined, and for the three-quarter average as a fallback. That was not done.
2. **East Money, a broker that reports earlier, was not named.** Its report was out in time in 10 of the 11 quarters since 2024. "Galaxy's last quarter x East Money's change in revenue" beat our formula in 7 of those 10.

| Harder forecast | Won by us | Last 8 | Miss as share of the quarter | Miss as share of the average quarter | Word |
|---|---|---|---|---|---|
| The mix | 12 of 22 | 3 | 8.2% against 9.2% | 8.9% against 8.0% | caution / skip |
| East Money, else mean of last quarter and year ago with market value and trading days | 12 of 22 | 3 | 8.2% against 8.9% | 8.9% against 8.1% | skip / skip |
| East Money alone, its 10 quarters | 3 of 10 | 3 | 8.0% against 5.0% | 11.5% against 7.3% | skip / skip |

- On the study's own measure alone, the mix leaves "caution" by a hair (8.23% against a limit of 8.24%), and it falls to skip in 12 of 22 cases when one quarter is left out. As a share of the average quarter it is skip in all 22.
- With the average of four quarters in the mix instead of three: also skip (8.9% against 9.4%).
- **Doubt:** I tried many mixes, and the best of many looks better than it is. The mix works from five notices, and October to December 2024 helps it most. East Money does not depend on that.
- Its revenue also holds interest and fund sales. The figures came through Quartr and stay in `data/`.

## The other questions
- **"Without 2024 Q3 it would be worth building":** right by the rule, but it misled. Leaving that quarter out swaps the hardest forecast by a hair (13.03% for the mean of last quarter and a year ago, 13.09% for the three-quarter average). Wins go from 13 to 15 for that reason alone. Against the same rival it is 13 of 21: caution. Correction line added.
- **Market value:** a published price, so a free step for the rivals (RULES.md). Rightly used.
- **Averages of two, five and eight quarters, the last day's market value, a falling fee trend:** none is harder than the recorded one by itself (best: two quarters, 13.0%).
- **Futures broker from 2018:** it does break one step, into January to March 2018. With the 2017 inputs raised by its 8.2% share, that miss falls from 8.3% to 0.8% and becomes a win: 14 of 22, 7.9% against 13.1%, still caution against the recorded rival. It does not rescue the verdict.
- **Git:** no day table, no personal details, no local paths. Only quarterly totals are published.
- **Quartr calls:** 5, one at a time (company search, list of reports, revenue by quarter, reports for 2026 Q3 and 2025 Q1).

## What is left
Fees do follow turnover: ours beats "last quarter unchanged" in 16 of 22. But simple free forecasts do as well, and lately better. Half our formula and half last quarter does not beat the mix clearly either (13 of 22).
