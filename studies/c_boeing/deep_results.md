# Boeing deep test: do price-weighted deliveries forecast Commercial Airplanes revenue?

**Later note (26 December 2026): the pass stands on the signal, against stronger simple forecasts (26 of 31).** Our list prices and four-quarter average add nothing sure: counting each wide-body as two does as well. See the [recheck](../recheck_passes/findings/boeing.md).

> **Later note ([source check of 25 December 2026](../SOURCE_CHECK_2026-12-25.md)):** the pass stands. It also holds with weights that need no list prices.

## Verdict

**worth building:** price-weighted deliveries forecast Boeing's Commercial Airplanes revenue far better than either simple forecast, in every period tested. The forecaster named before the holdout (weighted deliveries times the average revenue per weighted delivery of the last four quarters) won 39 of 47 quarters (83%), 26 of 31 outside 2020 to 2023, 19 of 24 outside 2020 to 2023 and outside the flagged quarters, and 8 of 8 on the holdout, where its average miss was $190 million against $3,332 million for "same as a year ago" (and $1,882 million for "same as last quarter"). The lead is a median 15 days (8 to 22).

- **Best forecaster found:** the named one. It improves on the plain solo signal (last quarter's ratio) by 24% over all quarters (miss 567 against 743) and by half on the holdout (190 against 380).
- **One caution about what this is worth:** the deliveries are Boeing's own published figures and every analyst has them. The test shows the forecast is close to what Boeing reports; it does not show it is closer than the market's expectation.
- **Multiple-testing warning:** 10 forecasters (7 with no fitting, 3 fitted), 13 runs. The result does not rest on picking the best: every one of the 10 beat the simple forecast in every period shown.

## Terms

- **Commercial Airplanes (BCA) revenue:** quarterly sales of Boeing's airliner business, $1.6 to $17.7 billion a quarter; about 44% of group revenue in the third quarter of 2026 (10,720 of 24,188). Boeing books the sale when the aircraft is handed over.
- **Weighted deliveries:** each delivery counted at its model's list price relative to a 737 (737 = 1.00, 767 = 1.81, 787 = 2.42, 777 = 3.00, 747 = 3.45). The prices are Boeing's last published list (2019), fixed in advance; only their ratios matter.
- **Revenue per weighted delivery ("the ratio"):** revenue divided by weighted deliveries, about $50 million.
- **Simple forecasts:** "same as a year ago" and "same as last quarter". The harder one before the holdout, on unflagged quarters, was "same as a year ago" (miss 1,419 against 1,541), so it is the yardstick. On the holdout "same as last quarter" was the harder one, so results against it are given too.
- **No-fit forecaster:** arithmetic only, no model trained. **Holdout:** the last eight quarters (Q4 2024 to Q3 2026), hidden while choices were made and scored once.
- **Win:** a quarter where the forecast was closer than the simple forecast. **Miss:** average absolute error. **Direction:** share of quarters where the forecast was on the right side of the simple forecast.
- **Flagged quarters:** 18 quarters listed in `scope_changes.csv` before any modelling: the 737 MAX grounding (Q1 2019 to Q4 2020, including $5.6 billion and $2.6 billion of customer compensation taken off revenue), the 787 delivery halts (Q1 2021 to Q3 2022), the door-plug accident quarter (Q1 2024) and the strike (Q3 and Q4 2024). Large programme charges (747 in 2015, 777X in 2020 and 2024) are listed but not excluded: they are costs and do not touch revenue.

## Data used

- **Revenue and deliveries by model:** Boeing's earnings press releases filed with the SEC (8-K, exhibit 99.1), read by script, 48 quarters, Q4 2014 to Q3 2026. Each release prints the quarter's revenue with the year-ago comparative, and deliveries of the 737, 747, 767, 777 and 787 for the quarter and year to date. The script checks that the models add to the total and the quarters add to the year to date. Quartr was not needed.
- **Date each quarter's deliveries became public:** Boeing does not file its deliveries release with the SEC. The dates come from the news list of Boeing's investor site (robots file allows it with a 10-second delay): 45 of 48 found, 3 estimated at quarter end plus 10 days (Q3 2016, Q2 2018, Q4 2023) and marked in `deliveries.csv`. The delivery counts themselves are as printed in the earnings release, not the deliveries release (not compared line by line; the Q3 2019 earnings release footnotes one 777 that differs between the two).
- **Military derivatives:** Boeing's 737 and 767 counts include aircraft handed to its own defence arm to become P-8 patrol aircraft and KC-46 tankers; the quarterly report shows them in brackets (Q3 2026: 1 of 124 737s, 6 of 10 767s). They stay in the count here, because segment revenue includes the sale to the defence arm.
- **Airbus deliveries** (cross-check input): from `studies/c_airbus`, from Q3 2017.
- **List prices:** outside source. The 747 and 767 figures were checked against Wikipedia's quotation of Boeing's price page; the 737, 777 and 787 figures were typed from memory of the same 2019 list. The 777 and 787 prices were checked later (25 December 2026); for the 737 only one variant was.

## First check: is the ratio steady?

| Quarters | Ratio moves per quarter (median) | Revenue moves per quarter (median) |
|---|---|---|
| All 47 | 4.3% | 13.2% |
| Unflagged, 26 | 2.5% | 9.4% |
| Flagged involved, 21 | 9.3% | 34.3% |
| 2015 to 2018, 16 | 2.4% | 9.2% |
| 2024 on, unflagged, 6 | 2.2% | 15.2% |

Outside the flagged quarters the ratio moves about a quarter as much as the revenue being forecast, and year on year it moves 2.9% against revenue growth of 6.9%. It drifted down about 1% a year: about $55 million in 2015 and 2016, $53 million in 2017 and 2018 (services left the segment in 2017 and comparatives were restated), $42 to $49 million during the disruption, $50 to $51 million in 2025 and 2026. The distortions are visible: the ratio was 25 in Q2 2019 (compensation) and 37 in Q2 2020. Without price weights the ratio moves 4.1% a quarter instead of 2.5%.

## Results

Wins against "same as a year ago" and average miss, $ million.

| Forecaster | All 47 | Outside 2020-23 (31) | Outside 2020-23, unflagged (24) | 2015-18 (16) | 2024 on (11) | Holdout (8) |
|---|---|---|---|---|---|---|
| Simple: same as a year ago | –, 2,362 | –, 2,363 | –, 1,659 | –, 1,002 | –, 2,907 | –, 3,332 |
| Simple: same as last quarter | 24, 1,889 | 15, 1,998 | 11, 1,462 | 6, 1,335 | 6, 2,152 | 5, 1,882 |
| 1 Solo: last quarter's ratio | 41, 743 | 28, 800 | 21, 467 | 13, 507 | 11, 366 | 8, 380 |
| **2 Four-quarter average ratio (named)** | 39, 567 | 26, 572 | 19, 353 | 11, 470 | 11, 192 | 8, 190 |
| 3 Last year's revenue times delivery growth | 40, 664 | 28, 556 | 21, 376 | 13, 414 | 11, 308 | 8, 373 |
| 4 Plain count, four-quarter ratio | 35, 940 | 25, 786 | 18, 608 | 10, 745 | 11, 431 | 8, 464 |
| 5 Drift-adjusted ratio | 37, 913 | 25, 823 | 18, 523 | 10, 567 | 11, 403 | 8, 481 |
| S Fitted line on delivery growth (36 tested) | 31, 861 | 19 of 20, 721 | 12 of 13, 347 | 4 of 5, 411 | 11, 302 | 8, 357 |
| 6 Fitted, plus Airbus deliveries (21 tested) | 17, 1,067 | 11 of 11, 343 | 8 of 8, 326 | – | 11, 343 | 8, 412 |
| 7 Ridge, three inputs (23 tested) | 18, 715 | 11 of 11, 296 | 8 of 8, 350 | – | 11, 296 | 8, 333 |

- **In points of growth,** the named forecaster missed by 6.6 points over all quarters, 2.7 outside 2020 to 2023 and unflagged, and 2.5 on the holdout, against 33.6, 21.2 and 52.9 for the simple forecast.
- **Against "same as last quarter"** the named forecaster won 38 of 47, 20 of 24 outside 2020 to 2023 and unflagged, 13 of 16 in 2015 to 2018, and 7 of 8 on the holdout.
- **Weakest cut:** 2015 to 2018 against "same as a year ago", 11 of 16 (69%), with half the miss. Revenue barely moved then, so there was little to forecast.
- **Direction:** right in 91% of all quarters and 8 of 8 on the holdout. **Big moves** (top third): 16 of 16 won, miss 753 against 4,931. In Q3 2026 the count was flat (161 against 160) yet revenue fell 3.4%; the weighted signal said minus 3.0%, because 777 deliveries fell.
- **Flagged quarters** are where the misses are: 2019 to 2023 miss 852. The solo version suffers more because one distorted quarter's ratio feeds straight into the next forecast; averaging four quarters dampens that.
- **What each version added:** price weights matter here (four-quarter version: 567 against 940; holdout 190 against 464). Smoothing the ratio helped; adjusting for drift hurt. Fitting a line added nothing over arithmetic. Airbus deliveries added nothing (412 against 357 for the same fitted model without them on the holdout). Ridge added nothing. Refitted without 2020 to 2023 and flagged quarters, the fitted line won 12 of 13 (miss 405); versions 6 and 7 have too few clean training quarters to refit.
- **Not tested:** the "steady services base" version, because the segment has held no services since 2017; the drift-adjusted ratio took its place. No company-level alternative data (flights from Boeing's factories) was tried.

## Lead

- Deliveries release: a median 10 days after quarter end (3 to 14). Earnings: a median 26 days after quarter end. Lead: median 15 days, 14 over the last eight quarters, 17 for fourth quarters.
- **Monthly figures (estimate, not measured):** Boeing posts each month's deliveries on its website about the second Tuesday of the next month. Two of a quarter's three months would then be public about six weeks before earnings. That page refused a script, so the history could not be read; it is on the collector list.

## Comparison with Airbus

| | Airbus | Boeing |
|---|---|---|
| Tested quarters | 21 | 47 |
| Wins, all quarters | 18 of 21 (86%) | 39 of 47 (83%) |
| Holdout | 6 of 8 | 8 of 8 |
| Holdout miss against the simple forecast | 393 against 1,301 (30%) | 190 against 3,332 (6%); 10% of "same as last quarter" |
| Lead, days | about 20 (38 for Q4) | about 15 |
| Do price weights help? | No | Yes |
| Best version | Fitted line on delivery growth | No-fit, four-quarter ratio |

Boeing's mix swings more (737 and 787 each stopped for long spells), which is why weights matter for Boeing and not for Airbus.

## Hexcel and Safran

Both sell parts that reach the factory months before the aircraft is delivered, so same-quarter deliveries describe their past sales. A lagged test is possible in principle: combined Airbus and Boeing deliveries (A350 and 787 for Hexcel; 737 MAX and A320neo family for Safran's LEAP engine count), led by one to three quarters, against Hexcel's commercial aerospace sales and Safran's LEAP deliveries. But the logic runs the wrong way for a forecast: the supplier ships first, so the supplier's figure leads the aircraft count, not the reverse. Deliveries could only help if they reveal the build rate the suppliers are shipping to, and that rate was broken exactly when it mattered (aircraft were built and stored in 2019 to 2022). Airbus family-level history starts in 2018 and has no engine split. It would be a weak test; not run.

## Limits and next steps

- The year-ago yardstick is easy to beat when deliveries halve or double; the fairer reading is the 20 of 24 against "same as last quarter" on clean quarters.
- Profit was not tested: Boeing's segment profit is dominated by programme charges that deliveries cannot see.
- Next: save the monthly deliveries page by hand to test a part-quarter forecast; compare the forecast with analysts' consensus, which the owner would need to source.

Scripts: `get_data.py`, `analyse.py` (`--no-holdout` hides the last eight quarters). Outputs: `reported.csv`, `deliveries.csv`, `features.csv`, `deep_summary.csv`, `deep_forecasts.csv`, `scope_changes.csv`.

## Independent review, 22 November 2026

Three reviewers were asked to break this result: one looked for use of data not yet public, one checked the figures against source documents, one judged the verdict against the protocol. All three ended at **worth building**, with high confidence. What they found:

- **No use of future data.** The forecast was rebuilt independently and every headline number matched.
- **Price weights are right and do not matter much.** The list prices for the 737, 777 and 787 typed from memory match public quotations for the 777 and 787; for the 737 only one variant was found. Varying every weight by 20 to 30% never failed a bar; the holdout miss moved between about $90m and $480m.
- **Delivery counts were read from the earnings release, not the earlier deliveries release.** In the quarters spot-checked the two are identical, except Q3 2019, where the earnings release shows one fewer 777. That quarter is flagged and the effect is about $130m. A restatement in a recent quarter would matter by about $150m per large aircraft.
- **The lead has a shorter minimum than stated.** Boeing pre-announced Commercial Airplanes revenue in the two 2024 strike quarters, so the lead was 3 and 9 days there, not 15 and 14. The median stays 15 days.
- **The fair holdout statement is 7 of 8, with a miss of $190m against $1,882m** for "same as last quarter", which was the harder simple forecast on those quarters. "Same as a year ago" was distorted by the strike.
- **$190m is the lucky end.** The plain version and the nearest alternative both missed by about $375m on the holdout and also cleared every bar. Expect a miss of roughly $200m to $400m, 2 to 4% of revenue.
- **Not checked:** deliveries-release counts for the 42 quarters not fetched; whether the list of flagged quarters was fixed before any result was seen (the folder had no version history at the time).
