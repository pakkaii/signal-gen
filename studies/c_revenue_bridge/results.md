# Known parts of next quarter's revenue: six groups (26 December 2026)

**Verdict: skip** (changed 26 December 2026). Working days are free to know. Once the simple forecast has them too, it misses by 2.70% against our 2.63%, and ours was closer in 83 of 161; caution needs a miss 10% smaller. See the [audit](../recheck_passes/findings/older_tests.md).

**First verdict: caution, and only just.** The pool misses by 2.63% against 2.96% for the hardest simple forecast, 11% less; the frozen rule asks for 10%. In the last eight quarters it is slightly worse than that rival (2.02% against 1.96%). The idea works as arithmetic, but a short formula with the same currency and calendar step does nearly as well. Independently reviewed on 26 December 2026 (`review.md`): the numbers reproduce, and the verdict stays caution at its lowest edge.

**Question.** When a quarter ends, exchange rates, the calendar and finished company purchases are all known. If only underlying growth is carried forward from last quarter, does revenue follow, some 27 days before the report?

**Groups:** Indutrade, Addtech, Lagercrantz (Nordic technical distributors), Securitas (guards), Loomis (cash transport), Randstad (staffing). 161 quarterly figures: 2016 to 2019, and 2024 to September 2026. No quarter from 2020 to 2023 is counted.

| Pool, average of six group averages | Our miss | Hardest rival (R3) | Won | Harder rival named in the task (R2) | Won |
|---|---|---|---|---|---|
| **All counted (161)** | **2.63%** | **2.96%** | **91 (57%)** | **4.76%** | **102 (63%)** |
| Outside 2020 to 2023 | the same | the same | the same | the same | the same |
| Last 8 quarters (48) | 2.02% | 1.96% | 23 (48%) | 5.04% | 35 (73%) |
| 2016 to 2019 (95) | 2.82% | 3.29% | 58 | 4.52% | 55 |
| 2024 on (66) | 2.36% | 2.49% | 33 | 5.12% | 47 |

- **R2** = year ago x last quarter's organic growth x currency. It ignores purchases, which is why it is weak for groups that buy a business every month.
- **R3** = the same with last quarter's printed purchase effect added. We put it in before scoring.
- **Seen beforehand:** no counted quarter, so there is no separate score.

| Group | Our miss | R3 | Won | R2 | Won | Lead, middle (shortest) |
|---|---|---|---|---|---|---|
| Indutrade | 2.97% | 4.15% | 21 of 27 | 5.53% | 19 | 25 days (15) |
| Loomis | 1.61% | 2.16% | 17 of 27 | 2.27% | 17 | 32 (24) |
| Addtech | 3.74% | 4.24% | 15 of 26 | 7.75% | 20 | 27 (12) |
| Securitas | 2.03% | 2.13% | 14 of 27 | **1.61%** | 10 | 34 (23) |
| Randstad | 1.83% | 1.94% | 13 of 27 | 2.56% | 15 | 24 (21) |
| Lagercrantz | 3.61% | **3.14%** | 11 of 27 | 8.86% | 21 | 25 (17) |

Other simple forecasts, pool miss: year ago x last total growth 3.58%; last quarter 4.27%; year ago 7.63%.

**Rule check.** Worth building needed 70% of quarters won: failed (57%). Caution needed, against both rivals, a miss at least 10% smaller (11% and 45%), half the quarters won (57% and 63%) and most groups beaten on their own (4 and 5 of 6): passed.

Forecasts of a reported figure, not investment advice.

## The method

**Revenue = same quarter a year ago x underlying growth x working days x currency + purchases by name.**

- **Underlying growth:** last quarter's printed organic growth, cleaned of its own calendar effect.
- **Working days:** public holidays by country, weighted by sales. Full effect for Randstad, half for the distributors, leap days only for guards and cash transport.
- **Currency:** quarter averages of European Central Bank daily rates, weighted by the last printed yearly sales by country.
- **Purchases:** each deal's printed yearly sales x (days owned now less days owned a year ago) / 365, only for deals in print by last quarter's report.

Nothing is fitted. Four versions were tried, all frozen beforehand; only the first decides.

| Version | Miss |
|---|---|
| **Main** | **2.63%** |
| No working days | 2.87% |
| No purchases | 4.72% |
| Every deal finished by quarter end | 2.56% |

**The way the groups were chosen** (written down first): the queue's list in its order, kept if reports run from 2015, growth, currency and purchases can be read, and the company gives no currency number for the next quarter. Assa Abloy fell out on the last point. At most five with one home currency.

## What each part brings

- **Currency alone:** year ago x currency misses by 6.90% against 7.63% for year ago (100 of 161 won). On top of organic growth: 4.76% against 5.60%. Inside our formula: 2.63% against 3.60%.
- **Working days:** 2.87% to 2.63%. This is most of our edge over R3.
- **Purchases by name:** only 3% better than R3's shortcut of repeating last quarter's purchase effect. **Give R3 the same calendar step and it misses by 2.70% against our 2.63%** (82 of 161 won; last eight quarters 1.96% against 2.02%, so R3 is ahead). Collecting some 300 deals by hand was hardly worth it.

## One unusual period

- Leaving out any one calendar quarter keeps the gap between 9% and 12%. Without April to June 2017 (Easter) it is 9.2%, and the verdict would be skip.
- **Correction, 26 December 2026 (review):** that is not the only one. Under the whole rule 15 of the 27 quarters, left out one at a time, give skip: three because the gap falls below 10%, twelve because Securitas (won 14 of 27) becomes a tie and only 3 of 6 groups are beaten.
- Without Indutrade the gap is 5.8%, also a skip. **Correction, 26 December 2026 (review):** without Loomis it is 9.1%, a skip too.
- Redrawing the 27 calendar quarters at random gives a gap between 5% and 17% in nine cases of ten. It is below 10% in 39% of the draws, so the word "caution" is close to a coin toss. (**Correction, 26 December 2026, review:** that counts the 10% test only. Under the whole rule 59% of the draws give skip.) That we beat R3 at all is fairly safe over the whole period, not in the recent part.

## Doubts

1. **The main one: most of this is known arithmetic, and the rest is the part nobody can compute.** Organic growth changes by 1 to 5 points from one quarter to the next, about the size of our miss.
2. **Five of six groups report in Swedish kronor** and three are the same trade. One quarter is one currency event, so 161 results are nearer 27.
3. **Securitas and Loomis: our currency estimate is too high,** by 1.6 and 1.2 points of sales on average (worst: 4.8 points, Securitas January to March 2016). The likely reason is Argentina and Turkey, whose falling currencies are counted as euro or dollar under the frozen rule. We lean 1.9% and 1.0% too high there. A better treatment would be a new test.
4. **Rounded and rough inputs.** The distributors print growth in whole percents. Lagercrantz's country shares are read from chart labels. Loomis printed only Sweden, USA and the rest before 2022; we took the rest as euro.
5. **Businesses sold without printed yearly sales are not counted.** Our purchase effect for Lagercrantz in 2016 is 6 to 7 points above the printed one, probably for that reason (a software business sold early that year).
6. **Print dates of yearly sales tables are assumed** (30 April, or 31 July for March year ends), not read.

## Live forecast, October to December 2026

Made on 26 December 2026 with rates up to 22 December. To be run again on 1 January 2027 with `live.py`; that is the date the rule asks for.

| Group | Forecast | R3 | A year ago | Report last year |
|---|---|---|---|---|
| Indutrade | SEK 9,410m | 9,598 | 8,226 | 29 January (Quartr lists 27 January 2027) |
| Lagercrantz | SEK 3,540m | 3,571 | 2,854 | 6 February |
| Loomis | SEK 8,954m | 8,703 | 7,711 | 4 February |
| Securitas | SEK 39,704m | 39,660 | 38,422 | 4 February |
| Addtech | SEK 6,310m | 6,130 | 5,556 | 5 February |
| Randstad | EUR 6,192m | 6,141 | 5,817 | 11 February |

Loomis includes Hermes in Peru, bought on 5 October 2026 (about SEK 290m in the quarter). That is the clearest test of purchases by name against R3.

## Order, sources, rules broken

- **Order:** rules, group list, calendar and scorer (67ce31f), inputs group by group (87d5218 to 0151791), one run, unchanged (`out_first.txt`, b17ed01). Later looks are in `checks.py` and `out_checks.txt`.
- **Changes after the freeze and before the first score** are in `frozen_amendment.json`: small repairs to the scorer, and how unclear labels and dates were read.
- **Sources:** company reports through Quartr, a link for every value in `figures.csv`, `weights.csv` and `deals.csv` (owner's standing permission for companies' own past figures). Exchange rates: European Central Bank, file already in the project. No other website was used.
- **Quartr calls:** all six groups' quarterly figures were complete at about 245 calls, inside the frozen limit of 260. Deals and dates took the total to about 265.
- **Rules broken:** two Quartr calls were once sent in one message, before the freeze. The last input commit and the first score are one second apart, against the project's advice, so the clock cannot show a pause between them. An input reading that departed from the frozen text ("other countries" as half euro) stood in one commit and was taken back before any score.
- **Correction, 26 December 2026 (review):** two readings in the final inputs still depart from the frozen text. Loomis's "other countries" are euro, not US dollar; in dollars alone the gap is 9.9%, a skip. Deals are cut by print date, not by the first day owned as the frozen text says; the frozen cut alone gives 13.1%. With both frozen readings the gap is 11.9%, still caution.

**Commit names quoted here may have changed on 26 December 2026:** see [the list](../COMMIT_NAMES_2026-12-26.md).
