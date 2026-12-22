# Atlas Honda: quarterly sales from its monthly motorcycle count (23 December 2026)

**Question.** Atlas Honda makes Honda motorcycles in Pakistan. The country's car makers' association (PAMA) publishes how many it sells each month. Does that count, at last quarter's sales per motorcycle, give its quarterly sales before it reports?

**Short answer: build with caution, close to worth building.**
- The method fixed in advance beat the hardest simple forecast in **22 of 29 quarters outside 2020 to 2023 (76%)** and **6 of the last 8**. Its average miss was **1.5% against 5.7%**.
- It meets every bar. It is held one step lower because one of them was met with nothing to spare: 4 of the 5 last-8 quarters that nobody had looked at, where 4 were needed. Our protocol holds such results at caution.
- **It works because prices are usually steady.** Its miss is simply the change in sales per motorcycle, about 1.5% a quarter. When prices jump, it comes out too low.

Forecasts of a reported figure, not investment advice.

## The method

Fixed in `frozen_choices.json` before any figure was collected. Nothing is fitted.

**Sales = Honda motorcycles sold this quarter x last quarter's sales per motorcycle.**

The benchmark is last year's figure for the same quarter x the latest yearly growth. A **win** means our miss was smaller.

| Quarters | Won | Our miss | Benchmark's miss |
|---|---|---|---|
| **Outside 2020 to 2023** | **22 of 29** | **1.5%** | **5.7%** |
| 2015 to 2019 | 14 of 18 | 1.8% | 6.4% |
| Last 8 (2024Q4 to 2026Q3) | 6 of 8 | 1.1% | 3.1% |
| Before the last 8 | 16 of 21 | 1.6% | 6.7% |
| Leaving out the 3 quarters treated as seen | 20 of 26 | 1.5% | 6.2% |
| 2020 to 2023 | 14 of 16 | 4.9% | 36.5% |

| Other comparisons, outside 2020 to 2023 | Won |
|---|---|
| Same as last quarter | 26 of 29 |
| Same as a year ago | 27 of 29 |
| Average of the same quarter in the last two years | 26 of 26 |

- **Lead:** 11 to 19 days in all but one quarter, usually 17, if PAMA posts on the 12th of the month after the quarter. That day is an **assumption**, measured only once (12 December 2026). The bars still hold if it posts by the 24th.
- **Other versions, shown but never chosen:** last year's sales per motorcycle moved by the latest change, 19 of 29 (2.8%); last year's sales per motorcycle, 18 of 29 (4.0%); only two months of counts, 13 of 29 (5.6%). All three months are needed.

## Checks (independent reviewer, `review.md`)

- **Rebuilt with separate code:** no mismatch in 45 quarters.
- **Figures:** all 46 sales figures printed at the time were re-read at source, and all 228 months of counts. No corrections.
- **Dropping any one quarter:** never below 21 of 28.
- **Against whichever simple forecast proved closest each quarter, with hindsight:** 21 of 29.

## Weak points

- **Price rises.** In January to March 2019 prices went up and it missed by 10.7%. From October 2021 to December 2023 it was too low in all nine quarters, by 6.6% on average, though it still beat the benchmark in 7.
- **Six of the seven losses are close calls**, where yearly growth happened to land within 1.2%.
- **Small errors in the counts matter.** With random errors of 1% a month, every bar holds in 74% of trials. PAMA's first prints cannot be recovered: the file used was last saved in August 2026. Atlas Honda's own yearly totals agree with it within 0.12%.
- **More was seen beforehand than the frozen file says.** It states that sales per motorcycle had never been seen for two quarters in a row. That is wrong: our own notes held a chart of all four quarters to March 2017. In all, 13 of the 29 quarters had some figure in our notes. The 16 with none won 13.
- **Sales, not profit.** The count says nothing about costs.

## Sources

- **Sales:** Atlas Honda's own reports, from www.atlashonda.com.pk by plain script at 10-second intervals. Its robots file allows it and its disclaimer does not forbid it.
- **Counts:** PAMA's workbook and November 2026 PDF, already saved for the Millat Tractors test.

## Next step

**A live forecast for October to December 2026.** It needs PAMA's December file, which the Millat and Indus runs already collect around 21 January. Atlas Honda reported on 29 January last year. Four fresh quarters would decide whether it is worth building.

## Files

`frozen_choices.json`; `extraction/` (figures with sources, monthly counts); `get_data.py`, `units.py`; `score.py` and `../trio_score.py`; `score_first_run.txt`; `periods.csv`, `scores.csv`; `review.py`, `review.md`.

## Forward test (set up 23 December 2026, before the quarter ended)

[forecast_live.py](forecast_live.py) uses the frozen method unchanged and reproduces all 45 scored quarters (`--check`). It finds the motorcycle row in PAMA's PDF by matching the earlier months, checks the printed total, and never overwrites a saved row. A run is scheduled for 21 January 2027, just after the Millat run that saves the same PDF. The benchmark is last year's quarter x latest growth, PKR 93,114m; last year's figure is 73,236m. Atlas Honda reported on 29 January last year.
