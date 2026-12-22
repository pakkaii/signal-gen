# USS: quarterly auction sales from its own monthly car counts (22 December 2026)

**Question.** USS runs Japan's biggest used-car auctions. It charges set fees per car: one to enter a car in an auction, and others when it sells. Each month it publishes how many cars were entered and sold. Do those counts, at last quarter's fees, give its quarterly auction sales about a month before results?

**Short answer: build with caution, close to worth building.**
- The method fixed in advance beat the hardest simple forecast in **25 of 31 quarters outside 2020 to 2023 (81%)** and **7 of the last 8**. Its average miss was **0.9% against 2.8%**.
- It passes every bar. It is held one step lower, as agreed before the test, because the idea scout had already tried it on all 11 quarters since 2024.
- **The quarters it had never been tried on pass by themselves:** 16 of 20 in 2015 to 2019 (0.9% against 3.1%).
- **Little is left to forecast.** USS publishes the counts itself, and last quarter's fees do most of the rest. Anyone can do this sum. We did not compare it with analysts' forecasts.

Auction sales were 77% of USS's total sales in April to September 2026. Forecasts of a reported figure, not investment advice.

## The method

Fixed in `frozen_choices.json` before any figure was collected. Nothing is fitted.

- last quarter's entry fees x (cars entered this quarter / last quarter)
- plus last quarter's two sale fees (seller's and buyer's) x (cars sold this quarter / last quarter)
- plus last quarter's other auction sales, unchanged.

Fee rises are ignored, even when announced. The benchmark is last year's figure for the same quarter x the latest yearly growth. A **win** means our miss was smaller.

| Quarters | Won | Our miss | Benchmark's miss |
|---|---|---|---|
| **Outside 2020 to 2023** | **25 of 31** | **0.9%** | **2.8%** |
| 2015 to 2019 (never tried before) | 16 of 20 | 0.9% | 3.1% |
| Last 8 (2024Q4 to 2026Q3, all seen) | 7 of 8 | 1.0% | 2.5% |
| Before the last 8 | 18 of 23 | 0.9% | 2.9% |
| 2020 to 2023 | 13 of 16 | 0.5% | 5.9% |

| Other comparisons, outside 2020 to 2023 | Won |
|---|---|
| Same as last quarter | 27 of 31 |
| Same as a year ago | 29 of 31 |
| Average of the same quarter in the last two years | 30 of 31 |
| USS's own yearly plan less nine months (January to March only) | 7 of 8 |

- **Lead:** 23 to 34 days. The last month's count came out 5 to 10 days after quarter end in all 46 quarters with a known date.
- **Splitting the fees earns its place.** Growing last quarter's sales with cars sold alone wins 18 of 31 and misses by 2.2%.
- **Two months of counts** instead of three: 21 of 31, 1.8% miss, about a month earlier.

## Checks (independent reviewer, `review1.md`)

- **Rebuilt with separate code:** no mismatch in 47 quarters.
- **Figures:** sales and fees re-read in every scored quarter, and car counts from late 2014 on. No corrections.
- **Thin wins:** none is by less than 0.3 points. Four wins would have to flip to fail.
- **Forecast ten days later:** same record, 13 days of lead at the shortest.
- **No early figure found** for auction sales or fees. Once, on 6 May 2021, USS revised its group sales five days before results.

## Weak points

- **April to June has failed lately.** It won only 1 of the last 5 (2022 to 2026), always too low, by 0.7% to 2.7%. Buyer fees rose in April 2024 and April 2025, and other auction sales jumped in 2026 when a membership fee was revised. The method cannot see a new fee until a quarter later.
- **It runs slightly low overall:** 21 of 31 quarters, 0.5% on average.
- **A purchase helps it.** USS bought two auction groups in August 2017, which upset the benchmark for about a year. Without October 2017 to December 2018: 20 of 26, and 11 of 15 in 2015 to 2019 (73%), only just over the bar.
- **Against whichever simple forecast proved closest each quarter, with hindsight:** 21 of 31 (68%).
- **2015 to 2019 was not wholly unseen.** Sales for 2016Q4 to 2018Q4 had been looked at, though never scored.
- USS re-uploaded its older files in 2021, so a quiet correction to an old figure cannot be ruled out.

## Sources

Everything is from USS's own site, www.ussnet.co.jp, by a plain script at 10-second intervals. It has no robots file, and its terms do not forbid scripts.

## Next step

**A live forecast for October to December 2026.** The December count should come out around 5 to 10 January 2027 and results in early to mid-February. Four fresh quarters would decide whether it is worth building. April to June 2027 is the real test.

## Files

`frozen_choices.json`; `extraction/` (figures with links, plans, monthly counts, notes); `get_data.py` and the other collection scripts; `score.py` and `../trio_score.py`; `score_first_run.txt`; `periods.csv`, `scores.csv`; `review1.py`, `review1.md`.

## Forward test (set up 22 December 2026, before the quarter ended)

[forecast_live.py](forecast_live.py) uses the frozen method unchanged and reproduces all 47 scored quarters (`--check`). It reads USS's monthly page once, stops if last quarter's counts on the page have changed or December is missing, and never overwrites a saved row. A run is scheduled for 12 January 2027. The benchmark is last year's quarter x latest growth; "same as a year ago" is JPY 22,321m. USS should report around 9 February 2027 (unconfirmed).
