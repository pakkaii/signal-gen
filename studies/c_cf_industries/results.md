# CF Industries: does the World Bank urea price forecast CF's urea selling price?

## Verdict

**build with caution:** the same-quarter Pink Sheet urea average cut the average miss by about 30% (33.8 against 48.4 dollars a ton over 36 quarters), but it was closer than "same as last quarter" in only 20 of 36 quarters (56%), and 9 of 20 (45%) without 2020 to 2023. The one-quarter delay on its own did worse than the simple forecast.

## What was tested

- **Figure:** CF's average selling price per product ton of granular urea, each quarter from Q3 2014 to Q3 2026 (49 quarters; 36 tested after warm-up). UAN (a liquid nitrogen fertiliser made from urea and ammonium nitrate) was tested the same way.
- **Signal:** the World Bank monthly urea price, averaged over the three months of the quarter. Also tested: the previous quarter's average (one-quarter delay, because CF sells some tons months ahead), both together, and the same quarter plus the US natural gas price.
- **Cost check:** US natural gas (Henry Hub), CF's main raw material.

## Data used

- **World Bank Pink Sheet** (CSV name), `CMO-Historical-Data-Monthly.xlsx`, sheet "Monthly Prices", series "Urea" ($ per metric ton; Black Sea export price until February 2022, Middle East after) and "Natural gas, US" ($ per million British thermal units). File updated 3 Nov 2026, data to October 2026. https://www.worldbank.org/en/research/commodity-markets (file URL saved in `data/pink_sheet_url.txt`).
- **CF earnings releases** (outside source): exhibit 99.1 of each results 8-K on SEC EDGAR, https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=1324404 . One URL per quarter in `reported.csv` (urea) and `reported_uan.csv`; volumes and gross margin per ton in `detail.csv`.
- For gas, the idea names EIA open data (API needs a free key). The Pink Sheet's own "Natural gas, US" series is the same Henry Hub spot price, so it was used instead; no key needed.

## Method

1. Averaged the monthly urea and gas prices over each calendar quarter (only quarters with all three months).
2. Fitted "percentage change in CF's price = a + b x percentage change in the urea benchmark" on earlier quarters only (expanding window, at least 8 quarters), and forecast each later quarter as last quarter's price times the fitted change.
3. Compared with two simple forecasts: "same as last quarter", and "same year-on-year change as last quarter". The first was always the harder one to beat, so it is the one used for the verdict.
4. Repeated with 2020 to 2023 left out of both fitting and testing.

Scripts: `get_data.py`, `build_reported.py`, `analyse.py`. Per quarter: `signal_by_quarter.csv`, `backtest_urea_same_q.csv`.

## Results

CF urea price, dollars per short ton. "Wins" counts quarters where the signal forecast was closer than "same as last quarter". Correlation is between the quarter's change in the benchmark and change in CF's price (1 = move perfectly together).

| Signal | Quarters | Wins | Average miss: signal | Average miss: simple | Correlation |
|---|---|---|---|---|---|
| Same quarter, all | 36 | 20 (56%) | 33.8 | 48.4 | 0.74 |
| Same quarter, without 2020-23 | 20 | 9 (45%) | 31.8 | 37.2 | 0.73 |
| One-quarter delay, all | 36 | 21 (58%) | 53.2 | 48.4 | 0.40 |
| One-quarter delay, without 2020-23 | 20 | 10 (50%) | 40.8 | 37.2 | 0.14 |
| Same + delay together, all | 36 | 22 (61%) | 34.7 | 48.4 | |
| Same + delay together, without 2020-23 | 20 | 12 (60%) | 25.3 | 37.2 | |

UAN, same quarter: 19 of 36 wins, miss 38.7 against 42.3; without 2020 to 2023, 6 of 20 wins and a larger miss than the simple forecast (30.5 against 27.5). The urea benchmark does not track UAN.

Gas: adding Henry Hub made the urea forecast slightly worse (17 of 36 wins). The change in gas price barely moves CF's selling price (correlation 0.15). As a margin check, the change in "urea price minus gas cost" (at a rough 22 million British thermal units per ton) correlated 0.70 with the change in CF's urea gross margin per ton (48 quarters), so gas matters for margin, not price.

What the numbers say:

- **Big moves are caught.** Q4 2021 (CF up 201 dollars, forecast up 231), Q1 2023 (down 124, forecast down 140), Q3 2026 (down 170, forecast down 148).
- **Summer quarters mislead.** In Q3 2023, Q3 2024 and Q3 2025 the world price rose while CF's US price fell, probably the US summer "fill" season, when producers sell tons for the next season at discounts. The forecast overshot by 108, 53 and 67 dollars.
- **Forward sales show up as a blend.** Using both the same and the previous quarter cut the miss most without 2020 to 2023 (25.3 against 37.2), but still won only 12 of 20.

## Lead

- The Pink Sheet comes out in the first days of each month (3 Nov 2026 for October), so the quarter's average is complete about 3 days after quarter end.
- CF released its price 30 to 50 days after quarter end (median 36). No monthly figures or earlier trading updates were found among CF's results 8-Ks; the investor presentation filed with each release comes out the same day. Lead: about 33 days. The one-quarter-delay signal is known before the quarter even starts, but on its own it is not useful.

## Limits and next steps

- The benchmark is a Middle East (earlier Black Sea) export price in metric tons; CF realises US Gulf and inland prices in short tons. A US price (NOLA urea barges) would fit better but is not free.
- Adding a summer-quarter adjustment, or modelling the fill season, is the obvious next test.
- The Pink Sheet file is the current version; past months may have been revised slightly since first publication.
