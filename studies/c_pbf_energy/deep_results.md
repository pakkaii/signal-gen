# PBF Energy deep test: can anything improve on the crack spread?

## Verdict

**build with caution:** nothing tested has an edge under the protocol's four-part definition. The forecaster chosen before the holdout (a lasso model leaning on Valero's earlier-reported margin) had the smallest average miss before the holdout (1.88 dollars a barrel against 2.44 for the solo crack spread) but did worse than the solo signal on the last eight quarters (2.93 against 2.26, and only 4 wins of 8). The plain crack spread from Stage 1 remains the forecaster to use: it roughly halves the simple forecast's miss, 28 days ahead, but wins only about half the quarters.

- **Best forecaster found:** none reliably better than the solo signal. Over all 31 tested quarters the chosen model's miss was 2.15 against 2.39 (10% better); on the holdout it was 30% worse.
- **Multiple-testing warning:** 20 forecasters were tried, each fitted twice (with and without 2020 to 2023), 40 runs, plus 4 regional tests in Stage 1. One model that was *not* chosen beforehand (ridge on changes) clears every numeric bar; with 20 tried, that is treated as luck.

## Terms

- **Gross refining margin per barrel:** what PBF earns on each barrel before running costs.
- **Crack spread:** fuel price minus crude oil price, per barrel. The solo signal is the crack in PBF's four regions, weighted by barrels processed.
- **Simple forecast:** "same as last quarter" (average miss 4.17). "Same as a year ago" was worse (7.50), so last quarter is the harder one to beat.
- **Walk-forward:** each quarter is forecast by a model fitted only on earlier quarters.
- **Holdout:** the last eight quarters (Q4 2024 to Q3 2026), hidden while every choice was made, then scored once.
- **Win:** a quarter where the forecast was closer than the simple forecast. **Average miss:** average absolute error in dollars a barrel.

## What was tested

Reported margin for Q4 2014 to Q3 2026 (48 quarters). The first 16 quarters with a signal (2015 to 2018) are training only; 31 quarters (Q1 2019 to Q3 2026) are tested, all forecasters on the same quarters.

**Stage 2 combinations**, chosen and justified before any result was seen. Each is a straight-line model of the quarter's margin change on two or three inputs:

| | Inputs added to the crack | Why it should help |
|---|---|---|
| C1 | Gasoline crack and diesel crack separately | PBF's product mix is not the fixed half-and-half of the benchmark |
| C2 | Brent minus WTI; Brent minus US refiners' imported crude cost | PBF buys heavy, sour crude at a discount the benchmark ignores |
| C3 | Henry Hub natural gas price | Gas is a refinery's main energy cost |
| C4 | Regional refinery utilisation; US gasoline and diesel stocks against a year earlier | Busy refineries and low stocks mean tight markets |
| C5 | PBF's own last margin change and last capture rate (margin divided by crack) | Shows whether free data adds to what PBF already said |
| C6 | Valero's refining margin per barrel, when released before PBF's | A peer with the same markets, reporting first |
| C7 | The crack shifted one month earlier | Crude is bought weeks before products are sold |

**Dropped:** renewable fuel credit (RIN) prices (EPA publishes them only in an interactive dashboard, with no file a script can fetch); Maya crude (EIA's keyless file stops in November 2025); Chicago and regional crude prices (not in the keyless files); PBF's throughput guidance (it changes only the regional weights, which Stage 1 showed do not matter). PBF gives no guidance on the margin itself, so part 2 of the edge definition has nothing to test.

**Stage 3 models:** ridge, lasso, a shallow tree, a random forest, gradient boosting, and an average of the best linear and best tree model, on all twelve inputs. Inside each training window the inputs were cut to the few most related to the margin (two at first, five by the end: one per eight training quarters) and each model's settings were picked on that window alone. Two targets were tried: the margin level and its quarter-on-quarter change. **Chosen before the holdout: the level** (average miss across models 2.53 against 2.61), with lasso as the nominated forecaster, and C3 as the best one that keeps the full 28-day lead.

## Data used

- **EIA keyless history files** (CSV name: EIA open data; EIA Weekly Petroleum Status Report), https://www.eia.gov/dnav/pet/hist_xls/ and /ng/hist_xls/: the Stage 1 spot prices, plus Henry Hub gas (RNGWHHD), weekly refinery utilisation for PADD 1, 2, 3 and 5 (EIA's regions: East Coast, Midwest, Gulf Coast, West Coast), weekly US gasoline and distillate stocks, and the monthly cost of imported crude to US refiners (R1300____3).
- **Valero earnings releases** (outside source): exhibit 99.1 of each results 8-K on SEC EDGAR, CIK 1035002, 48 quarters.
- **PBF releases:** as in Stage 1.

`features.csv` has every input by quarter and the date each became public. Release dates are recorded from filings; the EIA dates are rules (daily prices 3 days after quarter end, weekly report the following Wednesday, import cost about 51 days after its month, which is why only months up to one before quarter end are used).

## Results

Wins against "same as last quarter" and average miss in dollars a barrel. "Without 2020-23" is refitted with those years removed from training and testing.

| Forecaster | All 31: wins, miss | Without 2020-23 (15): wins, miss | Holdout (8): wins, miss |
|---|---|---|---|
| Simple: same as last quarter | –, 4.17 | –, 3.24 | –, 4.35 |
| Solo: weighted crack | 17, 2.39 | 7, 2.27 | 4, 2.26 |
| Solo: plain-average crack | 21, 2.43 | 12, 2.12 | 4, 2.28 |
| C1 product split | 20, 2.43 | 8, 2.44 | 4, 2.06 |
| C2 crude discounts | 19, 2.48 | 9, 2.64 | 4, 2.48 |
| C3 natural gas *(chosen, full lead)* | 21, 2.23 | 7, 2.67 | 4, 2.84 |
| C4 activity | 18, 2.39 | 10, 2.15 | 5, 2.05 |
| C5 own disclosure | 21, 2.61 | 8, 2.37 | 5, 2.36 |
| C6 peer (Valero) | 21, 2.44 | 12, 1.91 | 6, 2.38 |
| C7 one-month lag | 19, 2.31 | 9, 2.20 | 4, 2.34 |
| Ridge, level | 22, 2.18 | 10, 1.88 | 4, 2.99 |
| **Lasso, level *(chosen)*** | 21, 2.15 | 10, 1.92 | 4, 2.93 |
| Tree, level | 22, 3.19 | 8, 3.44 | 6, 3.95 |
| Forest, level | 21, 2.94 | 10, 3.07 | 4, 3.28 |
| Boosting, level | 20, 3.07 | 10, 2.71 | 3, 2.92 |
| Average of lasso and forest, level | 23, 2.32 | 11, 2.13 | 4, 2.40 |
| Ridge, change | 24, 2.31 | 12, 2.29 | 5, 2.13 |
| Lasso, change | 23, 2.35 | 11, 2.26 | 5, 2.27 |
| Tree, change | 21, 2.92 | 9, 2.67 | 3, 3.02 |
| Forest, change | 23, 2.43 | 11, 2.18 | 6, 1.68 |
| Boosting, change | 24, 2.43 | 9, 2.01 | 6, 1.55 |

By era, average miss (simple / solo / chosen lasso): 2019, four quarters: 1.75 / 1.77 / 0.45. 2020 to 2023, sixteen quarters: 5.04 / 2.58 / 2.31. 2024 to 2026, eleven quarters: 3.78 / 2.34 / 2.54. All rows are in `deep_summary.csv`.

What the numbers say:

- **Every forecaster beats the simple forecast on average miss, in every cut; none does so reliably.** That is the Stage 1 finding again.
- **The chosen model fails the edge test:** 68% of quarters won (70% needed), 67% without 2020 to 2023, and 4 of 8 on the holdout.
- **Which inputs mattered:** Valero's margin was picked in all 31 training windows and carried about 60 to 85% of each model's weight. The lagged crack (29 windows), the crack itself (23) and the diesel crack (15) took the rest. Natural gas, crude discounts, stocks and PBF's own last quarter were never picked.
- **Why the peer disappointed at the end:** PBF's margin fell far below Valero's in 2025 (5.96 against 9.78 in Q1) and caught up in 2026 (34.56 against 39.24 in Q3). A model trained on the old gap overshot. In Q1 2026 every signal-based forecaster missed by 3.0 dollars or more: the crack rose and PBF's margin fell.
- **Natural gas (C3)** was the best combination before the holdout and among the worst on it: a typical chance fit.
- **Ridge on changes** passes all four tests on paper (24 of 31, 12 of 15, 5 of 8 on the holdout, miss 2.13) but improves on the solo miss by only 3% overall, and was not the choice made beforehand.

## Lead

- Solo crack and C1, C3, C7: complete about 3 days after quarter end; PBF reports a median 31.5 days after. Lead about 28 days.
- C4: about 5 days after quarter end. C2: the import cost arrives a median 11 days before PBF reports (as few as 6; its date is an estimate).
- Anything using Valero: Valero reported before PBF in 42 of 48 quarters, by a median of 7 days (1 to 21). In the other six, including Q1 and Q2 2026 when both reported on the same day, the models fall back on the crack. So the lead of every Stage 3 model is about 7 days, not 28.

## Limits and next steps

- Only 31 tested quarters, 16 of them in 2020 to 2023; "without 2020-23, before the holdout" is 7 quarters and means little.
- The solo signal's own holdout quarters were already seen in Stage 1.
- Worth one more try only with better inputs: Chicago and West Coast crude prices and RIN costs (EIA's free keyed API, or a hand download of EPA's RIN table). Otherwise use the solo crack for direction and size of big moves, and do not trust it in quiet quarters.

Scripts: `deep_get_data.py`, `deep_analyse.py` (about five minutes; `--no-holdout` hides the last eight quarters). Outputs: `features.csv`, `deep_summary.csv`, `deep_forecasts.csv`, `deep_importance.csv`.
