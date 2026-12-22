# American Airlines: fuel price per gallon from all-airline fuel data and diesel (22 December 2026)

**Question.** American does not lock in fuel prices ahead, so what it pays follows the market. It prints its average fuel price per gallon (taxes included) about three weeks after each quarter. Can free public data give that figure earlier?

**Short answer: build with caution, and only for quarters when American gives no fuel guidance.**
- The method fixed in advance beat the benchmark in **12 of 18 quarters outside 2020 to 2023 (67%; a pass needs 70%)** and 5 of the last 8. Its average miss was **1.9% against 2.6%**, about 5 cents a gallon against 6.
- The benchmark is American's own latest fuel guidance where it gave a number (14 quarters), otherwise last quarter's price (4 quarters, all in 2025).
- Where guidance exists the method adds almost nothing: 9 of 14 won, but an average miss of 1.86% against 1.89%. The gain comes from 2025, when no guidance was found: 3 of 4 won, 2.1% against 4.9%.
- One input was published later than the method assumes in 5 of the 18 quarters (see "Timing"). The verdict stays at caution however those are treated.

Forecasts of a reported figure, not investment advice. Fuel is a cost, not revenue, and analysts follow it closely.

## The method

Fixed in `frozen_choices.json`, then changed in `frozen_amendment.json` before any forecast was computed. The first version used American's own monthly fuel bill, which turned out to be published a quarter late.

1. **Months 1 and 2:** the average price all US airlines paid, from the Bureau of Transportation Statistics (BTS).
2. **Month 3:** month 2 plus the change in the US Gulf Coast diesel price.
3. **Weights:** American's own gallons in the same months a year earlier.
4. **American's usual gap:** plus its average difference from the industry over the last four reported quarters.

Nothing is fitted. The forecast date is 8 days after quarter end, 14 to 22 days before results in those 18 quarters.

| Against | Won, outside 2020-23 | Our miss | Its miss |
|---|---|---|---|
| **The benchmark (guidance, else last quarter)** | **12 of 18** | **1.9%** | **2.6%** |
| Same as last quarter, all 18 | 15 of 18 | 1.9% | 7.1% |
| Same as a year ago | 16 of 18 | 1.9% | 16.6% |
| A year ago x latest growth | 14 of 18 | 1.9% | 10.7% |
| Benchmark, before the last 8 | 7 of 10 | 1.3% | 2.1% |
| Benchmark, last 8 (2024Q4 to 2026Q3) | 5 of 8 | 2.6% | 3.1% |

A **miss** is the gap between forecast and reported figure as a percentage of the reported figure. A **win** means our miss was smaller. In 2020 to 2023 the method won 10 of 16.

**Worst quarter:** January to March 2026, 8.8% too high. Diesel jumped in March and the airlines' actual price rose much less. American's guidance of 17 March ($2.75) was exactly right.

## Timing: the weak point

The amendment said BTS's figure for month 2 appears around the 5th of the month after quarter end. The reviewer looked up the release dates in search results:

- **Late in 5 of 18 quarters.** 2019Q2 (by 2 days), 2024Q2 (1), 2024Q4 (5) and 2025Q4 (4) still came before American reported. 2018Q4 was scheduled for February 2019, after the results.
- **Not found for 2:** 2018Q2 and 2019Q4. The other 11 were in time.

| How the late quarters are treated | Won | Last 8 | Reading |
|---|---|---|---|
| As frozen | 12 of 18 | 5 of 8 | caution |
| Counted as not won | 10 of 18 | 4 of 8 | caution at best |
| Month 1 only for those quarters | 13 of 18 | 6 of 8 | meets the pass numbers, **not claimed** |
| Wait to day 14, with any updated guidance as the benchmark | 11 of 18 | 5 of 8 | skip |

The third row is not claimed because it was worked out after the scores were seen, and it gains wins by throwing data away. Using month 1 only in every quarter gives no edge (11 of 18, 2.5% against 2.6%).

BTS also revises. February and March 2018 were first printed 3 cents higher; using those prints would turn 2018Q2 into a loss (11 of 18, still caution).

## Checks

- **Distance from the bar:** one more win would pass. Four fewer would mean skip. Two wins and two losses were decided by under half a point.
- **Without 2026** (the price spike): 11 of 15, 1.5% against 2.8%.
- **Tougher benchmark for 2025** (last quarter's price plus the change in diesel; chosen afterwards): 11 of 18, 1.9% against 2.1%, which would be a skip.
- **Bias:** too high in 13 of 18 quarters, by 0.8% on average.
- **American's gap to the industry** moved between 1 and 20 cents a gallon in 2018-19 and 2024-26, widest when prices jump.
- **Versions looked at:** the main form and five side forms, none of which decides. American's own three months of BTS data would win 17 of 18 (0.4%), but they come out after its results.
- **Review:** one independent reviewer rebuilt the score from the frozen files with separate code and matched every forecast (`review1.md`).

## Data

- **Reported prices:** first prints from 35 results releases already on disk (`reported.csv`).
- **Guidance:** `guidance.csv`, from releases, Quartr and press coverage. Three 2018-20 benchmark ranges were first seen only in search excerpts; the reviewer confirmed two (2018Q3, 2019Q4). The separate investor updates filed with the 2025 results were not read, so "no guidance in 2025" is **unverified**.
- **Not available:** the government's jet fuel price series. Its site now refuses our script and was not retried, so diesel stood in.
- **Seen before freezing:** the 2024Q2 and 2026Q3 prices, and the all-airline monthly prices from 2024. Without those two quarters: 11 of 16.

## If it is used

Use it when American gives no fuel number, or only a stale one. Wait for BTS's month 2 figure, which for October to December tends to appear around 12 January. If American has given fuel guidance within the last month, use that.
