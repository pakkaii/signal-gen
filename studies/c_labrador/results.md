# Labrador Iron Ore Royalty: quarterly revenue from a mine's tonnes, iron ore prices and the dollar (23 December 2026)

**Question.** Labrador Iron Ore Royalty (Toronto: LIF) is paid 7% of what one Canadian iron ore mine, IOC, sells, plus 10 cents a tonne. Rio Tinto runs the mine and publishes its tonnes. Vale, a Brazilian miner, publishes prices for similar products. Do those tonnes and prices, with the exchange rate, give Labrador's revenue before it reports?

**Short answer: build with caution.**
- The method fixed in advance beat the hardest simple forecast in **13 of 14 quarters outside 2020 to 2023** and **8 of the last 8**. Its average miss was about half as large: **8.6% against 16.5%**.
- That clears every bar on accuracy. It is recorded lower because **our idea scout had already opened a table of Labrador's revenue for every quarter since 2023.** Only 3 of the 14 quarters were truly unseen, and it won 2 of them.
- **It is a rough guide.** Two misses were 19% and 34%.

Forecasts of a reported figure, not investment advice.

## The method

Fixed in `frozen_choices.json` before any figure was collected. Nothing is fitted.

- **Value of the mine's sales** = pellet tonnes x Vale's pellet price + concentrate tonnes x Vale's fines price. (Pellets and concentrate are the mine's two products.)
- **Revenue = last quarter's revenue x the change in that value x the change in the US/Canadian dollar rate.**

The benchmark is "same as last quarter", the best simple forecast here. A **win** means our miss was smaller.

| Quarters | Won | Our miss | Benchmark's miss |
|---|---|---|---|
| **Outside 2020 to 2023** | **13 of 14** | **8.6%** | **16.5%** |
| Last 8 (2024Q4 to 2026Q3) | 8 of 8 | 10.4% | 19.3% |
| 2018Q4, 2019Q1 and 2019Q4, the only unseen ones | 2 of 3 | 6.2% | 13.6% |
| 2020 to 2023 | 12 of 14 | 4.5% | 12.6% |

| Other simple forecasts, outside 2020 to 2023 | Won |
|---|---|
| Same as a year ago | 10 of 14 |
| Year ago x latest growth | 11 of 14 |
| Average of the same quarter in the last two years | 9 of 13 (69%) |

- **Lead:** 3 to 43 days, usually about two weeks. Once, for 2018Q4, Vale reported after Labrador, so that quarter counts as a loss.
- **Second line, fixed in advance: the World Bank's iron ore price instead of Vale's.** It won 12 of 14 (7.9% miss) with at least 13 days of lead. It is about as good, free and earlier.

## What does the work

- **Since 2024, the tonnes do.** Tonnes alone missed by 8.3%, against 9.2% for the full method.
- **Price mattered when it moved.** In 2020 to 2023 the full method missed by 4.5%, against 12.1% for tonnes alone.
- **Rio Tinto's half-year sales for the mine** were no better: 14.4% miss on seven quarters, against 8.8%.

## The two big misses

- **October to December 2024 (19% too low).** The tonnes were right. Labrador's revenue implies about US$130 to 135 a tonne, against about US$110 in the quarters either side, while the market price barely moved. Labrador does not explain it. A late price adjustment is a guess.
- **January to March 2025 (34% too high).** Mostly the same error coming back, because the method starts from last quarter's revenue. Without it the miss would be about 9%.
- Leaving out both quarters: 11 of 12, 5.6% against 12.3%.

## Checks (independent reviewer, `review.md`)

- **Rebuilt with separate code:** no mismatch in 28 quarters on either line.
- **Figures:** the checked revenue, tonnes and prices all match their sources.
- **Seen quarters:** the frozen file says 5 of the last 8 were seen. The reviewer found the scout's note about the longer table. The frozen file is left as it was; the verdict uses the corrected count.
- **Adding 2019Q2 and 2019Q3,** left out because their results dates could not be confirmed: 15 of 16.

## Weak points

- **Only 14 clean quarters,** two more than the minimum.
- **One date is unconfirmed:** 13 May 2019 for 2019Q1, from search text, with a 3-day lead. If it is wrong the record is 12 of 14.
- **The pellet and concentrate split for 2018Q3 to 2019Q2 and 2025Q1 comes from a later Rio report.** With total tonnes only, both of the wins affected still stand.
- **Vale's timing.** It now prints prices with its results, which left only 5 days for July to September 2026. The World Bank version avoids this.

## Sources

- **Labrador's revenue:** Quartr (with the owner's permission) from 2022, and search text of its press releases before that, each confirmed a second way. Its own website is not used, because its terms forbid copying.
- **Tonnes:** Rio Tinto's quarterly operations reviews. They are free on its site; Quartr was only the way we read them.
- **Prices:** Vale's reports, from filings already on disk; the World Bank's monthly price list.
- **Exchange rate:** the US Federal Reserve.

## Next step

**Live forecasts, scored on quarters nobody has seen.** For October to December 2026, Rio Tinto's tonnes are due around 20 January 2027 and Labrador's results in early to mid-March. Save both versions, with Vale's and the World Bank's price. Four fresh quarters would decide.

## Files

`frozen_choices.json`; `extraction/` (figures with sources); `fx_wb.py`, `vale_prices.py`, `vale_windows.py`, `vale_prices_table.py` (seven blank Vale dates were then filled in by hand before scoring, see the notes in the file); `score.py` and `../trio_score.py`; `score_first_run.txt`; `periods.csv`, `scores.csv`, `second_line/`; `review.py`, `review.md`.

## Forward test (set up 23 December 2026, before the quarter ended)

[forecast_live.py](forecast_live.py) uses the frozen method unchanged and reproduces all 28 scored quarters on both lines (`--check`). It saves the Vale version and the World Bank version in one row. Tonnes and prices are typed in from free search results and must each be confirmed a second way. A run is scheduled for 15 February 2027, after Vale's results (about 11 February, unconfirmed). The benchmark is last quarter's revenue, C$40.57m; last year's figure is 39.58m. Labrador should report around 10 March 2027 (unconfirmed).
