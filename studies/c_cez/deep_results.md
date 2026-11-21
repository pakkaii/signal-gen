# CEZ deep test: total generation and EBITDA

## Verdict

**build with caution:** for total generation, a forecast that scales Czech grid data by CEZ's latest share of each source roughly halves the simple forecast's miss (0.39 against 0.75 TWh over 27 quarters) and held up on the holdout (5 of 8 wins, 0.49 against 0.92), but it won only 10 of 15 quarters outside 2020 to 2023, short of the 70% bar. For EBITDA, free market data alone is a **skip**: it did worse than "same as a year ago" and worse than CEZ's own outlook. Only a model built on CEZ's outlook helped, and that is the company's information, not a free signal.

- **Best forecaster found (generation):** "A1b", no fitting at all. Its miss is 32% below the Stage 1 solo signal's over all 27 quarters (0.39 against 0.57), but no better on the holdout (0.49 against 0.47).
- **Best forecaster found (EBITDA):** an average of a lasso and a random-forest model, about 60 to 90% driven by CEZ's outlook. Miss 4.5 CZK bn against 6.5 (simple) and 5.2 (outlook used directly); holdout 8 of 8.
- **Multiple-testing warning:** 28 forecasters (14 per figure), each fitted twice, 56 runs, plus 3 in Stage 1. Two forecasters per figure were named before the holdout; only those count. One unnamed model (A5) beat the named one on the holdout and outside 2020 to 2023; that is treated as luck.

## Terms

- **Generation:** gross electricity produced by CEZ Group, TWh a quarter. **EBITDA:** operating profit before depreciation, CZK bn a quarter. CEZ reports both as running totals, so single quarters are derived by subtraction.
- **Simple forecast:** the harder of three, chosen on the quarters before the holdout. Generation: "same year-on-year growth as last quarter". EBITDA: "same as a year ago".
- **Walk-forward:** each quarter is forecast by a model fitted only on earlier quarters.
- **Holdout:** the last eight quarters (Q4 2024 to Q3 2026), hidden while every choice was made, then scored once.
- **Win:** a quarter where the forecast was closer than the simple forecast. **Miss:** average absolute error.
- **Outlook-implied quarter:** CEZ's full-year EBITDA outlook midpoint, minus what it has already reported that year, shared over the remaining quarters in last year's proportions.

## What was tested

47 reported quarters (Q1 2015 to Q3 2026). Every forecaster predicts the change on the same quarter a year earlier. **Periods:** 16 quarters (2016 to 2019) are training only for the models; 27 quarters (Q1 2020 to Q3 2026) are tested by everything: 19 before the holdout and 8 in it. Combinations (12 training quarters) are also tested on 2019. "Without 2020 to 2023", refitted, leaves 15 quarters for combinations and only 11 for the models (3 before the holdout).

**Stage 2 combinations, chosen before any result was seen:**

| | Inputs | Why it should help |
|---|---|---|
| Solo | Czech nuclear and lignite output | Stage 1 signal |
| A1a, A1b | Each Czech source times CEZ's share of it a year ago (a) or last quarter (b); no fitting | CEZ's share of Czech coal fell from about 75% to 60% as plants were sold |
| A2 | Adds gas and hydro output | The rest of CEZ's fleet |
| A3 | Adds lignite and gas-plant margins (power price minus carbon and gas cost) | Margins decide how hard plants run |
| A4 | Adds heating degree days and Czech demand | Cold quarters need more output |
| A5 | Adds CEZ's own non-nuclear change last quarter | Tests what CEZ's last report already tells |
| A6 | Solo fitted on the last 12 quarters only | Stage 1 found recent fits work better |
| B solo | Nuclear plus lignite output | Volume alone |
| B1 to B4 | Output valued at this quarter's price; at the previous four quarters' average price (a stand-in for forward sales); carbon cost; gas price | CEZ sells ahead at fixed prices |
| B5 to B7 | The outlook-implied quarter, alone, with spot value, with CEZ's last change | Does free data add to CEZ's outlook? |

**Dropped:** generation abroad (CEZ's share of Polish coal is tiny and the Romanian wind farms were sold in 2021; the year-ago residual covers it); reactor outage schedules (Energy-Charts already gives nuclear output to 0.01 TWh); river flow (hydro output is measured directly); true forward prices and CEZ's hedged prices (no free scriptable history); CEZ's generation outlook (stated in only two press releases); ENTSO-E plant-level data (needs a registered token).

**Stage 3:** ridge, lasso, tree (depth 2), random forest (200 trees, depth 3), gradient boosting (50 trees, depth 2, rate 0.05) and an average of the best linear and best tree model, on 11 inputs (generation) or 10 (EBITDA), cut to two to five per training window.

**Named before the holdout:** generation: A1b for both lead lengths. EBITDA: the solo volume signal (free data only) and the lasso and forest average (may use CEZ's disclosures).

## Data used

- **Energy-Charts** (CSV name): Czech generation by source from the API, as in Stage 1; hourly Czech day-ahead price and EU carbon auction price from the site's chart files, `https://www.energy-charts.info/charts/price_spot_market/data/cz/year_YYYY.json` (not the documented API).
- **World Bank Pink Sheet** (CSV name): European gas price, monthly.
- **Open-Meteo** (outside source), https://archive-api.open-meteo.com: Prague daily temperature.
- **CEZ results spreadsheets** on cez.cz, Q1 2018 to Q3 2026: generation by source and EBITDA. 2017 comes from the 2018 files' prior-year columns; 2015 and 2016 EBITDA from the 2016 results presentations (one decimal).
- **CEZ's EBITDA outlook** at each of 44 releases since March 2016: press releases and presentations on cez.cz, one URL each in `data/guidance_collected.csv`. The March 2021 figure covers "strategic assets" only.

## Results

Wins against the harder simple forecast, and average miss.

**A. Total generation (TWh)**

| Forecaster | All 27 | Without 2020-23 | Holdout (8) |
|---|---|---|---|
| Simple | –, 0.75 | –, 0.73 (15) | –, 0.92 |
| Solo | 18, 0.57 | 9 of 15, 0.46 | 6, 0.47 |
| A1a year-ago shares | 14, 0.70 | 7 of 15, 0.51 | 6, 0.29 |
| **A1b last-quarter shares *(named)*** | 19, 0.39 | 10 of 15, 0.42 | 5, 0.49 |
| A2 all sources | 12, 0.66 | 10 of 15, 0.37 | 6, 0.49 |
| A3 margins | 17, 0.52 | 7 of 15, 0.60 | 6, 0.58 |
| A4 weather, demand | 16, 0.65 | 11 of 15, 0.51 | 6, 0.48 |
| A5 own disclosure | 20, 0.43 | 12 of 14, 0.26 | 6, 0.35 |
| A6 last 12 quarters | 11, 0.70 | 7 of 15, 0.52 | 6, 0.51 |
| Ridge / lasso | 18, 0.57 | 6 and 7 of 11, 0.52 / 0.55 | 7, 0.39 / 0.38 |
| Tree / forest / boosting | 14 / 17 / 17, 0.75 / 0.63 / 0.59 | 6 / 8 / 8 of 11 | 6 each, 0.46 / 0.44 / 0.41 |
| Average of ridge and boosting | 16, 0.56 | 7 of 11, 0.54 | 6, 0.36 |

By era, A1b: 2020 to 2023, 13 of 16 (0.32 against 0.74); 2024 to 2026, 6 of 11 (0.49 against 0.76).

**B. Group EBITDA (CZK bn; average quarter 27.6)**

| Forecaster | All 27 | Without 2020-23 | Holdout (8) |
|---|---|---|---|
| Simple: same as a year ago | –, 6.49 | –, 3.72 (15) | –, 4.32 |
| CEZ outlook-implied quarter | 14, 5.23 | 6 of 15, 3.60 | 3, 3.78 |
| **Solo: volume *(named, free data)*** | 12, 6.79 | 6 of 15, 3.94 | 3, 4.60 |
| B1 spot value and carbon | 12, 7.38 | 8 of 15, 4.30 | 3, 4.76 |
| B2 forward stand-in | 9, 7.91 | 6 of 11, 4.73 | 1, 6.50 |
| B3 spot and forward | 10, 7.99 | 5 of 11, 4.79 | 3, 5.44 |
| B4 spot and gas | 12, 7.40 | 3 of 15, 4.34 | 3, 4.82 |
| B5 outlook, refitted | 17, 4.42 | 10 of 15, 2.92 | 6, 2.10 |
| B6 outlook and spot value | 16, 5.05 | 12 of 15, 3.20 | 6, 2.46 |
| B7 outlook and last change | 17, 4.79 | 8 of 15, 3.97 | 6, 2.32 |
| Ridge / lasso | 14 / 18, 5.34 / 4.83 | 5 of 11 each | 5 / 7, 2.85 / 2.22 |
| Tree / forest / boosting | 17 / 19 / 16, 5.55 / 4.99 / 5.16 | 6 of 11 each | 4 / 7 / 6 |
| **Average of lasso and forest *(named)*** | 19, 4.50 | 5 of 11, 3.85 against 4.10 | 8, 2.41 |

What the numbers say:

- **Generation.** CEZ's share is the whole problem: nuclear is steady at 1.06 times the grid figure, while its share of Czech coal moves about 4% a quarter, gas 18% and hydro 7%. Using last quarter's shares beat every fitted model before the holdout. The named forecaster fails the edge test narrowly: 70% of 27 quarters, but 67% without 2020 to 2023 and 55% in 2024 to 2026. Its two worst quarters are Q1 2021 (1.6 TWh, when CEZ's coal share dropped from 0.77 to about 0.59 of the Czech total) and Q4 2024 (1.3).
- **Inputs that mattered (generation):** nuclear output (picked in all 27 training windows), CEZ's own last non-nuclear change (20), lignite (17), hard coal (11). Prices, weather and demand were almost never picked.
- **EBITDA.** No free-data forecaster beat "same as a year ago" on average. The forward-price stand-in was the worst. CEZ's outlook used directly is better than the simple forecast but ran below the actual in 85% of quarters, by 4.5 CZK bn on average: CEZ guides cautiously. Refitting corrects that, which is all the models do: the outlook carried 60 to 95% of each model's weight, last year's carbon cost most of the rest.
- **The named EBITDA model** beat the outlook-implied quarter in 18 of 27 quarters (6 of 8 on the holdout) but won only 5 of 11 outside 2020 to 2023, where the test is too short to mean much. Adding spot value to the outlook (B6) made it worse than the outlook alone (B5).

## Lead

- Grid, price and carbon data are complete a day after quarter end; gas price about 5 days; weather about 7. CEZ reports 38 to 45 days after quarter end for Q1 to Q3 and 71 to 81 days for Q4. Lead: about 40 days (generation), about 35 (EBITDA model).
- The outlook used for a quarter is published 51 to 133 days before that quarter's results.

## Limits and next steps

- Only 27 tested quarters, 16 of them in 2020 to 2023; "without 2020 to 2023 before the holdout" is 7 quarters for combinations and 3 for models.
- The solo signal's holdout quarters were already seen in Stage 1. One revision was made before the holdout: the outlook history was extended back to 2016.
- Dollar gas prices are treated as euros, and EBITDA is in koruna while prices are in euros.
- Worth trying next: A5 as a named forecaster on future quarters; ENTSO-E plant-level output (free token) to replace the share guess; CEZ's published hedged prices and volumes, read from its presentations, as the EBITDA driver instead of the spot-price stand-in.

Scripts: `deep_get_data.py`, `deep_build_reported.py` (reads the spreadsheets, about a minute), `deep_analyse.py` (about 40 seconds; `--no-holdout` hides the last eight quarters). Outputs: `features.csv`, `deep_summary.csv`, `deep_forecasts.csv`, `deep_importance.csv`, `data/deep_analyse_output.txt`.
