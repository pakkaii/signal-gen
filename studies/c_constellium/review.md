# Independent review: Constellium metal price lag (26 December 2026)

**Agree: build with caution.** The numbers reproduce exactly and the frozen bar is met. **The whole case rests on 2025 and 2026.** Without those seven quarters the word is skip: miss 8.1m against 7.5m, closer in 8 of 17.

Numbers are in `out_review.txt`, made by `review.py` (own code, written from the frozen rules). Each comparison below gives our miss, the rival's miss, and the quarters where we were closer.

## Rebuild
- All 40 quarters match `out_first.txt` within rounding: main, no duty, month older and the price rule.
- Counted quarters: 8.4m against 16.8m, 15 of 24. Last 8: 7 of 8. Sign right in 22 of 24, direction in 23 of 24.

## Does the currency change decide it? No
| Way of counting | Our miss | Price rule | Closer |
|---|---|---|---|
| As reported | 8.4m | 16.8m | 15 of 24 |
| Share of revenue | 0.50% | 0.83% | 15 of 24 |
| All in euros | 8.0m | 16.6m | 16 of 24 |
| All in dollars | 9.0m | 16.5m | 14 of 24 |

Misses per tonne give the same word. In every version the word without 2025 and 2026 is skip. The 16 euro quarters alone are a tie (7.9m against 7.8m, 8 of 16). The dollar quarters are also the wild ones, which is why they look good.

## By era
| Era | Our miss | Price rule | Closer |
|---|---|---|---|
| October 2016 to December 2019 | 7.0m | 5.9m | 7 of 13 |
| 2024 | 11.8m | 12.8m | 1 of 4 |
| 2025 and 2026 | 9.0m | 39.6m | 7 of 7 |

No single quarter changes the word. The five best quarters must go before it turns to skip. In the 18 quarters not seen beforehand, the money view just holds (7.9m against 9.2m, 9 of 18). The share view does not: 61% against 63% is less than 10% better.

## Harder rivals (made after the freeze)
- **Lag and slope learned from earlier quarters only:** 17.0m, we are closer in 17 of 24. On the dollar price: 14.9m, 13 of 24.
- **Hardest found, with the look-back length learned too:** 13.1m, 14 of 24. We are still 36% better, so the word stays.
- **Flat stock ages:** two months for every quarter gives 10.0m, and is closer than ours in 11 of 24. A flat age learned from earlier quarters also gives 10.0m, closer in 8. **The company's own stock days add about 1.6m.** Most of the gain credited to them came from the shape of the formula.

## The duty
**The choice was reasonable without knowing the outcome, but nothing in the earlier record supported it.** The law and its dates were in print. The company talked about the jump in the US premium [on 20 February 2025](https://web.quartr.com/m/sources/s221884675330668980555), in an analyst's question. But in 2018 and 2019 the duty made our forecast worse (5.5m against 4.7m).
- **Without it:** 12.5m against 16.8m, 14 of 24. The word is still caution against the frozen rival, but skip against the hardest later one (13.1m).
- **Wins it decides:** April to June 2025 and July to September 2025 are won only with it. April to June 2018 is won only without it.
- **Where the money comes from:** it cuts the misses of April to December 2025 by 33m, 29m and 19m, and April to June 2026 by 21m.
- **Half the duty, or the signing day instead of the start day:** still caution.

## Sources checked
- **The line, tonnes, cost of sales and stock:** all 24 counted quarters re-read in the saved releases. No mismatch. Signs are right: the releases of 2024 on state the direction in words, and the older tables take a gain out.
- **First prints:** the later corrected values (such as +39 for January to March 2025, first printed as +46) were rightly not used.
- **Release dates:** all 40 found on the releases.
- **US shares:** the five read from a later report are unchanged in the reports of their own years: [2016](https://web.quartr.com/m/sources/s64436951340), [2018](https://web.quartr.com/m/sources/s54358358490), [2020](https://web.quartr.com/m/sources/s63723379062), [2022](https://web.quartr.com/m/sources/s44045461408), [2024](https://web.quartr.com/m/sources/s73499192157).
- **Duty:** dates and rates match the saved proclamations.

## Early hints
None found. Forty passages on the lag in calls from February 2024 on give it only with results. Releases and slides leave it out of the outlook, and most say it cannot be forecast. No conference remarks came up. Calls from 2016 to 2019 did not come up either, so those years are checked in the releases only.

## Kaiser Aluminum
The claim holds and is on the generous side. Our search found no mention of a metal lag before July 2024, so at most about 10 quarters could be counted. Its line comes after our forecast day, but its outlook can come before: in July 2026 it expected the metal effect of July to September to be [neutral or slightly negative](https://web.quartr.com/m/sources/s284977839762704993710). Constellium then printed -4m, and we said -25m. Worth noting for new quarters.

## Live forecast
`forecast_live.py` ran, gave exactly `out_live.txt` (-32m, provisional) and changed no file.

## Fixed in results.md, with dated notes
1. The gain credited to stock days was too large.
2. Earlier calls were said to be unavailable. Calls from October 2022 on can be read.
3. The early notice of February 2021 does name the lag, in a footnote without a figure.
4. Added: the harder rival (13.1m) and the confirmed US shares.

## Remaining doubts
- Seven quarters of one metal and duty shock are one event, not seven tests.
- The figures were committed three seconds before the first score. The request log shows the releases were fetched after the freeze, but it cannot show when they were compared.
- The month-older version (7.3m, 18 of 24) is better in calm years and worse in 2025 and 2026. Score both on new quarters.
- The World Bank's publication day rests on its timetable.

Fifteen Quartr calls, no web fetches.
