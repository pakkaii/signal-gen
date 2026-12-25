# Airbus: do price-weighted deliveries forecast commercial aircraft revenue?

> **Later correction ([source check of 25 December 2026](../SOURCE_CHECK_2026-12-25.md)):** lowered to **too few quarters**, and Airbus's site terms bar copying its files without a written agreement.

## Verdict

**worth building:** the price-weighted delivery count beat the simple forecast in 23 of 25 tested quarters (and 15 of 17 outside 2020 to 2023 in the version that needs no fitting), with an average miss about a fifth of the simple forecast's. The edge is real but narrow: Airbus publishes the deliveries itself, everyone reads the same file, and the lead is about 20 days (about 40 for the fourth quarter).

## What was tested

- **Figure:** quarterly revenue of the "Airbus" segment (commercial aircraft; called "Commercial Aircraft" until 2017), in EUR million.
- **Signal:** deliveries in the quarter by aircraft family, each multiplied by a fixed relative price.
- **Periods:** revenue for 47 quarters, Q1 2015 to Q3 2026. Deliveries split by family exist from Q3 2017, so the signal could be tested from Q3 2018 (33 quarters with a year-earlier comparison).

## Data used

- **Airbus orders and deliveries** (CSV Name): the monthly Excel files for March, June, September and October 2026, from https://www.airbus.com/en/products-services/commercial-aircraft/orders-and-deliveries. The yearly archives for 2021 to 2025 sit on a part of airbus.com that answers scripts with a bot-protection page; that block was not worked around.
- **Airbus results releases** (outside source, the company's own): 47 Q1, half-year, nine-month and full-year releases on airbus.com, 2015 to 2026, for segment revenue and for deliveries by family. One URL per period is in `reported.csv`; the transcribed table is `data/releases_*.csv`. The family counts in these releases are the same numbers Airbus posted earlier in its monthly file; for 2026 the script checks them against the monthly file and all three quarters match exactly.
- **Weights:** Airbus's 2018 average list prices, the last list it published (https://aviationnews.eu/news/2018/01/airbus-aircraft-2018-average-list-prices/; A220 prices of $81.0m and $91.5m from https://www.flycraft.com/aircraft/models/airbus-a220-100, a secondary source). Family price = average of its models: A220 $86m, A320 Family $114m (the three neo models), A330 $265m (-200, -300, -800, -900), A350 $342m, A380 $446m. Relative to the A320 Family: **A220 0.76, A320 1.00, A330 2.33, A350 3.00, A380 3.91.** Real prices are heavily discounted, but only the ratios matter here.

## Method

1. Single quarters come only from subtracting published cumulative figures: Q2 = half-year minus Q1, Q3 = nine months minus half-year, Q4 = full year minus nine months.
2. Year-on-year growth (change against the same quarter a year earlier) uses the prior-year figures printed in the same release, so the 2018 accounting change (IFRS 15, a new revenue rule) and the 2017 segment merger do not distort it.
3. Weighted deliveries = sum of family deliveries times family weight; growth taken the same way.
4. **Growth model:** revenue growth = a + b × weighted-delivery growth, fitted on earlier quarters only (an expanding window, starting with 8).
5. **No-fit check:** this quarter's weighted deliveries times revenue per weighted delivery over the previous four quarters.
6. **Simple forecast:** "same year-on-year growth as last quarter" (revenue is seasonal: the fourth quarter is always the largest). A second one, "same as a year ago", is also shown.
7. The cut "without 2020 to 2023" drops those quarters from both fitting and scoring.

Scripts: `get_data.py`, `build_reported.py`, `analyse.py`. Output: `data/analyse_output.txt`, `data/comparison.csv`.

## Results

"Miss" is the average absolute gap between forecast and reported revenue, in EUR million (quarterly revenue ranges from about 5,000 to 19,000).

| Forecast | Quarters tested | Beat the simple forecast | Average miss | Simple forecast's miss |
|---|---|---|---|---|
| Growth model, all quarters | 25 (Q3 2020 to Q3 2026) | 23 (92%) | 584 (5.0%) | 2,513 (25.5%) |
| Growth model, without 2020 to 2023 | 9 (Q3 2024 to Q3 2026) | 8 (89%) | 435 (3.1%) | 2,056 (15.8%) |
| Growth model fitted from 4 quarters, without 2020 to 2023 | 13 | 11 (85%) | 484 | 2,033 |
| No-fit model, all quarters | 33 (Q3 2018 to Q3 2026) | 30 (91%) | 474 | 2,565 |
| No-fit model, without 2020 to 2023 | 17 | 15 (88%) | 503 | 1,944 |

Against "same as a year ago" the growth model won 22 of 25 (miss 584 against 1,839).

- **Correlation** (how closely two series move together, 1 = perfectly) between weighted-delivery growth and revenue growth: **0.98** over 33 quarters, 0.97 without 2020 to 2023.
- **The price weights add little:** plain delivery counts give 0.96. Almost all the information is in the count itself.

## Lead

- Airbus posts the quarter-end deliveries file 8 to 9 days after the quarter ends (2026 files: 9 April, 9 July, 8 October).
- Results come a median 29 days after the quarter end for Q1 to Q3, and 48 days for the full year.
- So the signal is complete about **20 days** before Q1 to Q3 results and about **40 days** before full-year results.
- No earlier company disclosure gives revenue away: Airbus guides on yearly deliveries and adjusted operating profit, not quarterly revenue. But the deliveries are Airbus's own published numbers, so this is a forecast every analyst can make, not a hidden signal.

## Limits and next steps

- Only 9 non-2020-to-2023 quarters test the fitted model at full strength; the no-fit version (17 quarters) carries that cut.
- The family split before mid-2017 is not in the releases, and the monthly archives could not be fetched by script. Reading the older December files by hand (each lists that year's deliveries by date and model) would extend the test back to 2016.
- Misses that remain come from exchange rates (aircraft are priced in dollars, revenue is in euros), the model mix inside a family (A321 against A320), aircraft delivered on lease without revenue at delivery, and services revenue.
- Operating profit, the other figure in the idea, was not tested.
- Next step: use the monthly file's model-level columns (A321neo separate from A320neo) and a dollar-euro rate to cut the remaining miss.
