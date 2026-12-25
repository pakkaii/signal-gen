# Stock clock: does the age of the stock forecast gross margin? Ten firms (26 December 2026)

**Verdict: skip.** The formula loses to a simple forecast at all ten firms and in all six price stories. Average miss 2.41 points of margin against 1.78; it won 86 of 228 periods (38%).

**What gross margin means:** the part of each sales dollar left after paying for the goods sold.

**The idea.** A firm sells at today's price goods bought when its stock was filled. A price rise should widen the margin for as long as that stock lasts.

**Method.** We ran the monthly price of each firm's main good through its last printed stock days, which gives the likely cost of what is being sold. That moves the average margin of the past year up or down. Nothing is fitted. Forecast on the 10th of the month after the period. Firms, formula, rivals and pass rule were committed before any margin was collected; inputs were committed before the first score. Periods ending 2020 to 2023 are not counted.

## Score

| Periods | Our miss | Hardest rival | Won | Firms ahead |
|---|---|---|---|---|
| **Counted (228)** | **2.41** | **1.78** | **86 (38%)** | **0 of 10** |
| Before 2020 (175) | 2.31 | 1.73 | 63 (36%) | 1 of 10 |
| 2024 on (53) | 2.59 | 2.12 | 25 (47%) | 0 of 7 |
| Without the two periods seen beforehand | 2.43 | 1.80 | 84 of 226 (37%) | 0 of 10 |
| 2020 to 2023, not counted (106) | 3.12 | 2.58 | 45 (42%) | 1 of 10 |

In the last 8 periods of each firm we won 42%. Hardest rival: average margin of the last year plus a slope times the price change, with lag and slope chosen from earlier periods. Last period's margin alone (1.85) also beats us.

| Firm (story) | Our miss | Own hardest rival | Won |
|---|---|---|---|
| Russel Metals (steel) | 1.13 | 1.03 | 7 of 15 |
| Olympic Steel (steel) | 1.99 | 1.01 | 7 of 35 |
| Houston Wire & Cable (copper) | 1.70 | 0.75 | 6 of 28 |
| Jiangnan (copper) | 3.27 | 0.82 | 1 of 12 |
| Coffee Holding (coffee) | 4.30 | 3.87 | 15 of 39 |
| Envela (gold) | 2.35 | 2.13 | 15 of 39 |
| Texhong (cotton) | 1.90 | 1.55 | 8 of 19 |
| Weiqiao (cotton) | 3.52 | 2.08 | 1 of 9 |
| Fountain Set (cotton) | 2.42 | 1.63 | 4 of 15 |
| Leoch (lead) | 1.52 | 1.21 | 6 of 17 |

Wins by story: steel 14 of 50, copper 7 of 40, coffee 15 of 39, gold 15 of 39, cotton 13 of 43, lead 6 of 17.

## What we learned

- **Stock days add nothing.** One flat age of 60 days for everybody misses by 1.87, better than own stock days (2.41), and still loses.
- **The clock is worse than its own starting point.** The average margin of the last year, with no price at all, misses by 2.00.
- **There is a trace of the effect at three firms.** At Russel, Texhong and Coffee Holding the clock beats that plain average. At Russel it picks the right side of it in 14 of 15 quarters. But a simple price rule does better there too.
- **Why it fails elsewhere (our reading, not tested):** a wire maker may fix its selling price at today's copper price, and a mill may pass cotton on only partly. The formula assumes full pass-through, a slope of 1. The actual slope is near 1 only at Coffee Holding, 0.7 to 0.8 at Russel and Texhong, 0.1 to 0.3 at four firms, and below zero at Envela, Fountain Set and Jiangnan.

## Is the result stable?

Leaving out any firm, story, year or single quarter still gives skip. The largest single period costs us 8.8 points (Jiangnan, 2016); without it, 2.34 against 1.76. Prices moved by 1 to 10 years do worse than the real ones, so the program does react to the right prices.

**Versions tried:** the main formula, three side versions and six flat ages, all named beforehand. All ten fail. Nothing was changed after the score.

## Timing

The forecast stands 18 days or more before the results (middle 35).

## Next forecasts, for the record only

| Firm | Period | Clock | Last year's average | Results due |
|---|---|---|---|---|
| Coffee Holding | August to October 2026 | 19.6% | 19.0% | about 28 January 2027 |
| Russel Metals | October to December 2026 | 22.1% | 22.8% | about 10 February 2027 |
| Envela | October to December 2026 | 19.3% | 23.6% | about 18 March 2027 |

The last two repeat November's price for December.

## Sources

- SEC company facts (data.sec.gov, public): Olympic, Houston Wire, Coffee Holding, Envela.
- Quartr (company releases, link per value in `figures_russel.csv`): Russel.
- Hong Kong exchange announcements, used on the permission the owner reports: the other five. Those figures stay on this computer; only scores and checksums are here.
- World Bank commodity prices (CC BY 4.0) and European Central Bank exchange rates.
- Steel: adapted from Statistics Canada, table 18-10-0266, 17 December 2026. This does not constitute an endorsement by Statistics Canada of this product.

## Limits

- Six price stories, not ten separate tests.
- Shares of the good in cost are round guesses (60% or 90%) at eight firms.
- Weiqiao has 9 countable periods; the member rule asks for 12.
- Weiqiao's second half of 2016 and Leoch's second half of 2025 could not be formed, because the year paper covered other businesses (`frozen_amendment.json`, written before the score).
- Steel prices are today's version, not the first print.
- We did not search all company papers for margin guidance.
- *Correction, 26 December 2026 (review):* there was no systematic search for company guidance at all. The Hong Kong firms printed a profit alert before the results in 45 of 72 counted half-years, and by the forecast date in 15. We had the titles and did not open them. The reviewer opened three: none gives a margin, two say which way it went. This can only make the test harder to pass.
- *Added in review:* Russel's stock method was taken from memory and not checked. How much of its stock Coffee Holding hedges was not checked either.
- *Added in review:* `score.py` cuts the stock cost of Houston Wire and Envela to whole dollars. This moves a forecast by 0.05 points at most.

## Seen before the rules were frozen

Coffee Holding's cost share for two quarters of 2019 (scored without them above), and words on Texhong 2012 and Weiqiao 2017.

*Correction, 26 December 2026 (review):* SEC files and 16 Hong Kong papers that contain margins were already on the disk. The screening scripts read only stock and cost, or hid the digits near words on margin and sales.

## Rules broken

- Jacquet Metals: its sitemap was requested before its terms page. It answered 403 and we stopped.
- The robots and terms pages of the Hong Kong exchange and data.sec.gov were not read again here.
- Eight page links for Russel were typed from memory and wrong. Caught and replaced with recorded document links before anything was committed.
