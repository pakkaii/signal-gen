# Cameco: do published uranium prices forecast the realized price per pound?

## Verdict

**no lead:** Cameco's own price-sensitivity table, published in the previous quarter's report and read at the quarter-end spot price, forecast the realized price better than the free price signal did (average miss US$2.18 against 2.71 per pound on the same 24 quarters). The price signal on its own beat "same as last quarter" in only 16 of 30 quarters (53%), with a slightly smaller average miss (2.69 against 2.97).

## What was tested

- **Figure:** Cameco's average realized uranium price for each quarter, in US$ per pound (uranium segment, three-month figure), Q1 2015 to Q3 2026, 47 quarters.
- **Signal:** a weighted average of Cameco's published month-end spot and long-term uranium prices for the current and earlier quarters, with the weights fitted on earlier quarters only.
- **Tested:** 30 quarters (Q2 2019 to Q3 2026) after 16 quarters used only for fitting.

## Data used

- **Cameco uranium prices** (CSV Name): month-end spot price from 1988 and long-term price from 1996, from https://www.cameco.com/invest/markets/uranium-price (466 months to 30 Oct 2026). The page gives no units; they are US$ per pound of U3O8 (uranium concentrate). "Spot" is the price for delivery now; "long-term" is the price quoted for contracts delivering years ahead.
- **Cameco quarterly results releases and MD&As** (outside source, the company's own, as filed on SEC EDGAR): the realized price and the price-sensitivity table, one URL per quarter in `reported.csv`, transcribed in `data/releases_*.csv`. Cameco's own site posts these as PDFs; the EDGAR copies are the same documents in text form.

## Method

1. For each quarter, averaged the three month-end prices, for spot and for long-term.
2. Built six blocks: spot this quarter, spot over the previous 4 quarters, spot 5 to 12 quarters back, and the same three for the long-term price.
3. Fitted realized price = constant + non-negative weight × each block, on earlier quarters only (an expanding window starting with 16), and forecast the next quarter.
4. Simple forecast: "same as last quarter" (the realized price is not seasonal).
5. **Company table check:** each report shows the expected average realized price for the year at spot prices of $20 to $140 (from late 2025, $40 to $160). For each quarter, took the table in the previous quarter's report (published mid-quarter, before the quarter's own results), read the current year's row at the quarter's last month-end spot price, and compared it with the actual figure. 31 quarters had such a row; the 2017 to 2019 reports and some others leave the current year out.
6. Repeated the test with 2020 to 2023 dropped from both fitting and scoring.

Scripts: `get_data.py`, `build_reported.py`, `analyse.py`. Output: `data/analyse_output.txt`, `data/comparison.csv`, `data/table_check.csv`.

## Results

Average miss is the average absolute gap from the reported price, in US$ per pound. The realized price moves by about 3.49 a quarter on average.

| Forecast | Quarters | Beat "same as last quarter" | Average miss | Simple forecast's miss |
|---|---|---|---|---|
| Price signal, all quarters | 30 | 16 (53%) | 2.69 | 2.97 |
| Price signal, without 2020 to 2023 | 14 | 7 (50%) | 2.43 | 2.98 |
| Cameco's own table, all quarters | 31 | 22 (71%) | 2.02 | 2.81 |

On the 24 quarters where both were tested, the table missed by 2.18 and the signal by 2.71, and the table was closer in 16. Without 2020 to 2023 (11 quarters) the table missed by 2.19 and the signal by 2.93. An average of the two forecasts missed by 1.82, so the prices add a little on top of the table.

- **Correlation** (how closely two series move together, 1 = perfectly) of the quarterly change in realized price with the change in spot: **0.10**; with the change in the long-term price: **0.31**. The signal's forecast change against the actual change: 0.50.
- The latest all-quarters fit puts most weight on the current long-term price and the long-term price 5 to 12 quarters back, and little on spot. This matches the "main pitfall" in the idea: long contracts with floors and ceilings make the realized price move far less than spot.

## Lead

- The quarter-end price is on Cameco's page by the following month (the exact posting day was not checked).
- Cameco reports a median 30 days after the quarter end for Q1 to Q3 and 40 days for Q4 (range 25 to 51).
- But Cameco publishes its sensitivity table earlier still, in the previous quarter's report, and with the same spot price it gives a better forecast. The table is not exact (it is for the full year, not the quarter), so it does not reveal the number outright, but it leaves the free prices with nothing to add on their own.

## Limits and next steps

- The table gives the full-year average, not the quarter. Combining it with Cameco's sales-volume guidance and the quarters already reported would give an implied price for the rest of the year, probably a sharper forecast. This was not tested because the volume guidance was not collected.
- 30 tested quarters; 14 without 2020 to 2023.
- Values were transcribed from the EDGAR filings and cross-checked against the prior-year comparatives in the following year's release. Two small restatements (Q2 2021, Q1 2023) were kept as first reported.
- If this is pursued, use the table plus spot as the base forecast and the price blocks only as an adjustment.
