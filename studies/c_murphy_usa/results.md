# Murphy USA: does the pump-price-minus-wholesale gap forecast the retail fuel margin?

## Verdict

**build with caution:** the store-weighted gap between EIA pump prices and Gulf Coast wholesale petrol clearly beats "same as last quarter" (28 of 41 quarters, average miss 3.2 against 5.1 cents per gallon; 18 of 25 and 2.6 against 4.9 without 2020 to 2023), but 68% falls just short of the 70% bar with 2020 to 2023 included, and against the tougher "same as a year ago" forecast it wins only narrowly in calm years (14 of 22 quarters, 2.7 against 3.0 cents).

## What was tested

- **Figure:** Murphy USA's quarterly retail fuel margin in cents per gallon (cpg), before card fees. This is not the "total fuel contribution", which adds product supply and wholesale. 50 quarters were collected, Q2 2014 to Q3 2026.
- **Signal:** the quarter's average weekly pump price for regular petrol minus its average daily wholesale ("spot") price.
- **Also tested:** the idea's own reasoning, that margins widen when wholesale prices fall, by using the quarter's wholesale price change alone.

## Data used

- **EIA open data (CSV Name).** The keyless history files at https://www.eia.gov/dnav/pet/hist_xls/ were used; the API needs a key.
  - Weekly retail regular petrol to 16 Nov 2026: Lower Atlantic (`EMM_EPMR_PTE_R1X_DPGw`), Central Atlantic (`R1Y`), Midwest (`R20`), Gulf Coast (`R30`), Rocky Mountain (`R40`) and the US average (`NUS`).
  - Daily conventional regular spot price to 17 Nov 2026: US Gulf Coast (`EER_EPMRU_PF4_RGC_DPGd`), and New York Harbor (`EER_EPMRU_PF4_Y35NY_DPGd`) as a check.
- **Murphy's earnings releases (outside source):** 8-K exhibit 99.1 on SEC EDGAR (CIK 1573516), with one URL per quarter in `reported.csv`. No restatements were found against the next year's prior-year column.
- **Store weights (outside source):** stores by state from the 10-K filed 18 Feb 2026, grouped into EIA regions:

  | Region | Stores |
  |---|---|
  | Gulf Coast | 694 |
  | Lower Atlantic | 464 |
  | Midwest | 431 |
  | Central Atlantic | 151 (QuickChek, counted from 2021, when it was bought) |
  | Rocky Mountain | 56 |

- **Not used:**
  - AAA gas prices: it has no download, so it was not scraped.
  - Rack prices (the local terminal price Murphy actually pays): these are sold, not free.

## Method

1. `get_data.py` downloads the EIA files and every 8-K. `build_reported.py` reads the margin from each release.
2. Pump and spot prices are averaged over each quarter, in cents.
3. Four signals were built:
   - A: weighted pump minus Gulf spot (the planned main version);
   - B: weighted pump minus New York spot;
   - C: US pump minus Gulf spot;
   - D: Gulf spot alone.

   Each was tested on two targets: the change from the quarter before and the change from a year earlier. That makes 8 versions.
4. The link is: margin change = a + b × signal change. It is refitted each quarter on earlier quarters only, with at least 8 quarters before the first forecast.
5. The forecasts were compared with the simple forecasts, with and without 2020 to 2023, and by era. "Miss" is the average absolute error, in cpg.

## Results

Change from the quarter before, against "same as last quarter":

| Signal | Quarters (all / without 2020-23) | Signal closer | Miss signal | Miss simple | Correlation of changes |
|---|---|---|---|---|---|
| A weighted pump − Gulf spot | 41 / 25 | 28 / 18 | 3.22 / 2.57 | 5.09 / 4.94 | +0.82 / +0.88 |
| B weighted pump − NY spot | 41 / 25 | 26 / 15 | 3.48 / 3.92 | 5.09 / 4.94 | +0.76 / +0.72 |
| C US pump − Gulf spot | 41 / 25 | 25 / 16 | 3.66 / 3.07 | 5.09 / 4.94 | +0.78 / +0.85 |
| D Gulf spot alone | 41 / 25 | 21 / 13 | 5.27 / 5.15 | 5.09 / 4.94 | −0.13 / 0.00 |

Signal A against both simple forecasts, on the same quarters:

| Period | Quarters | Miss A | Same as last quarter | Same as a year ago | A beats year ago |
|---|---|---|---|---|---|
| All | 38 | 3.34 | 5.32 | 4.84 | 23 |
| Without 2020-23 | 22 | 2.67 | 5.31 | 2.96 | 14 |
| 2016-2019 | 11 | 2.40 | 5.18 | 3.54 | 8 |
| 2020-2023 | 16 | 4.82 | 5.34 | 7.43 | 9 |
| 2024-2026 | 11 | 2.12 | 5.45 | 2.39 | 6 |

What the numbers say:

- **"Same as a year ago" is the better simple forecast for this seasonal margin in calm years,** so it is the real bar to beat.
- **Against "same as last quarter", A won the last 10 quarters out of 10.** The p-value (the chance of a win count this good by luck) is 0.03 for all quarters and 0.04 without 2020 to 2023.
- **Fitting the yearly change directly did worse:** 19 of 38 wins, and a loss without 2020 to 2023 (miss 3.31 against 2.96).
- **The idea's reasoning fails on its own.** The quarter's wholesale price change alone has a correlation of −0.13 with the margin change. The gap itself carries the timing of price moves within the quarter.
- **The levels differ, as expected.** The gap averages 77 cents against a 21-cent margin (because of fuel taxes and Murphy's below-average prices). Each cent the gap moves shows up as about 0.37 cents of margin.

## Lead

- **Company release:** Murphy's first release comes a median of 32 days after the quarter ends (range 17 to 39).
- **Signal:** EIA data are complete within about a week. The test assumes 8 days; files read on 21 Nov 2026 ran to 16 and 17 Nov.
- **Lead:** about 24 days (range 9 to 31).
- **Earlier company disclosures** (a script searched all 151 8-Ks):
  - Q1 2017: a preliminary release on 18 Apr 2017 gave the margin (10.1), after the signal was complete.
  - Q4 2020: a preliminary release on 20 Jan 2021 gave only the total fuel contribution.
  - Q2 2025: an update on 16 Jun 2025 gave the April-May margin (29.6; final 29.2), before the quarter ended, so there was no lead that quarter.
- **Not checked:** earnings-call transcripts, which may give margins for the quarter so far.

## Limits and next steps

- The store weights are from 2025 only.
- Spot prices are not rack prices.
- **Next steps:**
  - One more version using both last quarter's and last year's margin would be a ninth version, so trust only a clear win.
  - Track A live for 8 quarters against "same as a year ago".
