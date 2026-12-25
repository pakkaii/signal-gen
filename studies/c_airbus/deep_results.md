# Airbus deep test: can anything improve on price-weighted deliveries?

> **Later correction ([source check of 25 December 2026](../SOURCE_CHECK_2026-12-25.md)):** lowered to **too few quarters** (11 outside 2020 to 2023; 12 are needed), and Airbus's site terms bar copying its files without a written agreement.

## Verdict

**worth building:** the solo signal (price-weighted deliveries) passed the holdout on commercial aircraft revenue: 6 of the last 8 quarters won, with an average miss of 393 against 1,301 EUR million for the simple forecast, about 20 days before results (about 38 for the fourth quarter). Nothing added to it was reliably better, so the plain Stage 1 signal is the forecaster to build. One caveat: only 11 tested quarters fall outside 2020 to 2023 (9 won), one short of the 12 the rule asks for.

- **Best forecaster found:** the solo signal itself. The forecaster named before the holdout with the full lead (the no-fit version) was 18% better before the holdout (451 against 553) and 20% worse on it (472 against 393). The one named with a peer's report (Hexcel) was worse than solo throughout and cuts the lead to about 9 days.
- **Operating profit (new figure): promising but too few quarters to trust.** A no-fit forecast won 12 of 15 quarters and 7 of 8 on the holdout (miss 196 against 297), but only 7 quarters came before the holdout and six quarters of history could not be fetched.
- **Multiple-testing warning:** 19 forecasters (14 for revenue, 5 for profit), each fitted with and without 2020 to 2023, 38 runs, plus 2 in Stage 1. Three that were *not* named did better than solo on the holdout (exchange rate, own-disclosure, plain count); that is treated as luck until new quarters confirm it.

## Terms

- **Segment revenue:** quarterly sales of the commercial aircraft business, EUR million (5,000 to 19,000 a quarter). **EBIT Adjusted:** its operating profit before one-off charges.
- **Solo signal:** deliveries by aircraft family times fixed relative prices, against the same quarter a year earlier.
- **Simple forecast:** "same as a year ago" (miss 1,480). "Same growth as last quarter" was worse (2,402), so a year ago is the harder one; Stage 1 led with the easier one.
- **Walk-forward:** each quarter is forecast by a model fitted only on earlier quarters. **Holdout:** the last eight quarters (Q4 2024 to Q3 2026), hidden while choices were made, scored once.
- **Win:** a quarter where the forecast was closer than the simple forecast. **Miss:** average absolute error, EUR million.

## How many quarters

- Signal: 33 quarters (Q3 2018 to Q3 2026).
- Combinations (12 training quarters): **21 tested**, 13 before the holdout.
- Machine-learning models (16 training quarters): **17 tested**, 9 before the holdout; choosing between models on 9 quarters is close to a coin toss.
- Without 2020 to 2023, refitted: only **5 tested** (1 for models), so that cut cannot be judged. The nearest substitute is 2024 to 2026 (11 quarters).
- Operating profit: 27 quarters, **15 tested**, 7 before the holdout; no machine-learning stage was run on it.

## What was tested

**Stage 2 combinations**, chosen and justified before any result was seen. Each is a straight-line model of revenue growth on a year earlier.

| | Inputs | Why it should help |
|---|---|---|
| C1 | Single-aisle and wide-body deliveries separately | Lets the data set the relative price instead of 2018 list prices |
| C2 | Deliveries; dollars per euro this quarter and a year before | Aircraft are priced in dollars; hedging delays the effect |
| C3 | Deliveries; fourth-quarter flag | Year-end bunching and services |
| C4 | Deliveries; last quarter's and last year's gap between revenue growth and delivery growth | Services, price rises and leased aircraft persist |
| C5 | Deliveries; Hexcel's sales growth, when released first | A supplier (carbon fibre, mostly for the A350) that reports earlier |

Two reference versions: plain delivery count, and Stage 1's no-fit version (deliveries times revenue per delivery over the last four quarters).

**Dropped:** mix inside families (A321 share) and month-of-quarter timing: model-level, dated deliveries are only in the 2026 file, and the older archives answer scripts with a bot-protection page. Guidance: Airbus guides on yearly deliveries and group profit, not quarterly revenue, and actual deliveries are public before results, so part 2 of the edge definition has nothing to test. Safran, GE and Spirit: no usable free filings, or they report after Airbus.

**Stage 3 models:** ridge, lasso, a depth-2 tree, a forest (200 trees, depth 3), boosting (50 trees, depth 2, rate 0.05) and an average of the best linear and best tree model, on ten inputs. Each window kept the solo signal plus one to three other inputs (one per eight training quarters).

**Named before the holdout:** full lead, the no-fit version; with a peer, C5. For profit, P4.

## Data used

- **Airbus releases and deliveries file:** as in Stage 1.
- **Segment EBIT Adjusted:** transcribed from the same releases, 2017 to 2026 (`data/ebit_*.csv`). Five (Q1 2019 to Q1 2020) could not be read; eight were read from another airbus.com copy, noted per row.
- **ECB euro reference rates** (outside source, free, no key): https://www.ecb.europa.eu/stats/eurofxref/eurofxref-hist.zip
- **Hexcel** (outside source): quarterly sales and results 8-K dates from SEC EDGAR, CIK 717605.

`features.csv` gives every input by quarter with the date it became public (deliveries file: a rule, quarter end plus 9 days; release dates: recorded).

## Results: revenue

Wins against "same as a year ago" and average miss, EUR million.

| Forecaster | All 21 | 2024-26 (11) | Without 2020-23, refitted (5) | Holdout (8) |
|---|---|---|---|---|
| Simple: same as a year ago | –, 1,480 | –, 1,106 | –, 1,561 | –, 1,301 |
| **Solo: weighted deliveries** | 18, 492 | 9, 330 | 4, 471 | 6, 393 |
| C1 split | 16, 704 | 7, 498 | 4, 585 | 6, 513 |
| C2 exchange rate | 17, 486 | 9, 351 | 5, 285 | 8, 341 |
| C3 fourth quarter | 18, 508 | 9, 352 | 4, 540 | 6, 418 |
| C4 own disclosure | 19, 506 | 10, 302 | 4, 512 | 8, 260 |
| C5 peer *(named, short lead)* | 18, 553 | 9, 362 | 4, 501 | 6, 424 |
| Plain delivery count | 19, 411 | 9, 262 | 4, 375 | 7, 294 |
| No-fit *(named, full lead)* | 16, 459 | 7, 464 | 3, 537 | 5, 472 |

Models, on their 17 quarters (solo there: 14 wins, miss 556), all quarters then holdout: ridge 15 wins, 499, then 7 of 8, 290; lasso 15, 502, then 7, 290; tree 11, 1,069, then 6, 669; forest 10, 1,133, then 5, 1,098; boosting 11, 926, then 6, 755; average of ridge and boosting 13, 671, then 6, 509. All rows are in `deep_summary.csv`.

- **The solo signal meets every bar that can be measured:** 86% of 21 quarters, 9 of 11 since 2024, 6 of 8 on the holdout, a third of the simple forecast's miss. Its holdout quarters were already seen in Stage 1.
- **Neither named forecaster beat it on the holdout.**
- **Which inputs mattered:** the models kept the delivery signal in all 17 windows with about 90% of the weight, the exchange rate in 16 (about 6%) and Hexcel in 10 (about 3%). Nothing else was picked. The exchange rate has the expected sign: a 10% stronger dollar goes with about 5% more euro revenue, and about 3% more a year later.
- **Price weights add nothing:** the plain count did at least as well as the weighted count in every cut.
- **Tree models were the worst,** as in the pilot. Ridge and lasso beat solo on the holdout but not before it.
- **Worth watching, not yet believed:** the exchange rate (C2) and own-disclosure (C4) won 8 of 8 on the holdout but were behind solo before it.

## Results: operating profit

Target: the segment's EBIT Adjusted, as a change on the year-earlier figure. The harder simple forecast is again "same as a year ago".

| Forecaster | All 15 | Before holdout (7) | Holdout (8) |
|---|---|---|---|
| Simple: same as a year ago | –, 297 | –, 264 | –, 325 |
| P-solo: revenue change implied by deliveries | 9, 312 | 3, 459 | 6, 184 |
| P1 single-aisle and wide-body split | 8, 350 | 3, 405 | 5, 301 |
| P2 with exchange rate | 9, 356 | 3, 531 | 6, 203 |
| P3 with last quarter's profit change | 9, 313 | 3, 449 | 6, 194 |
| **P4 no-fit: last year's margin times deliveries-implied revenue** *(named)* | 12, 196 | 5, 190 | 7, 202 |

P4 passes the numeric bars, but on 15 quarters, and 2020 to 2023 cannot be separated. Its miss is about 15% of a typical quarter's profit.

## Lead

- Deliveries file: 8 to 9 days after quarter end. Results: a median 20 days later for Q1 to Q3, 38.5 for Q4.
- Hexcel reported before Airbus in 32 of 33 quarters, by a median 9 days (0 to 29). Anything using it has a lead of about 9 days.

## Limits and next steps

- The 2020 to 2023 cut rests on 11 quarters; treat the verdict as conditional on the next few quarters.
- Next: fetch the five missing 2019 to 2020 releases by hand to lengthen the profit history to 33 quarters; download the older monthly delivery files by hand for model mix and timing; re-score C2, C4 and P4 on new quarters before using them.

Scripts: `deep_get_data.py`, `deep_analyse.py` (about 15 seconds; `--no-holdout` hides the last eight quarters). Outputs: `features.csv`, `deep_summary.csv`, `deep_forecasts.csv`, `deep_importance.csv`, `data/deep_output.txt`.
